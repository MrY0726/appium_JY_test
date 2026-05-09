#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

RESULTS_DIR="${ALLURE_RESULTS_DIR:-allure-results}"
REPORT_DIR="${ALLURE_REPORT_DIR:-allure-report}"

if ! command -v allure >/dev/null 2>&1; then
  echo "未检测到 allure 命令，请先安装 Allure CLI。"
  echo "macOS 可执行：brew install allure"
  exit 1
fi

if [ ! -d "${RESULTS_DIR}" ]; then
  echo "未找到 ${RESULTS_DIR}，请先执行 scripts/run_allure.sh 生成测试结果。"
  exit 1
fi

echo "生成 Allure HTML 报告..."
allure generate "${RESULTS_DIR}" -o "${REPORT_DIR}" --clean

echo "打开 Allure 报告..."
allure open "${REPORT_DIR}"
