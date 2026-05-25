#!/bin/bash

# Agent-Skill Framework - 項目初始化腳本

echo "🚀 初始化 Agent-Skill Framework 項目..."
echo ""

# 檢查 Python 版本
echo "✓ 檢查 Python 版本..."
python3 --version

echo ""
echo "✓ 進入 backend 目錄..."
cd backend

# 創建虛擬環境
if [ ! -d "venv" ]; then
    echo "✓ 創建 Python 虛擬環境..."
    python3 -m venv venv
else
    echo "✓ 虛擬環境已存在"
fi

# 激活虛擬環境
echo "✓ 激活虛擬環境..."
source venv/bin/activate

# 升級 pip
echo "✓ 升級 pip..."
pip install --upgrade pip

# 安裝依賴
echo "✓ 安裝依賴..."
pip install -r requirements.txt

# 使 handler 文件可執行
echo "✓ 設置 handler 文件權限..."
chmod +x skills/*/scripts/*.py

echo ""
echo "✅ 初始化完成！"
echo ""
echo "📋 後續步驟："
echo "1. 激活虛擬環境：source backend/venv/bin/activate"
echo "2. 運行應用：python backend/run.py"
echo "3. 訪問 API：http://localhost:8000/docs"
echo ""
