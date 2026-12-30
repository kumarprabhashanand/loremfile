# 13 — Legal and Policy

This is not legal advice; it is the set of rules the project follows and the texts the site publishes. Keep the texts short and honest.

## 1. Licences

| What | Licence | File |
|---|---|---|
| Generated fixtures (everything served under `/{format}/`) | **CC0 1.0 Universal** (public domain dedication) | `LICENSES/CC0-1.0.txt`; stated in `manifest.json`, on every format page, in `llms.txt` |
| Source code, templates, docs | **MIT** | `LICENSE` |
| Site text and images | CC BY 4.0 (attribution to loremfile.dev) | `/legal/license` (text in §1.1) |
| Third-party components | Their own licences, listed in `THIRD_PARTY.md` (Debian ffmpeg and codecs — LGPL/GPL, used as tools not redistributed; DejaVu fonts — Bitstream Vera licence, glyphs rasterised into a few images/PDFs; Python libraries — permissive) | `THIRD_PARTY.md` |

Why CC0 for fixtures: users must be able to embed, redistribute, modify and commit fixtures into any codebase, including proprietary and GPL ones, without attribution. CC0 removes every question.

### 1.1 Licence page (`/legal/license`) — full text

> **Licences**
>
> ## Files
>
> Every file served under a format path (for example `/pdf/…`, `/bin/…`, `/edge/…`) is yours to use. You may copy, modify, distribute and use them for any purpose, commercially or not, without asking permission or giving credit. We dedicate every right we hold in them under the [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/) deed.
>
> ## Code
>
> The generators, site and tooling are open source under the MIT licence at https://github.com/kumarprabhashanand/loremfile.
>
> ## Website
>
> This website's text and graphics are licensed CC BY 4.0; attribute "loremfile.dev".
>
> ## Trademarks and third parties
>
> Format names (PDF, MP4, …) belong to their owners and are used descriptively. THIRD_PARTY.md in the repository lists the tools used to generate the files.

## 2. Terms of use (`/legal/terms`) — full text

> **loremfile.dev terms of use**
>
> ## Licence
>
> We dedicate every right we hold in the files under CC0 1.0. You may use them for any purpose, without attribution.
>
> ## Warranty
>
> The service is provided "as is", without warranty of any kind and without any promise of availability.
>
> The bytes at a published path do not change; in rare cases a file may be withdrawn, and the manifest then records the removal. This describes how the service is operated; it is not a warranty and creates no entitlement.
>
> ## What the files are
>
> The files are synthetic test data. Some are deliberately malformed and may crash or hang software that reads them.
>
> ## Liability
>
> This service is provided free of charge and non-commercially.
>
> In short: our liability is unlimited where the law requires it and limited for slight negligence.
>
> We are liable without limitation for intent and gross negligence, for injury to life, body or health however caused, and under mandatory statutory liability, including under the Produkthaftungsgesetz. For slight negligence we are liable only for the breach of an essential contractual obligation, an obligation whose fulfilment makes the proper performance of this service possible in the first place and on whose observance you may regularly rely, and then only for the foreseeable damage typical of this kind of service.
>
> Subject to the preceding paragraph, and except where we are liable without limitation, we are not liable for loss of data, for lost profits, or for damage arising from the use of the files in production systems.
>
> ## Acceptable use
>
> Hotlinking is allowed and encouraged. Link directly to the file URLs from your tests, your CI, your documentation and your agents. You do not need to mirror or proxy, though you may.
>
> Anyone may use this service. There is nothing to sign up for and no age restriction.
>
> Once an IP address reaches 300 requests within 10 seconds at one Cloudflare data centre, its further requests there are blocked for 10 seconds. We may rate-limit, block or otherwise restrict clients that degrade the service for others. Do not use this service to test attacks against third parties, or in any way that violates the law. The service hosts no user content and offers no upload.
>
> Testing systems you are not authorised to test may itself be unlawful. That is your responsibility.
>
> ## The metadata API
>
> A machine-readable HTTPS endpoint (an MCP server) returns metadata about the files. It needs no authentication, creates no account and asks you for no personal data. Everything on this page applies to it, including the rate limit and the warranty and liability sections. It may be slow, limited or unavailable at any time, and its shape may change.
>
> ## Discontinuation
>
> The service may be discontinued at any time, with or without notice. The release archives and `manifest.json` let anyone mirror the collection.
>
> ## Changes
>
> These terms may change. The version in force is the one published here, with the date shown. You keep the files you already hold.
>
> ## Law
>
> The operator is in Germany, so German law applies. If you are a consumer, you keep whatever protection the mandatory consumer law of your own country of residence gives you. We do not try to choose a court for you.
>
> If any part of these terms is invalid, the rest remains in force.
>
> ## Who provides this service
>
> loremfile.dev is operated by a private individual and provided free of charge and non-commercially. The operator is named in the Impressum.
>
> No accounts, no tracking cookies, no analytics scripts. Our CDN provider processes IP addresses and request metadata to deliver and protect the service. See the [privacy notice](/legal/privacy).
>
> ## Contact
>
> hello@loremfile.dev · https://github.com/kumarprabhashanand/loremfile

**Page dates.** Each of the three pages shows the date of the last commit that changed its published text (`build.legal_dates`).

## 3. Privacy notice (`/legal/privacy`) — full text

> **Privacy**
>
> ## Who is responsible
>
> The operator named in the [Impressum](/legal/imprint) is the controller for the personal
> data described here. Contact: hello@loremfile.dev.
>
> ## What is processed, and by whom
>
> loremfile.dev has no accounts, no logins,
> no cookies and no analytics scripts. The one exception: if Cloudflare has to show a
> security check during an attack, it sets one strictly necessary cookie (cf_clearance)
> recording that the check was passed. Every request is answered by Cloudflare's network:
> files and pages come from a Cloudflare R2 bucket, and the metadata API at
> mcp.loremfile.dev runs on Cloudflare Workers. To deliver and protect the service,
> Cloudflare processes:
>
> - your **IP address**;
> - **request metadata**: timestamp, requested URL, HTTP method and status code, bytes
>   served, user agent, referrer, TLS and protocol details, and the approximate country
>   derived from the IP address.
>
> A request to the metadata API also carries the request itself, such as a file path or a
> format. It is used only to answer that request, and we do not store it.
>
> An IP address is personal data. Cloudflare, Inc. does this as our **processor** under the
> Cloudflare Customer Data Processing Addendum; we are the controller. Cloudflare's own
> privacy policy describes what it does with that data as a controller for its own security
> purposes.
>
> ## Legal basis
>
> Article 6(1)(f) GDPR: our legitimate interests in delivering what you
> asked for, keeping the service available, and protecting it from abuse (rate limiting,
> blocking attack traffic). There is no profiling, no advertising, no automated
> decision-making and no tracking across sites. You may object; see **Your rights**.
>
> ## What the operator sees
>
> **We keep no request logs.** We read only aggregated statistics that
> Cloudflare produces: request and error counts, bandwidth, cache hit ratio, countries, user
> agents, referrer hosts, top paths and status codes. They contain no IP addresses, and we do
> not try to identify anyone from them. Request data is kept only as long as needed to
> deliver and protect the service; we keep none of it ourselves.
>
> ## Email
>
> If you write to us we process your address and whatever you put in the message,
> in order to answer you (Art. 6(1)(f); Art. 6(1)(c) where a legal notice obliges us to act).
> We delete ordinary correspondence **no later than 24 months** after the last message in the
> thread. Records of legal notices, takedown requests and law-enforcement requests are kept
> for **6 years** after the request is resolved, so we can show why a file was removed.
> Mail to loremfile.dev addresses is forwarded by Cloudflare Email Routing to the operator's
> mailbox at an email provider.
>
> ## Sharing
>
> Nothing is sold, rented, or shared for advertising, ever. The only recipient
> of request data is Cloudflare, Inc. as our processor. The pages load no third-party
> resource. Links to other sites, such as GitHub, PyPI and npm, take you there only when you
> click; nothing is fetched from them before. If you choose to open an issue or a
> pull request, GitHub, Inc. processes what you write there under its own terms and it is
> public.
>
> ## International transfers
>
> Cloudflare is a US company and serves requests from data
> centres worldwide, so this data leaves your country. The transfers rest on the EU Standard
> Contractual Clauses (Module Two, controller to processor), amended by the UK Addendum and the
> Swiss modifications, which the Cloudflare Customer DPA incorporates. Where Cloudflare's
> certification under the EU-U.S. Data Privacy Framework, its UK extension or the Swiss-U.S.
> Data Privacy Framework applies, it covers the transfer as well.
>
> ## Your rights
>
> Under the GDPR and the UK GDPR you have the right of access,
> rectification, erasure, restriction and portability. Write to hello@loremfile.dev; we
> answer within one month. In practice we hold nothing that identifies you except an email
> thread you started, so an access or erasure request is normally answered with exactly that.
> For the data Cloudflare processes on our behalf, send us the approximate time and the URL
> and we will pass the request to Cloudflare. You may complain to the authority responsible
> for us, the Berliner Beauftragte für Datenschutz und Informationsfreiheit
> (datenschutz-berlin.de), or to your own supervisory authority: in the EU the one where you
> live or work, in the UK the Information Commissioner's Office (ico.org.uk).
>
> **Right to object.** You may object at any time, on grounds relating to your particular
> situation, to processing based on our legitimate interests (Article 21 GDPR). Write to
> hello@loremfile.dev.
>
> ## Changes
>
> This notice lives in the project's public repository; its version history is
> the changelog.

**Placeholders.** The contact address is **hello@loremfile.dev**. The notice
names no person: the controller is the operator named in the Impressum (§3b), whose values are
filled in at deploy from production secrets.

## 3b. Impressum (`/legal/imprint`) — template, and how its values are handled

> **Impressum**
>
> Angaben gemäß § 18 Abs. 1 MStV
>
> %%IMPRINT_NAME%%
> %%IMPRINT_STREET%%
> %%IMPRINT_POSTAL_CITY%%
>
> Kontakt: hello@loremfile.dev

**The values are never committed.** They exist only as three separate plain secrets in the GitHub
`production` environment — `IMPRINT_NAME`, `IMPRINT_STREET`, `IMPRINT_POSTAL_CITY` — never as a
JSON blob, because GitHub warns structured data "can cause secret redaction within logs to fail".
`AGENTS.md` rule 5 forbids writing them anywhere, for any reason. Rendering:

1. Committed templates hold `%%IMPRINT_NAME%%`, `%%IMPRINT_STREET%%` and `%%IMPRINT_POSTAL_CITY%%`
   only. `/legal/imprint` and `/legal/privacy` are filled in **only** in jobs using the
   `production` environment — `deploy.yml` and `health.yml`'s integrity rebuild. Pull-request CI
   renders the placeholders.
2. **The deploy hard-fails if any `IMPRINT_*` secret is missing or empty** and asserts that
   the uploaded pages contain no `%%IMPRINT_` marker.
3. **Never print a rendered legal page, never upload one as an artifact, never `set -x` in those
   steps.** GitHub: "automatic redaction is not guaranteed". **If a value ever reaches a log,
   delete the log and open an incident** — an address cannot be rotated.
4. **Proof the values never entered git, without printing them:** production jobs pass each
   secret via `env` and run `git grep -qF -- "$VAR"` for it; it must find nothing.
5. Links labelled "Impressum" and "Privacy" in the header **and** footer of every page.

**Keeping the pages out of search and AI crawlers** — `X-Robots-Tag: noindex, nofollow,
nosnippet` and the matching meta tag, robots.txt groups for verified AI tokens, and exclusion from
every sitemap, `llms` file, search index, JSON-LD and agent discovery file (`04` §6–§11).
**The limit, stated plainly: these measures reduce reading; they cannot prevent it.** A page
served to the public can be read by anyone who requests it, and RFC 9309 says of robots.txt that
it is "not a form of access authorization".

**No twin of either page.** `routes.LEGAL_TWINS` lists every other key a build could write a
legal page's text to: `legal/privacy/index`, which a `legal/privacy/index.html` file becomes,
and the Markdown twin `_formats/legal/privacy.md`, served at `/legal/privacy/index.md` with
`noindex` only; the same for the Impressum. Both lie outside the exact-path rules. The site
checks, the legal audit and the upload gate each fail on one, and every entry is a key a built
site can hold. `legal/privacy.html` is not listed: on disk it is the page itself.

**Checked on production after every deploy and every day (`verify-live`).** Both pages carry
the robots header and meta tag on both URL forms and serve no placeholder; the Impressum shows
three value lines; the privacy notice keeps its controller paragraph, names the Impressum's
controller and carries neither the street nor the postal city; terms, licence and the legal
index carry no value; and twelve twin paths answer 404. The values are read from the live
Impressum and never printed: every finding is a label, a path or a status code. If the
Impressum cannot be read, every comparison reports `unreadable` instead of passing.

## 4. Acceptable use for the project itself

The maintainers will not: add tracking, add ads, sell or paywall access, host anything on behalf of third parties, or use the domain for email marketing.

## 5. Content policy for fixtures (enforced by `validators/policy.py` and PR review)

**Allowed**: synthetic documents, media, data, archives, fonts, text, byte patterns, malformed/truncated/mismatched variants, bounded stress cases (deep nesting, many entries, large dimensions with low entropy) with documented resource needs.

**Forbidden on loremfile.dev** (a separate domain may host some of these after its own review):
- Malware test strings (EICAR), real malware, exploit proofs-of-concept, files crafted to crash specific software versions.
- Executables of any kind (PE, ELF, Mach-O, scripts marked executable, `.jar` with classes, macros in Office files, `.lnk`, `.scr`, `.msi`, `.apk`, `.dmg`).
- Decompression bombs (ratio > 1000:1) except the documented ZIP64 entry-count case.
- Script-bearing PDFs (`/JavaScript`, `/Launch`, `/OpenAction`), SVGs with `<script>` or event handlers, HTML that imitates a login page or a real brand.
- Anything resembling credentials: private keys written to a file, API keys, JWT secrets, real-looking card numbers (even test PANs), IBANs, national IDs. (The Ed25519 test certificate is signed by a key derived from a public seed; the key is never written, the fixture description says the key is publicly derivable, and the certificate names `fixture.example`, never a real host.)
- Anything that identifies a real person: a real name combined with a real address, contact detail, photo, identifier or biography. Synthetic datasets may combine common first and family names at random with fictional contact details; a coincidental match of a common name with a real city (there will be a "John Smith, Chicago" in 100,000 rows) identifies nobody because every other field is invented. Real organisations' logos; third-party copyrighted text, images, audio, video, fonts.
- Content that is illegal in major jurisdictions or sexual, violent, hateful, or political in nature (fixtures are boring by design).
- Files > 100 MB.

**Gray areas decided**: the `MZ` two-byte prefix in `edge/exe-header-with-txt-extension.txt` is allowed because the file is otherwise text, cannot execute, and is whitelisted by path in the catalog (`policy_exceptions: [mz-prefix]`; the manifest records its hash); an internal-subset DTD is allowed; `../evil.txt` as a zip entry name is allowed because it tests extractor hygiene and contains only lorem text.

## 6. Trademark and naming

"loremfile" is a coined name; no registration is planned. Do not use third-party marks in fixture names (no "adobe", "microsoft", "excel" — use format names like `xlsx`). The site says "PDF", "MP4", "Excel-compatible (.xlsx)" descriptively only where needed.

## 7. Takedown and abuse handling

- Requests arrive via `hello@`/`security@` or GitHub issues. The project hosts no user content, so DMCA-style notices should be rare; if one arrives, verify it identifies a specific URL and a plausible right, then remove the object from R2, from every GitHub Release asset, and remove the generator parameters (and generator code if it embodies the content) so the bytes cannot be trivially regenerated. Respond within 7 days.
- Abuse reports about third parties hotlinking fixtures: the fixtures are inert; no action unless a court order or Cloudflare requires it.
- Law-enforcement requests: forward to Cloudflare's processes as appropriate. The project has no accounts and keeps no server logs, so it holds nothing to disclose; Cloudflare holds the edge request logs as our processor.
- Data-subject requests (access, erasure, objection) are answered as the privacy notice's **Your rights** section describes.

## 9. Accessibility statement (`/docs/faq#accessibility`)

The site targets WCAG 2.1 AA; report issues on GitHub.

## 10. Governance

- Ownership: the domain, Cloudflare account and GitHub repository belong to the owner. The maintainer role may be delegated; the credentials never leave the owner's control.
- Contributions: by opening a PR, contributors agree that generator code is MIT and any resulting fixtures are CC0 (`CONTRIBUTING.md` says so; no CLA process).
- Succession: if the owner stops maintaining, the repository and documentation allow anyone to run a mirror; the domain may be transferred to a maintainer by the owner's choice.
