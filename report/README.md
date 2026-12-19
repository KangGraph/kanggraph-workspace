# Report

The course report, in LaTeX. One file per chapter in `sections/`, references in `refs.bib`.

```sh
cd report
latexmk -pdf main.tex     # writes main.pdf
latexmk -c                # removes build files
```

Grey boxes in the PDF mark text that is still to be written. LaTeX comments under them name the sources.

Writing rules: first sentence of a paragraph is its point, short sentences, no semicolons, and every
number or claim about other work is cited from a source that was read. The literature review holds no
statement about our own settings or results.
