"""Validators for raster images and SVG (docs/04 §1.3).

Every raster image is opened twice: once with ``verify()``, which checks the file is
structurally sound without decoding it, and then again to read the pixels — Pillow
requires a reopen after ``verify()``, and a file that survives only the first is exactly
the sort of half-broken image worth catching.
"""

from __future__ import annotations

import io
import re
import subprocess
import tempfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from lxml import etree
from PIL import Image, ImageChops, ImageFile, ImageOps
from PIL.TiffImagePlugin import TiffImageFile

from loremfile.catalog import Fixture
from loremfile.generators.image import test_card
from loremfile.util.ffmpeg import FfmpegError, tool
from loremfile.validators import ValidationError, register
from loremfile.validators.text import text_props

#: Refuse to decode a bomb: a fixture that needs more than this is a mistake, and
#: Pillow's own limit would otherwise only warn.
Image.MAX_IMAGE_PIXELS = 120_000_000

#: Fixtures are complete files; a truncated one must fail rather than be tolerated.
ImageFile.LOAD_TRUNCATED_IMAGES = False

RASTER_FORMATS = ("png", "jpg", "gif", "webp", "avif", "bmp", "tiff", "ico")

XLINK_NS = "http://www.w3.org/1999/xlink"
#: EXIF tag 0x0112.
ORIENTATION_TAG = 0x0112
#: EXIF's GPS and Exif sub-IFD pointers, and the tags read from them.
GPS_IFD, EXIF_IFD = 0x8825, 0x8769
DATE_TIME_ORIGINAL = 0x9003
LATITUDE_REF, LATITUDE, LONGITUDE_REF, LONGITUDE = 1, 2, 3, 4
SOUTH_WEST = ("S", "W")
DEGREE_PARTS = 3
#: The eight-byte PNG signature, and a chunk's length, type and CRC around its data.
PNG_SIGNATURE = 8
#: IHDR is the first chunk: signature 8, length 4, type 4, width 4, height 4, then bit depth,
#: colour type, compression and filter, and last the interlace method at byte 28. 1 is Adam7.
PNG_INTERLACE_METHOD = 28
ADAM7 = 1
PNG_CHUNK_OVERHEAD = 12
#: WebP: the RIFF header, then chunks of a type, a little-endian size and the data, padded even.
WEBP_HEADER = 12
WEBP_CHUNK_HEADER = 8
ANMF_FRAME_HEADER = 16
LOSSLESS_QUALITY = 100
UPRIGHT_BLOCK = 16
MAX_BLOCK_DIFFERENCE = 100


def _gps_props(exif: Image.Exif) -> dict[str, Any]:
    """The GPS position as signed decimal degrees, and the capture time, where the file has them."""
    props: dict[str, Any] = {}
    gps = exif.get_ifd(GPS_IFD)
    if gps:
        try:
            for name, ref, value in (
                ("gps_latitude", LATITUDE_REF, LATITUDE),
                ("gps_longitude", LONGITUDE_REF, LONGITUDE),
            ):
                parts = [float(part) for part in gps[value]]
                if len(parts) != DEGREE_PARTS:
                    raise ValidationError(f"a GPS coordinate has {len(parts)} parts, not 3")
                degrees = parts[0] + parts[1] / 60 + parts[2] / 3600
                props[name] = round(-degrees if gps[ref] in SOUTH_WEST else degrees, 6)
        except KeyError as exc:
            raise ValidationError(f"the GPS block lacks tag {exc}") from exc
    taken = exif.get_ifd(EXIF_IFD).get(DATE_TIME_ORIGINAL)
    if taken:
        props["exif_datetime_original"] = str(taken)
    return props


def _png_palette_entries(data: bytes) -> int | None:
    """Entries in the PLTE chunk, read from the chunks themselves (None if there is none)."""
    offset = PNG_SIGNATURE
    while offset + PNG_CHUNK_OVERHEAD <= len(data):
        length = int.from_bytes(data[offset : offset + 4], "big")
        kind = data[offset + 4 : offset + 8]
        if kind == b"PLTE":
            return length // 3
        if kind == b"IDAT":
            return None
        offset += PNG_CHUNK_OVERHEAD + length
    return None


def _webp_codecs(data: bytes) -> set[str]:
    """`lossy` and/or `lossless`, from the chunks that hold the picture (VP8 and VP8L).

    Pillow reports neither, and a lossless file and a lossy one at the same size share a
    mode, a size and a header. An animated file keeps its frames inside ANMF chunks.
    """
    if data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        raise ValidationError("is not a RIFF container of type WEBP")
    found: set[str] = set()

    def walk(start: int, end: int) -> None:
        offset = start
        while offset + WEBP_CHUNK_HEADER <= end:
            kind = data[offset : offset + 4]
            size = int.from_bytes(data[offset + 4 : offset + 8], "little")
            body = offset + WEBP_CHUNK_HEADER
            if kind == b"VP8L":
                found.add("lossless")
            elif kind == b"VP8 ":
                found.add("lossy")
            elif kind == b"ANMF":
                walk(body + ANMF_FRAME_HEADER, body + size)
            offset = body + size + (size & 1)

    walk(WEBP_HEADER, len(data))
    return found


def _jpeg_quality(data: bytes) -> int | None:
    """The quality whose standard tables are exactly this file's luminance table, or None.

    Pillow scales the standard tables by the quality it is given, so a file it wrote can be
    matched back to it by asking Pillow for the table at each quality and comparing.
    """
    with Image.open(io.BytesIO(data)) as image:
        measured = getattr(image, "quantization", {}).get(0)
    if measured is None:
        return None
    for quality in range(1, 101):
        probe = io.BytesIO()
        Image.new("L", (8, 8)).save(probe, format="JPEG", quality=quality)
        with Image.open(io.BytesIO(probe.getvalue())) as reference:
            if list(reference.quantization[0]) == list(measured):  # type: ignore[attr-defined]
                return quality
    return None


def _raster_props(data: bytes) -> dict[str, Any]:
    try:
        with Image.open(io.BytesIO(data)) as probe:
            probe.verify()
    except Exception as exc:
        raise ValidationError(f"Pillow could not verify it: {exc}") from exc

    try:
        with Image.open(io.BytesIO(data)) as image:
            image.load()
            width, height = image.size
            mode = image.mode
            frames = getattr(image, "n_frames", 1)
            animated = bool(getattr(image, "is_animated", False))
            fmt = (image.format or "").lower()
            progressive = bool(image.info.get("progressive") or image.info.get("progression"))
            exif = image.getexif()
            orientation = exif.get(ORIENTATION_TAG) if exif else None
            sizes = sorted({s[0] for s in image.info["sizes"]}) if "sizes" in image.info else None
            transparent = image.info.get("transparency")
            # GIF (and an indexed PNG) mark one palette index transparent: count its pixels.
            transparent_pixels = (
                image.histogram()[transparent]
                if mode == "P" and isinstance(transparent, int)
                else None
            )
            exif_props = _gps_props(exif) if exif else {}
    except Exception as exc:
        raise ValidationError(f"Pillow could not decode it: {exc}") from exc

    props: dict[str, Any] = {
        "width": width,
        "height": height,
        "mode": mode,
        "frames": frames,
        "animated": animated,
        "format": fmt,
        "progressive": progressive,
    }
    if orientation is not None:
        props["exif_orientation"] = int(orientation)
    if sizes is not None:
        props["sizes"] = sizes
    # The keys below appear only on a file that has what they measure, so no entry published
    # before them gains one.
    if fmt == "png" and data[PNG_INTERLACE_METHOD] == ADAM7:
        props["interlaced"] = True
    if fmt == "png" and mode == "P":
        props["palette_entries"] = _png_palette_entries(data)
    if transparent_pixels is not None:
        props["transparent_pixels"] = transparent_pixels
    props.update(exif_props)
    return props


#: TIFF tag 258. One value per sample: (8, 8, 8) for RGB, (16,) for 16-bit grayscale.
BITS_PER_SAMPLE_TAG = 258
#: The first two bytes of a TIFF name its byte order: Intel (little-endian) or Motorola.
TIFF_BYTE_ORDERS = (b"II", b"MM")


def _tiff_props(data: bytes) -> dict[str, Any]:
    """What a TIFF reader has to support to read this file, read from the file itself.

    Compression and bits per sample come from the first page's tags as Pillow parses them;
    the byte order is the header's first two bytes, which no decoder reports.
    """
    order = data[:2]
    if order not in TIFF_BYTE_ORDERS:
        raise ValidationError(f"does not start with a TIFF byte-order mark: {order!r}")
    with Image.open(io.BytesIO(data)) as image:
        if not isinstance(image, TiffImageFile):
            raise ValidationError(f"Pillow reads it as {image.format}, not as a TIFF")
        bits = image.tag_v2.get(BITS_PER_SAMPLE_TAG)
        compression = image.info.get("compression")
    if bits is None or compression is None:
        raise ValidationError("has no BitsPerSample tag or no compression Pillow can name")
    return {
        "compression": str(compression),
        "byte_order": order.decode("ascii"),
        "bits_per_sample": [int(b) for b in bits] if isinstance(bits, tuple) else [int(bits)],
    }


def _check_declared_encoding(fmt: str, data: bytes, fixture: Fixture) -> None:
    """A test card's declared JPEG quality, or WebP lossless switch, must be what the bytes hold.

    Checked rather than reported: published rows say `quality: 100` for a lossless file and
    80 for a lossy one, and a new prop would add a key to each of them.
    """
    if fixture.generator != "image.testcard":
        return
    quality = fixture.params.get("quality")
    if fmt == "jpg" and quality is not None:
        measured = _jpeg_quality(data)
        if measured != quality:
            raise ValidationError(
                f"declares JPEG quality {quality}, but its quantization tables say {measured}"
            )
    if fmt == "webp" and quality is not None:
        wanted = "lossless" if quality >= LOSSLESS_QUALITY else "lossy"
        if _webp_codecs(data) != {wanted}:
            raise ValidationError(
                f"declares quality {quality}, which is {wanted}, "
                f"but its picture chunks are {sorted(_webp_codecs(data))}"
            )


def _check_displays_upright(data: bytes, fixture: Fixture, measured: int | None) -> None:
    wanted = (fixture.expect or {}).get("exif_orientation")
    if wanted is None or measured != wanted or fixture.superseded_by is not None:
        return
    with Image.open(io.BytesIO(data)) as image:
        displayed = ImageOps.exif_transpose(image).convert("RGB")
    card = test_card(*displayed.size, label=f"UP orientation={wanted}")
    blocks = ImageChops.difference(displayed, card).reduce(UPRIGHT_BLOCK)
    worst = max(blocks.tobytes())
    if worst >= MAX_BLOCK_DIFFERENCE:
        raise ValidationError(
            f"does not display upright when EXIF orientation {wanted} is honoured: "
            f"a {UPRIGHT_BLOCK}-pixel block differs from the upright card by {worst} of 255"
        )


def _register_raster(fmt: str) -> None:
    @register(fmt)
    def _validate(data: bytes, fixture: Fixture, _mime: str) -> dict[str, Any]:
        props = _raster_props(data)
        if fmt == "tiff":
            props.update(_tiff_props(data))
        _check_declared_encoding(fmt, data, fixture)
        if fmt == "jpg":
            _check_displays_upright(data, fixture, props.get("exif_orientation"))
        if fixture.generator == "image.exif_rotated":
            with Image.open(io.BytesIO(data)) as image:
                displayed = ImageOps.exif_transpose(image)
                props["display_width"], props["display_height"] = displayed.size
        return props


for _format in RASTER_FORMATS:
    _register_raster(_format)


# --- heic ------------------------------------------------------------------
#
# Pillow cannot read HEIC, so two readers that share nothing with the encoder do: the box
# walk below reads the container, and heif-convert (libheif with libde265, not x265)
# decodes the picture. The decoded size must equal the size the container declares.

#: An ISO-BMFF box header: a 32-bit size and a four-character type.
BOX_HEADER = 8

#: `infe` versions from 2 carry an item type; version 2 numbers items in 16 bits, later
#: versions in 32.
INFE_TYPED = 2


def _boxes(data: bytes, start: int, end: int) -> Iterator[tuple[str, int, int]]:
    """(type, payload start, box end) for each ISO-BMFF box in ``data[start:end]``."""
    offset = start
    while offset < end:
        if end - offset < BOX_HEADER:
            raise ValidationError(f"a box header at byte {offset} is cut short")
        size = int.from_bytes(data[offset : offset + 4], "big")
        kind = data[offset + 4 : offset + 8].decode("latin-1")
        header = BOX_HEADER
        if size == 1:
            size, header = int.from_bytes(data[offset + 8 : offset + 16], "big"), 16
        elif size == 0:
            size = end - offset
        if size < header or offset + size > end:
            raise ValidationError(f"box {kind!r} at byte {offset} runs past its parent")
        yield kind, offset + header, offset + size
        offset += size


def _children(data: bytes, start: int, end: int) -> dict[str, tuple[int, int]]:
    return {kind: (s, e) for kind, s, e in _boxes(data, start, end)}


def _uint(data: bytes, offset: int, size: int) -> int:
    return int.from_bytes(data[offset : offset + size], "big")


def _heif_container(data: bytes) -> dict[str, Any]:
    """Brands, the primary item's type and its declared size, from the boxes alone."""
    top = list(_boxes(data, 0, len(data)))
    if not top or top[0][0] != "ftyp":
        raise ValidationError("does not start with an ftyp box")
    _, start, end = top[0]
    major = data[start : start + 4].decode("latin-1")
    brands = [data[i : i + 4].decode("latin-1") for i in range(start + 8, end, 4)]
    boxes = {kind: (s, e) for kind, s, e in top}
    if "meta" not in boxes or "mdat" not in boxes:
        raise ValidationError(f"has no {'meta' if 'meta' not in boxes else 'mdat'} box")

    meta = _children(data, boxes["meta"][0] + 4, boxes["meta"][1])  # meta is a FullBox
    for needed in ("pitm", "iinf", "iprp"):
        if needed not in meta:
            raise ValidationError(f"its meta box has no {needed}")
    pitm = meta["pitm"][0]
    primary = _uint(data, pitm + 4, 2 if data[pitm] == 0 else 4)

    iinf = meta["iinf"][0]
    skip = 4 + (2 if data[iinf] == 0 else 4)
    types: dict[int, str] = {}
    for kind, s, _ in _boxes(data, iinf + skip, meta["iinf"][1]):
        if kind != "infe" or data[s] < INFE_TYPED:
            continue
        width = 2 if data[s] == INFE_TYPED else 4
        item = _uint(data, s + 4, width)
        types[item] = data[s + 4 + width + 2 : s + 4 + width + 6].decode("latin-1")
    if primary not in types:
        raise ValidationError(f"the primary item {primary} has no infe entry")

    iprp = _children(data, *meta["iprp"])
    if "ipco" not in iprp or "ipma" not in iprp:
        raise ValidationError("its iprp box lacks ipco or ipma")
    properties = list(_boxes(data, *iprp["ipco"]))
    ipma = iprp["ipma"][0]
    version, flags = data[ipma], _uint(data, ipma + 1, 3)
    cursor = ipma + 8
    associated: list[int] = []
    for _ in range(_uint(data, ipma + 4, 4)):
        item_size = 2 if version < 1 else 4
        item = _uint(data, cursor, item_size)
        cursor += item_size
        count = data[cursor]
        cursor += 1
        index_size = 2 if flags & 1 else 1
        mask = 0x7FFF if flags & 1 else 0x7F
        indices = [_uint(data, cursor + i * index_size, index_size) & mask for i in range(count)]
        cursor += count * index_size
        if item == primary:
            associated = indices
    extents = [properties[i - 1] for i in associated if 0 < i <= len(properties)]
    ispe = [s for kind, s, _ in extents if kind == "ispe"]
    if len(ispe) != 1:
        raise ValidationError(f"the primary item has {len(ispe)} ispe properties, not one")
    return {
        "major_brand": major,
        "compatible_brands": ",".join(brands),
        "primary_item_type": types[primary],
        "items": len(types),
        "width": _uint(data, ispe[0] + 4, 4),
        "height": _uint(data, ispe[0] + 8, 4),
    }


def _heif_decode(data: bytes) -> Image.Image:
    try:
        convert = tool("heif-convert")
    except FfmpegError as exc:
        raise ValidationError(str(exc)) from exc
    with tempfile.TemporaryDirectory() as temporary:
        source, target = Path(temporary) / "in.heic", Path(temporary) / "out.png"
        source.write_bytes(data)
        completed = subprocess.run(  # noqa: S603 - fixed argv, no shell
            [convert, str(source), str(target)], capture_output=True, timeout=120, check=False
        )
        if completed.returncode != 0 or not target.is_file():
            tail = (completed.stdout + completed.stderr).decode("utf-8", "replace").strip()
            raise ValidationError(f"heif-convert could not decode it: {tail[-300:]}")
        with Image.open(target) as image:
            image.load()
            return image.copy()


@register("heic")
def validate_heic(data: bytes, _fixture: Fixture, _mime: str) -> dict[str, Any]:
    try:
        props = _heif_container(data)
    except IndexError as exc:
        raise ValidationError(f"its boxes end before their contents do: {exc}") from exc
    if props["major_brand"] != "heic" or props["primary_item_type"] != "hvc1":
        raise ValidationError(
            f"is brand {props['major_brand']!r} with a {props['primary_item_type']!r} "
            "primary item, not an HEVC-coded HEIC"
        )
    decoded = _heif_decode(data)
    if decoded.size != (props["width"], props["height"]):
        raise ValidationError(
            f"decodes to {decoded.size[0]}x{decoded.size[1]}, but its ispe declares "
            f"{props['width']}x{props['height']}"
        )
    return {**props, "mode": decoded.mode, "format": "heic"}


@register("svg")
def validate_svg(data: bytes, _fixture: Fixture, mime: str) -> dict[str, Any]:
    """SVG is XML, so it is parsed as XML — and checked for the things policy forbids.

    ``validators/policy.py`` scans the bytes as well. This is the structural half: an
    SVG that parses but carries a script element or an external reference must fail
    here too, because a published SVG renders in a browser.
    """
    props = text_props(data, mime)
    parser = etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False)
    try:
        root = etree.fromstring(data, parser=parser)
    except etree.XMLSyntaxError as exc:
        raise ValidationError(f"is not well-formed XML: {exc}") from exc

    if etree.QName(root).localname != "svg":
        raise ValidationError(f"root element is {etree.QName(root).localname!r}, not 'svg'")

    for element in root.iter():
        local = etree.QName(element).localname.lower()
        if local in {"script", "foreignobject"}:
            raise ValidationError(f"contains a <{local}> element, which policy forbids")
        for name, value in element.attrib.items():
            attribute = etree.QName(name).localname.lower() if "}" in name else name.lower()
            if attribute.startswith("on"):
                raise ValidationError(f"has an event-handler attribute {attribute!r}")
            if isinstance(value, str) and value.strip().lower().startswith("javascript:"):
                raise ValidationError(f"{attribute!r} uses a javascript: URL")
            if attribute in {"href", "xlink:href"} and isinstance(value, str):
                target = value.strip().lower()
                if not target.startswith(("data:", "#")):
                    raise ValidationError(
                        f"references something external: {value[:60]!r}. "
                        "SVG fixtures must be self-contained."
                    )

    props.update(
        {
            "root_element": "svg",
            "width": root.get("width"),
            "height": root.get("height"),
            "viewbox": root.get("viewBox"),
            "has_dtd": False,
            "elements": sum(1 for _ in root.iter()),
        }
    )
    props.update(_svg_structure(root))
    return props


URL_REFERENCE = re.compile(r"url\(\s*#([^)\s]+)\s*\)")


def _svg_structure(root: etree._Element) -> dict[str, Any]:
    """Gradients, symbols and `use`, each reported only where the file has any.

    A `use` or a `url(#id)` that names an id the file does not hold renders nothing, or black,
    without an error, so each must resolve.
    """
    elements = [element for element in root.iter() if isinstance(element.tag, str)]
    ids = {element.get("id") for element in elements if element.get("id")}
    local = [etree.QName(element).localname for element in elements]
    for element in elements:
        for name, value in element.attrib.items():
            for target in URL_REFERENCE.findall(value):
                if target not in ids:
                    raise ValidationError(f"{name!r} reads url(#{target}), which no element holds")
        if etree.QName(element).localname == "use":
            href = element.get("href") or element.get(f"{{{XLINK_NS}}}href") or ""
            if href.startswith("#") and href[1:] not in ids:
                raise ValidationError(f"<use> points at {href}, which no element holds")
    props: dict[str, Any] = {}
    gradients = local.count("linearGradient") + local.count("radialGradient")
    if gradients:
        props["gradients"] = gradients
    symbols = [element for element in elements if etree.QName(element).localname == "symbol"]
    if symbols:
        props["symbols"] = len(symbols)
        props["symbol_viewboxes"] = sorted({element.get("viewBox") or "" for element in symbols})
        props["uses"] = local.count("use")
    return props
