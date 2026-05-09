#!/usr/bin/env bash
set -e

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

# 可选：cp .env.example .env 并编辑

pytest -m e2e --config config -s --alluredir=allure-results --clean-alluredir
