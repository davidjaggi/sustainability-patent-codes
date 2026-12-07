# Technical paper: Sustainability Patent Codes

LaTeX source of the technical paper describing the code lists in this repository. Status: scaffold; items marked `TODO` (red in the PDF) are open.

## Build
```bash
make -C paper all            # regenerate figures/tables, then build main.pdf
# or only the PDF (uses the committed figures/tables):
cd paper && latexmk -pdf main.tex
make -C paper clean
```
Prerequisites: a TeX distribution with `pdflatex`, `latexmk`, `bibtex` and packages `natbib`, `booktabs`, `siunitx`, `geometry`, `microtype`, `hyperref`, `xcolor`, `lmodern`; for `make figures`: Python >= 3.9 with `pandas`, `numpy`, `matplotlib` (the `patentcodes` loader is imported from `../src`, no install needed). Bibliography: BibTeX via natbib (author-year).

## Where figures and tables come from
All come from `scripts/make_all.py`, which reads the CSVs in `data/` read-only.

| Output | Data |
|---|---|
| `tables/scheme_overview.tex` | all `data/*/*.csv` |
| `tables/y02.tex` | `data/y02/y02_y04s.csv` |
| `tables/hierarchy.tex` | `envtech.csv`, `envtech_expanded.csv`, `ipc_gi.csv`, `jee_srivastav.csv`, `y02_y04s.csv` |
| `tables/granularity.tex` | all schemes (`code` column) |
| `tables/categories.tex` | all schemes with a `category` column |
| `tables/exact_overlap.tex` | `envtech_expanded.csv`, `ipc_gi.csv` |
| `tables/jee_srivastav_matrix.tex` | `jee_srivastav.csv` |
| `figures/rows_per_scheme.pdf` | all schemes (row counts, `category`) |
| `figures/subclass_overlap.pdf` | all schemes (subclass sets) |
| `figures/top_level_composition.pdf` | `envtech.csv`, `ipc_gi.csv` |

Generated files are committed so the PDF builds without running Python. `main.pdf` and LaTeX auxiliary files are git-ignored.
