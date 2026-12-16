#!/usr/bin/env bash
# A compilação usa os arquivos .tex e PNG já incluídos no pacote.
set -eu
cd "$(dirname "$0")"
mkdir -p ../tmp/latex ../output/pdf
export TECTONIC_CACHE_DIR="${TECTONIC_CACHE_DIR:-$PWD/../tmp/tex-cache}"
tectonic --keep-logs --keep-intermediates --outdir ../tmp/latex "$@" main.tex
if grep -Ei 'undefined (references|citations)|Citation .+undefined|Reference .+undefined|Overfull|Missing character|LaTeX Font Warning' ../tmp/latex/main.log ||
   grep -Ei '^Warning--|error message' ../tmp/latex/main.blg; then
    echo "Verifique a saída do LaTeX e do BibTeX em tmp/latex." >&2
    exit 1
fi
cp ../tmp/latex/main.pdf ../output/pdf/artigo.pdf
