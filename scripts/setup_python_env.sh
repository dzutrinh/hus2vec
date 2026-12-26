#!/bin/sh
# Creates the project virtual environment (.venv) and installs the Python
# dependencies of the HUS2Vec scripts, including gensim and scikit-learn for
# faithful reproduction of the Sqn2Vec embedding and classification.
#
# usage: ./scripts/setup_python_env.sh [python-executable]
# then:  .venv/bin/python3 scripts/hus2vec_benchmark.py --datasets aslbu
set -e
cd "$(dirname "$0")/.."
PY="${1:-python3}"
if [ ! -x .venv/bin/python3 ]; then
  echo "creating .venv with $PY ($($PY --version 2>&1))"
  "$PY" -m venv .venv
fi
.venv/bin/python3 -m pip install --upgrade pip setuptools wheel
.venv/bin/python3 -m pip install -r requirements.txt

# macOS: the xgboost wheel needs libomp.dylib and only looks in Homebrew's libomp folder.
# Without Homebrew's libomp, point it at the copy bundled with scikit-learn (inside .venv).
if [ "$(uname)" = "Darwin" ] && ! .venv/bin/python3 -c "import xgboost" >/dev/null 2>&1; then
  XGB_LIB=$(ls .venv/lib/python*/site-packages/xgboost/lib/libxgboost.dylib 2>/dev/null | head -1)
  OMP_DIR=$(cd "$(dirname "$(ls .venv/lib/python*/site-packages/sklearn/.dylibs/libomp.dylib | head -1)")" && pwd)
  if [ -n "$XGB_LIB" ] && [ -n "$OMP_DIR" ]; then
    echo "xgboost: using scikit-learn's libomp ($OMP_DIR)"
    ln -sf "$OMP_DIR/libomp.dylib" "$(dirname "$XGB_LIB")/libomp.dylib"
    install_name_tool -add_rpath "@loader_path" "$XGB_LIB" 2>/dev/null || true
  fi
fi
echo
echo "installed versions:"
.venv/bin/python3 - <<'PYEOF'
import importlib
for m in ("numpy", "scipy", "matplotlib", "gensim", "sklearn", "xgboost", "torch"):
    try:
        mod = importlib.import_module(m)
        print(f"  {m:<11} {mod.__version__}")
    except Exception as e:  # noqa: BLE001
        print(f"  {m:<11} FAILED: {e}")
PYEOF
echo
echo "use: .venv/bin/python3 scripts/<script>.py ..."
