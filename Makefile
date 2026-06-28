# Minimal Sphinx makefile for ASCICat docs
SPHINXOPTS    ?=
SPHINXBUILD   ?= sphinx-build
SOURCEDIR     = .
BUILDDIR      = _build

help:
	@$(SPHINXBUILD) -M help "$(SOURCEDIR)" "$(BUILDDIR)" $(SPHINXOPTS) $(O)

clean:
	rm -rf "$(BUILDDIR)"

serve: html
	@python3 -m http.server --directory "$(BUILDDIR)/html" 8000

.PHONY: help clean serve Makefile

# Catch-all: route unknown targets (e.g. `make html`) to sphinx-build
%: Makefile
	@$(SPHINXBUILD) -M $@ "$(SOURCEDIR)" "$(BUILDDIR)" $(SPHINXOPTS) $(O)
