`pptx/1slide.pptx` is the smallest, a single widescreen slide, for upload forms and thumbnails.
`pptx/10slides.pptx` has a title on every slide, for slide counting and per-slide text.

`pptx/with-hidden-slide.pptx` has one slide marked hidden. A slideshow skips it, but a converter
that draws every slide shows it, and a counter that ignores the flag gets the count wrong. It is
the one failure here that looks like success.

`pptx/with-table.pptx` has a real table and `pptx/with-chart.pptx` a real chart. A tool that reads
only text boxes finds none of the table's text, and a converter that cannot draw charts leaves a
hole where the chart was. `pptx/aspect-4-3-5slides.pptx` is 4:3 instead of widescreen, so a tool
that assumes widescreen crops it or adds bars. `pptx/1mb.pptx` has speaker notes on every slide,
for tools that should find notes.
