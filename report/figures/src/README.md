# Figure sources

Run `./build-figures.sh` from this directory to rebuild the Chapter 4 chart PDFs and the cropped demo screenshot PDFs in `../`.

Requirements: `latexmk` with `pgfplots`, Python 3 with Pillow, `rsvg-convert`, and DejaVu Sans.

The four original demo screenshots stay untouched in `../`. Their cropped and annotated versions are written as `../demo-*-cropped.pdf`.
