# API 快速參考

## 🚀 啟動應用

```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 📋 核心 API 端點

### 第 1 層：技能元數據
```bash
GET http://localhost:8000/api/skills
```

### 第 2 層：技能詳情
```bash
GET http://localhost:8000/api/skills/{skill_id}
```

### 第 3 層：執行操作
```bash
POST http://localhost:8000/api/skills/{skill_id}/{operation_id}/execute
Content-Type: application/json
```

### 調試：快取統計
```bash
GET http://localhost:8000/api/cache/stats
```

---

## 🧪 快速測試命令

### 列表技能
```bash
curl http://localhost:8000/api/skills
```

### 獲取技能詳情
```bash
curl http://localhost:8000/api/skills/text-processor
```

### Lowercase
```bash
curl -X POST http://localhost:8000/api/skills/text-processor/lowercase/execute \
  -H "Content-Type: application/json" \
  -d '{"text": "HELLO WORLD"}'
```

### Uppercase
```bash
curl -X POST http://localhost:8000/api/skills/text-processor/uppercase/execute \
  -H "Content-Type: application/json" \
  -d '{"text": "hello world"}'
```

### Reverse
```bash
curl -X POST http://localhost:8000/api/skills/text-processor/reverse/execute \
  -H "Content-Type: application/json" \
  -d '{"text": "HELLO"}'
```

### 快取狀態
```bash
curl http://localhost:8000/api/cache/stats
```

---

## 📚 文檔入口

| 資源 | 網址 |
|------|------|
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| OpenAPI JSON | http://localhost:8000/openapi.json |

---

## 🎯 技能與操作對應表

### text-processor
| 操作 ID | 操作名稱 | 功能 |
|---------|---------|------|
| lowercase | Convert to Lowercase | 轉換為小寫 |
| uppercase | Convert to Uppercase | 轉換為大寫 |
| reverse | Reverse Text | 反轉字符 |

---

## ✅ 測試結果一覽

| 層級 | 操作 | 狀態 | 執行時間 |
|------|------|------|---------|
| 1 | 列表技能 | ✅ 成功 | ~5ms |
| 2 | 技能詳情 | ✅ 成功 | ~3ms |
| 3 | lowercase | ✅ 成功 | ~27ms |
| 3 | uppercase | ✅ 成功 | ~28ms |
| 3 | reverse | ✅ 成功 | ~27ms |

---

## 🔧 有用的命令

### 格式化 JSON 輸出
```bash
curl <url> | python -m json.tool
```

### 僅查看响应头
```bash
curl -i http://localhost:8000/api/skills
```

### 追蹤請求詳情
```bash
curl -v http://localhost:8000/api/skills
```

### 測試 POST 請求
```bash
curl -X POST http://localhost:8000/... \
  -H "Content-Type: application/json" \
  -d '{"key": "value"}'
```

---

## 📊 API 響應格式

### 成功響應
```json
{
    "code": 200,
    "message": "success",
    "data": { ... },
    "errors": null
}
```

### 錯誤響應
```json
{
    "code": 404,
    "message": "Not Found",
    "detail": "..."
}
```

---

## 🔍 常見狀態碼

| 狀態碼 | 說明 |
|-------|------|
| 200 | 成功 |
| 404 | 資源不存在 |
| 422 | 驗證錯誤 |
| 500 | 伺服器錯誤 |

---

## 📝 配置文件

### .env
```
APP_PORT=8000
APP_HOST=0.0.0.0
DEBUG=True
SKILLS_DIR=./skills
DEFAULT_SKILL_TIMEOUT=30
CACHE_TTL_METADATA=3600
CACHE_TTL_MARKDOWN=3600
```

---

## 📂 項目結構

```
backend/
├── app/
│   ├── core/           # 核心邏輯
│   ├── api/            # API 端點
│   ├── models/         # 數據模型
│   └── main.py         # FastAPI 應用
├── skills/             # 技能包
│   └── text-processor/
├── tests/              # 測試
├── requirements.txt
├── .env
└── run.py
```

---

## 🚀 快速檢查清單

- [ ] 應用已啟動 (http://localhost:8000)
- [ ] 健康檢查通過
- [ ] 第 1 層 API 正常
- [ ] 第 2 層 API 正常
- [ ] 第 3 層 API 正常
- [ ] 可訪問 Swagger UI

---

## 📚 相關文檔

- [完整測試結果](./API_TEST_RESULTS.md)
- [詳細測試指南](./TESTING_GUIDE.md)
- [開發需求文檔](./DEVELOPMENT_REQUIREMENTS.md)
- [後端 README](../backend/README.md)
