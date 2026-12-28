# The paper

A draft about ROOK in the format of the journal HardwareX. It has not been submitted and not been reviewed. The finished file is [ROOK_paper.pdf](ROOK_paper.pdf).

```
.venv/Scripts/python paper/make.py          numbers, tables, charts and pictures, taken from the CAD and the test results
cd paper
latexmk -pdf -interaction=nonstopmode ROOK_paper.tex
```

| File | What it is |
|---|---|
| `ROOK_paper.tex` | The text. Results are not typed by hand, `\val{name}` takes them from `numbers.tex` |
| `make.py` | Writes `numbers.tex`, all `tab_*.tex` and the folder `fig` |
| `measurements.csv` | One line for each reading. As soon as a test has readings, the paper shows them beside the prediction |
| `references.bib` | The sources |

## Before it can be submitted

Red brackets in the PDF mark these places.

1. **Build a pair and measure it.** The journal prints hardware that exists. Section 7.4 has the tests with their limits, `measurements.csv` takes the readings.
2. **Show one scientific use** on the real hardware. Section 7.5 has a plan for it.
3. **Archive the repository** at Zenodo, OSF or Mendeley Data and enter the DOI in the table on page 2.
4. **Fill in** affiliation, email address, roles, competing interests and thanks.
5. **Declare the use of AI**, in the methods for design, code and analysis, and at the end for the text. The publisher asks for the name of each tool, its purpose and how its output was checked.
6. **Search once more** for open headphones with published tests. The paper says that none were found.

The layout follows the [HardwareX template](https://doi.org/10.5281/zenodo.5078227) by Todd Duncombe, CC BY 4.0.
