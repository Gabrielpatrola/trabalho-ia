#!/usr/bin/env bash
# Monta versões independentes no diretório temporário e publica só após a validação.
set -euo pipefail
cd "$(dirname "$0")"
runtime="${CODEX_RUNTIME:-$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies}"
export SKILL_DIR="${SKILL_DIR:-$HOME/.codex/plugins/cache/openai-primary-runtime/presentations/26.1213.11034/skills/presentations}"
export RUNTIME_PYTHON="${RUNTIME_PYTHON:-$runtime/python/bin/python3}"
node_bin="${RUNTIME_NODE:-$runtime/node/bin/node}"
modules="${RUNTIME_NODE_MODULES:-$runtime/node/node_modules}"
export RUNTIME_NODE_MODULES="$modules"
export RUNTIME_NODE="$node_bin"
export PATH="$runtime/bin/override:$PATH"
mkdir -p .build
export XDG_CACHE_HOME="$PWD/.build/cache"
mkdir -p "$XDG_CACHE_HOME"
if [ ! -e .build/node_modules ]; then ln -s "$modules" .build/node_modules; fi
export BUILD_DIR
BUILD_DIR=$(mktemp -d "$PWD/.build/edicao.XXXXXX")
mkdir -p "$BUILD_DIR/final"
cp slides.mjs "$BUILD_DIR/"
"$node_bin" --check "$BUILD_DIR/slides.mjs"
"$node_bin" "$BUILD_DIR/slides.mjs"
soffice --headless --convert-to pdf --outdir "$BUILD_DIR/final" "$BUILD_DIR/final/RSDD.pptx"
"$RUNTIME_PYTHON" conferir.py "$BUILD_DIR"
pdftoppm -png -scale-to 1280 "$BUILD_DIR/final/RSDD.pdf" "$BUILD_DIR/pagina"
cp "$BUILD_DIR/final/"{RSDD.pptx,RSDD.pdf,Referencias.pptx,roteiro.md} .
printf 'Imagens para conferência em %s\n' "$BUILD_DIR"
