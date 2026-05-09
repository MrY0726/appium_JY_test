#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

RESULTS_DIR="${ALLURE_RESULTS_DIR:-allure-results}"
CONFIG_PATH="${APPIUM_CONFIG:-config}"

if [ ! -x ".venv/bin/pytest" ]; then
  echo "未找到 .venv/bin/pytest，请先创建虚拟环境并安装依赖。"
  echo "可执行：python3 -m venv .venv && .venv/bin/pip install -r requirements.txt"
  exit 1
fi

echo "开始执行 pytest，并生成 Allure 原始结果..."
echo "配置文件: ${CONFIG_PATH}"
echo "结果目录: ${RESULTS_DIR}"

".venv/bin/pytest" \
  -m e2e \
  --config "${CONFIG_PATH}" \
  -s \
  --alluredir="${RESULTS_DIR}" \
  --clean-alluredir \
  "$@"
