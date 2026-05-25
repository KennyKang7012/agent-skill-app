# 測試指南

完整的 Agent-Skill Framework API 測試步驟與命令集合。

## 快速開始

### 1. 初始化環境

```bash
cd /Users/kennykang/Desktop/VibeProj/agent-skill-app
bash setup.sh
```

### 2. 啟動應用

```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

應用將在 `http://localhost:8000` 啟動

### 3. 驗證啟動

在另一個終端執行：

```bash
curl http://localhost:8000/api/health
```

**預期結果**：
```json
{"status": "ok"}
```

---

## 三層 API 測試

### 🎯 第 1 層：技能元數據列表

**用途**：快速查看所有可用技能及其子操作

**命令**：
```bash
curl -s http://localhost:8000/api/skills | python -m json.tool
```

**參數**：無

**預期結果**：
- HTTP 狀態碼：200
- 返回所有技能的元數據列表
- 包含每個技能的操作定義

**性能指標**：快速返回（緩存加載）

---

### 🎯 第 2 層：技能詳情

**用途**：獲取特定技能的完整信息，包括 Markdown 指令

**命令**：
```bash
curl -s http://localhost:8000/api/skills/text-processor | python -m json.tool
```

**參數**：
- `{skill_id}`：技能識別符（例如：`text-processor`）

**預期結果**：
- HTTP 狀態碼：200
- 技能元數據
- 完整的 Markdown 指令內容
- 操作詳細定義和示例

**性能指標**：緩存後快速返回

---

### 🎯 第 3 層：操作執行

**用途**：實際執行技能操作並獲取結果

#### 3.1 Lowercase 操作

```bash
curl -s -X POST http://localhost:8000/api/skills/text-processor/lowercase/execute \
  -H "Content-Type: application/json" \
  -d '{"text": "HELLO WORLD"}'
```

**參數**：
- `text`：需要轉換為小寫的文字

**預期結果**：
```json
{
    "code": 200,
    "message": "success",
    "data": {
        "status": "success",
        "result": "hello world",
        "skill_id": "text-processor",
        "operation_id": "lowercase",
        "execution_time": 0.027,
        "timestamp": "2026-05-26T05:17:38.953196"
    }
}
```

**執行時間**：約 27ms

---

#### 3.2 Uppercase 操作

```bash
curl -s -X POST http://localhost:8000/api/skills/text-processor/uppercase/execute \
  -H "Content-Type: application/json" \
  -d '{"text": "hello world"}'
```

**參數**：
- `text`：需要轉換為大寫的文字

**預期結果**：
```json
{
    "code": 200,
    "message": "success",
    "data": {
        "status": "success",
        "result": "HELLO WORLD",
        "skill_id": "text-processor",
        "operation_id": "uppercase",
        "execution_time": 0.028,
        "timestamp": "2026-05-26T05:17:49.909282"
    }
}
```

**執行時間**：約 28ms

---

#### 3.3 Reverse 操作

```bash
curl -s -X POST http://localhost:8000/api/skills/text-processor/reverse/execute \
  -H "Content-Type: application/json" \
  -d '{"text": "HELLO"}'
```

**參數**：
- `text`：需要反轉的文字

**預期結果**：
```json
{
    "code": 200,
    "message": "success",
    "data": {
        "status": "success",
        "result": "OLLEH",
        "skill_id": "text-processor",
        "operation_id": "reverse",
        "execution_time": 0.027,
        "timestamp": "2026-05-26T05:18:01.034296"
    }
}
```

**執行時間**：約 27ms

---

## 調試端點

### 快取統計

```bash
curl -s http://localhost:8000/api/cache/stats | python -m json.tool
```

**返回信息**：
- 元數據快取條目數
- Markdown 快取條目數
- Agent 初始化狀態

```json
{
    "code": 200,
    "message": "success",
    "data": {
        "cache": {
            "metadata_entries": 1,
            "markdown_entries": 0,
            "total_entries": 1
        },
        "initialized": true
    }
}
```

---

## 使用 Postman 測試

### 1. 創建新請求

#### 第 1 層：
- **方法**：GET
- **URL**：`http://localhost:8000/api/skills`

#### 第 2 層：
- **方法**：GET
- **URL**：`http://localhost:8000/api/skills/text-processor`

#### 第 3 層 (Lowercase)：
- **方法**：POST
- **URL**：`http://localhost:8000/api/skills/text-processor/lowercase/execute`
- **Headers**：`Content-Type: application/json`
- **Body (JSON)**：
  ```json
  {
    "text": "HELLO WORLD"
  }
  ```

---

## 使用 Swagger UI 測試

訪問 **http://localhost:8000/docs** 即可使用互動式 API 文檔

### 功能：
1. 查看所有可用端點
2. 直接在網頁上執行請求
3. 自動生成客戶端代碼
4. 實時查看 API 文檔

---

## 單元測試

### 運行測試

```bash
cd backend
pytest tests/ -v
```

### 查看測試覆蓋

```bash
pytest tests/ --cov=app --cov-report=html
```

---

## 錯誤測試

### 測試不存在的技能

```bash
curl -s http://localhost:8000/api/skills/non-existent
```

**預期**：
```json
{
    "code": 404,
    "message": "Not Found",
    "detail": "Skill not found: non-existent"
}
```

### 測試不存在的操作

```bash
curl -s -X POST http://localhost:8000/api/skills/text-processor/invalid-op/execute \
  -H "Content-Type: application/json" \
  -d '{"text": "test"}'
```

**預期**：
```json
{
    "code": 404,
    "message": "Not Found",
    "detail": "Operation not found: invalid-op"
}
```

### 測試無效的 JSON

```bash
curl -s -X POST http://localhost:8000/api/skills/text-processor/lowercase/execute \
  -H "Content-Type: application/json" \
  -d 'invalid json'
```

**預期**：HTTP 422 (驗證錯誤)

---

## 性能測試

### 壓力測試（使用 Apache Bench）

```bash
# 向 lowercase 端點發送 1000 請求，並發 10
ab -n 1000 -c 10 \
  -T "application/json" \
  -p data.json \
  http://localhost:8000/api/skills/text-processor/lowercase/execute
```

其中 `data.json` 包含：
```json
{"text": "HELLO WORLD"}
```

### 並發測試（使用 wrk）

```bash
wrk -t4 -c100 -d30s http://localhost:8000/api/skills
```

---

## 完整測試清單

- [ ] 環境初始化
- [ ] 應用啟動
- [ ] 健康檢查
- [ ] 第 1 層 API（技能列表）
- [ ] 第 2 層 API（技能詳情）
- [ ] 第 3 層 API - Lowercase
- [ ] 第 3 層 API - Uppercase
- [ ] 第 3 層 API - Reverse
- [ ] 快取統計端點
- [ ] 錯誤處理（404）
- [ ] 錯誤處理（422）
- [ ] Swagger UI 訪問
- [ ] ReDoc 訪問
- [ ] 單元測試通過
- [ ] 性能測試完成

---

## 疑難排解

### 端口被佔用

```bash
# 查找佔用 8000 端口的進程
lsof -i :8000

# 終止進程
kill -9 <PID>
```

### 虛擬環境問題

```bash
# 重新創建虛擬環境
rm -rf backend/venv
python3 -m venv backend/venv
source backend/venv/bin/activate
pip install -r backend/requirements.txt
```

### 技能加載失敗

檢查：
1. `backend/skills/` 目錄結構
2. `SKILL.md` 文件存在
3. `scripts/handler_*.py` 文件存在和可執行

```bash
# 驗證技能結構
find backend/skills -type f -name "SKILL.md"
find backend/skills -type f -name "handler_*.py"
```

---

## 相關連結

- [API 測試結果](./API_TEST_RESULTS.md)
- [開發需求文檔](./DEVELOPMENT_REQUIREMENTS.md)
- [後端 README](../backend/README.md)
- [FastAPI 文檔](https://fastapi.tiangolo.com/)
