# Agent-Skill Framework - Backend

基於 Anthropic 官方 Agent Skills 標準的智能體技能框架。

## 專案結構

```
backend/
├── app/
│   ├── core/                    # 核心模塊
│   │   ├── skill_loader.py      # SKILL.md 加載器
│   │   ├── cache_manager.py     # 緩存管理
│   │   ├── executor.py          # 執行引擎
│   │   └── agent.py             # Agent 協調器
│   ├── api/
│   │   └── endpoints.py         # FastAPI 路由
│   ├── models/
│   │   └── schemas.py           # Pydantic 數據模型
│   └── main.py                  # FastAPI 應用
├── skills/                       # 技能包目錄
│   └── text-processor/           # 示例技能包
│       ├── SKILL.md             # 技能定義
│       └── scripts/
│           ├── handler_lowercase.py
│           ├── handler_uppercase.py
│           └── handler_reverse.py
├── tests/                        # 單元測試
├── requirements.txt
├── .env
└── run.py                        # 啟動腳本
```

## 快速開始

### 1. 安裝依賴

```bash
cd backend
python -m venv venv
source venv/bin/activate  # macOS/Linux
# 或
venv\Scripts\activate  # Windows

pip install -r requirements.txt
```

### 2. 配置環境變量

編輯 `.env` 文件，根據需要調整：

```bash
APP_PORT=8000
APP_HOST=0.0.0.0
DEBUG=True
SKILLS_DIR=./skills
```

### 3. 運行應用

```bash
python run.py
```

應用將在 `http://localhost:8000` 啟動

### 4. 訪問 API 文檔

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API 端點

### 第 1 層：列表技能

**請求**：
```
GET /api/skills
```

**響應**：
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "skill_id": "text-processor",
      "name": "Text Processor",
      "description": "Provides text transformation...",
      "operations": [...]
    }
  ]
}
```

### 第 2 層：獲取技能詳情

**請求**：
```
GET /api/skills/{skill_id}
```

**響應**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "skill_id": "text-processor",
    "name": "Text Processor",
    "markdown": "# Text Processor\n...",
    "operations": [...]
  }
}
```

### 第 3 層：執行操作

**請求**：
```
POST /api/skills/{skill_id}/{operation_id}/execute
Content-Type: application/json

{
  "text": "HELLO WORLD"
}
```

**響應**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "skill_id": "text-processor",
    "operation_id": "lowercase",
    "status": "success",
    "result": {
      "result": "hello world"
    },
    "execution_time": 0.023,
    "timestamp": "2026-05-26T10:30:00"
  }
}
```

## 測試

### 運行單元測試

```bash
pytest tests/ -v
```

### 手動測試 API

使用 curl：

```bash
# 列表技能
curl http://localhost:8000/api/skills

# 獲取技能詳情
curl http://localhost:8000/api/skills/text-processor

# 執行操作
curl -X POST http://localhost:8000/api/skills/text-processor/lowercase/execute \
  -H "Content-Type: application/json" \
  -d '{"text": "HELLO WORLD"}'
```

## 核心概念

### 三層漸進式揭露

1. **第 1 層**：元數據（始終加載）
   - 應用啟動時自動加載
   - 快速返回技能列表

2. **第 2 層**：指令（按需加載）
   - 用戶點擊技能時加載
   - 包含 Markdown 文檔和詳細定義

3. **第 3 層**：資源和代碼（執行時按需）
   - 通過子進程執行 handler 文件
   - stdin/stdout 進行 JSON 通信

### 技能包結構

每個技能包包含：

- `SKILL.md`：包含 YAML frontmatter 和 Markdown 指令
- `scripts/handler_{operation}.py`：每個子操作的執行器

### 執行流程

```
請求 → API 驗證 → Agent 協調 → Executor → subprocess → handler.py
                                              ↓
                              stdin (JSON input)
                                              ↓
                              stdout (JSON output)
                                              ↓
                              返回結果給客戶端
```

## 開發

### 創建新技能包

1. 在 `backend/skills/{skill_id}/` 下創建目錄

2. 創建 `SKILL.md`（包含 YAML frontmatter）

3. 創建 `scripts/handler_{operation_id}.py`

4. 確保 handler 文件可執行：
   ```bash
   chmod +x backend/skills/{skill_id}/scripts/handler_*.py
   ```

5. 重啟應用

### Handler 文件規範

- 接收 JSON 輸入（stdin）
- 返回 JSON 輸出（stdout）
- 必須包含 `status` 字段：`success` 或 `error`
- 錯誤情況返回 `error` 和 `error_type`

## 配置

編輯 `.env` 配置以下參數：

| 參數 | 說明 | 默認值 |
|------|------|--------|
| `APP_PORT` | API 服務端口 | 8000 |
| `APP_HOST` | 綁定地址 | 0.0.0.0 |
| `DEBUG` | 調試模式 | False |
| `SKILLS_DIR` | 技能包目錄 | ./skills |
| `DEFAULT_SKILL_TIMEOUT` | 默認超時時間（秒） | 30 |
| `CACHE_TTL_METADATA` | 元數據快取時間（秒） | 3600 |
| `CACHE_TTL_MARKDOWN` | Markdown 快取時間（秒） | 3600 |

## 常見問題

### Q: 如何添加新技能？
A: 在 `backend/skills/` 下創建新目錄，包含 `SKILL.md` 和 `scripts/` 目錄。

### Q: Handler 如何傳遞錯誤信息？
A: 返回 JSON 對象，包含 `status: "error"` 和 `error` 字段。

### Q: 如何設置更長的超時時間？
A: 修改 `.env` 中的 `DEFAULT_SKILL_TIMEOUT` 或通過 API 參數指定。

## 許可證

MIT
