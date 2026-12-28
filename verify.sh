#!/usr/bin/env bash
# 一键复验脚本：在干净环境中构建参考成品并运行单元测试与浏览器 E2E 测试。
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "=== [1/3] Install & build reference (React 18 + Vite 5) ==="
(
  cd reference
  npm ci --no-audit --no-fund
  npm run build
)

echo "=== [2/3] Run pure calculation unit tests ==="
node --test tests/calc.test.mjs

echo "=== [3/3] Run browser E2E tests (self-managed http.server) ==="
if command -v python >/dev/null 2>&1; then
  PYTHONIOENCODING=utf-8 python -X utf8 tests/e2e_test.py
else
  PYTHONIOENCODING=utf-8 python3 -X utf8 tests/e2e_test.py
fi

echo "=== ALL VERIFICATION STEPS PASSED ==="
