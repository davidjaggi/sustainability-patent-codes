# Build the technical paper.  Usage: make -C paper all
export OPENBLAS_NUM_THREADS ?= 2
export OMP_NUM_THREADS ?= 2
PYTHON ?= python3

.PHONY: all figures pdf clean

all: figures pdf

# Regenerates figures/*.pdf and tables/*.tex from the repository data (read-only).
figures:
	$(PYTHON) scripts/make_all.py

pdf:
	latexmk -pdf main.tex

clean:
	latexmk -C main.tex
	rm -f *.aux *.log *.bbl *.blg *.fls *.fdb_latexmk *.out *.synctex.gz *.bcf *.run.xml sections/*.aux
