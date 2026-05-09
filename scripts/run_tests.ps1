# Windows PowerShell
# 1) 创建虚拟环境
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2) 安装依赖
pip install -r requirements.txt

# 3) （可选）拷贝环境变量示例
# Copy-Item .env.example .env

# 4) 运行
pytest -m e2e --config config -s --alluredir=allure-results --clean-alluredir
