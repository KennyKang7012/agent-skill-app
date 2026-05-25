# Agent-Skill 框架開發需求文件

## 1. 項目概述

### 1.1 核心目標
開發一個 **Python + FastAPI 後端** + **Web UI 前端** 的完整系統，基於 **Anthropic 官方 Agent Skills 標準**，實現 Agent 動態加載和協調執行 Python 技能包，並將結果返回給用戶。

### 1.2 核心參考
- **官方文檔**：https://platform.claude.com/docs/zh-TW/agents-and-tools/agent-skills/overview
- **開源示例**：https://github.com/anthropics/skills
- **標準架構**：漸進式揭露 + YAML frontmatter metadata + 子進程隔離執行

### 1.3 技術棧

| 組件 | 技術 | 說明 |
|------|------|------|
| **後端** | Python 3.8+ | 運行環境 |
| **Web 框架** | FastAPI | 高性能 REST API 框架 |
| **異步** | asyncio / Pydantic | 異步任務處理和數據驗證 |
| **前端** | JavaScript + HTML + CSS | Web 用戶界面 |
| **技能執行** | subprocess + stdin/stdout | 子進程隔離執行 Python 腳本 |
| **標準** | YAML frontmatter | Agent Skills 標準 metadata |

### 1.4 用戶需求

1. ✅ **基於官方 Agent Skills 標準**
   - SKILL.md 包含 YAML frontmatter（metadata）+ Markdown 指令
   - 支持 YAML frontmatter 定義子技能

2. ✅ **自動加載和漸進式揭露**（三個層級）
   - **第 1 層**：應用啟動時自動加載 metadata（YAML frontmatter）
   - **第 2 層**：用戶選擇技能時加載 SKILL.md Markdown 指令部分
   - **第 3 層**：執行技能時調用 scripts/handler 文件
   - 支持內存快取，避免重複加載

3. ✅ **分層子技能結構**
   - 技能包包含多個子技能（如 text-processor 包含 lowercase、uppercase、reverse）
   - 每個子技能有獨立的 handler 文件（`scripts/handler_{operation}.py`）
   - 通過 stdin/stdout JSON 通信

4. ✅ **標準化執行模型**
   - handler 文件接收 JSON 輸入（stdin）
   - 執行業務邏輯
   - 返回 JSON 輸出（stdout）
   - 支持錯誤捕獲和堆棧追蹤

5. ✅ **Web UI 用戶交互**
   - 列表展示可用技能（第 1 層）
   - 動態展開技能詳情和指令（第 2 層）
   - 動態生成執行表單
   - 實時顯示執行結果

---

## 2. 檔案結構與標準

### 2.1 技能包檔案結構（官方標準）

```
skills/
├── weather-lookup/
│   ├── SKILL.md                    # 必須：技能定義（YAML frontmatter + 指令）
│   └── scripts/
│       └── handler.py              # 統一執行入口（接收操作參數）
│
├── text-processor/                 # 包含多個子技能的技能包
│   ├── SKILL.md                    # 包含所有子技能的 YAML 定義
│   ├── editing.md                  # 可選：詳細文檔（第 3 層資源）
│   ├── examples.md                 # 可選：使用示例
│   └── scripts/
│       ├── handler_lowercase.py    # 子技能 1：轉小寫
│       ├── handler_uppercase.py    # 子技能 2：轉大寫
│       └── handler_reverse.py      # 子技能 3：反轉文本
│
└── calculator/                     # 包含多個子技能
    ├── SKILL.md
    └── scripts/
        ├── handler_add.py
        ├── handler_subtract.py
        └── handler_multiply.py
```

### 2.2 技能包的三個層級

| 層級 | 內容類型 | 文件 | 加載時機 | 代幣成本 |
|------|---------|------|---------|--------|
| **第 1 層** | 中繼資料 | SKILL.md YAML frontmatter | 應用啟動時 | 每個技能 ~100 tokens |
| **第 2 層** | 指令 | SKILL.md Markdown 主體 | 用戶選擇時 | 最多 5k tokens |
| **第 3 層** | 資源 + 程式碼 | scripts/、編輯.md 等 | 執行時按需 | 實際無限制 |

**漸進式揭露示意**：
```
啟動階段
├─ 載入所有技能的 metadata（SKILL.md YAML）
└─ 快取到內存，前端展示

用戶交互
├─ 用戶點擊某技能
├─ 後端讀取 SKILL.md Markdown 部分
├─ 前端展示指令和子技能列表
└─ 快取到內存

執行階段  
├─ 用戶選擇子技能並提交
├─ 後端調用 scripts/handler_{operation}.py
├─ 通過 stdin 傳遞 JSON 輸入
├─ 捕獲 stdout JSON 輸出
└─ 返回結果給前端
```

---

## 3. SKILL.md 標準格式

### 3.1 SKILL.md 結構

每個技能包必須包含 `SKILL.md` 文件，結構如下：

```markdown
---
name: text-processor
description: Provides text transformation operations including lowercase, uppercase, and string reversal. Use when working with text manipulation tasks.
operations:
  - id: lowercase
    name: Convert to Lowercase
    description: Transform text to lowercase
    handler: handler_lowercase.py
    input_schema:
      type: object
      properties:
        text:
          type: string
          description: The text to convert
      required:
        - text
    output_schema:
      type: object
      properties:
        result:
          type: string
          description: The converted text
    examples:
      - input: {"text": "HELLO WORLD"}
        output: {"result": "hello world"}
  
  - id: uppercase
    name: Convert to Uppercase
    description: Transform text to uppercase
    handler: handler_uppercase.py
    input_schema:
      type: object
      properties:
        text:
          type: string
          description: The text to convert
      required:
        - text
    output_schema:
      type: object
      properties:
        result:
          type: string
    examples:
      - input: {"text": "hello world"}
        output: {"result": "HELLO WORLD"}

  - id: reverse
    name: Reverse Text
    description: Reverse the characters in text
    handler: handler_reverse.py
    input_schema:
      type: object
      properties:
        text:
          type: string
      required:
        - text
    output_schema:
      type: object
      properties:
        result:
          type: string
    examples:
      - input: {"text": "hello"}
        output: {"result": "olleh"}
---

# Text Processor

Text transformation utility providing multiple operations for string manipulation.

## Quick Start

Use the text processor to transform strings:

- **Lowercase**: Convert any text to lowercase
- **Uppercase**: Convert any text to uppercase  
- **Reverse**: Reverse the character order

## Best Practices

1. **Large Texts**: For very large texts, consider breaking into chunks
2. **Performance**: Operations are optimized for strings up to 1MB
3. **Unicode**: Full Unicode support including emojis and special characters

## Examples

### Lowercase Operation
Input: "Hello World"
Output: "hello world"

### Working with Different Languages
Input: "CAFÉ FRANÇAIS"
Output: "café français"
```

### 3.2 SKILL.md YAML Frontmatter 規範

**必需欄位**：
- `name`：技能包識別符（小寫、連字號分隔，max 64 chars）
- `description`：技能功能說明（max 1024 chars，包括何時使用）
- `operations`：子技能陣列

**operations 陣列中每個子技能**：
- `id`：子技能識別符（用於 API 調用）
- `name`：可讀名稱
- `description`：子技能功能說明
- `handler`：對應的 handler 文件名
- `input_schema`：JSON Schema 定義輸入
- `output_schema`：JSON Schema 定義輸出
- `examples`：輸入/輸出示例陣列

---

## 4. Handler 文件設計

### 4.1 Handler 文件模板

`scripts/handler_lowercase.py` 示例：

```python
#!/usr/bin/env python3
"""
Text processor - lowercase operation handler.

Receives JSON input via stdin, processes, and outputs JSON to stdout.
"""

import json
import sys
from typing import Any, Dict


def handler(input_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Process the input and return output.
    
    Args:
        input_data: Dictionary with 'text' key
        
    Returns:
        Dictionary with 'result' key containing lowercased text
    """
    try:
        text = input_data.get("text", "")
        if not isinstance(text, str):
            raise ValueError("Input 'text' must be a string")
        
        result = text.lower()
        
        return {
            "result": result,
            "status": "success"
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "error_type": type(e).__name__
        }


if __name__ == "__main__":
    try:
        # Read JSON from stdin
        input_data = json.load(sys.stdin)
        
        # Process
        output = handler(input_data)
        
        # Write JSON to stdout
        json.dump(output, sys.stdout)
        sys.stdout.flush()
        
    except json.JSONDecodeError as e:
        error_output = {
            "status": "error",
            "error": f"Invalid JSON input: {str(e)}",
            "error_type": "JSONDecodeError"
        }
        json.dump(error_output, sys.stdout)
        sys.stdout.flush()
        sys.exit(1)
    except Exception as e:
        error_output = {
            "status": "error",
            "error": str(e),
            "error_type": type(e).__name__
        }
        json.dump(error_output, sys.stdout)
        sys.stdout.flush()
        sys.exit(1)
```

### 4.2 Handler 執行規範

**輸入**：
- 通過 `stdin` 接收 JSON 格式的輸入數據

**輸出**：
- 通過 `stdout` 返回 JSON 格式的結果
- 必須包含 `status` 字段：`"success"` 或 `"error"`

**錯誤處理**：
```json
{
  "status": "error",
  "error": "Error message",
  "error_type": "ExceptionType",
  "stack_trace": "Full stack trace (optional)"
}
```

**成功返回**：
```json
{
  "status": "success",
  "result": "..." 
}
```

---

## 5. 後端架構（FastAPI）

### 5.1 核心模塊設計

```python
backend/
├── app/
│   ├── core/
│   │   ├── skill_loader.py         # 加載 SKILL.md（解析 YAML）
│   │   ├── cache_manager.py        # 緩存 metadata 和 markdown
│   │   ├── executor.py             # 調用 handler 文件
│   │   └── agent.py                # 協調加載和執行
│   ├── api/
│   │   └── endpoints.py            # FastAPI 路由
│   ├── models/
│   │   └── schemas.py              # Pydantic 數據模型
│   └── main.py                     # FastAPI 應用
├── skills/                          # 技能包目錄（遵循結構）
├── tests/
└── requirements.txt
```

### 5.2 SkillLoader (`skill_loader.py`)

**核心方法**：
- `load_skill_metadata(skill_id)` → 解析 SKILL.md 的 YAML frontmatter
- `load_skill_markdown(skill_id)` → 讀取 SKILL.md 的 Markdown 主體
- `parse_frontmatter(content)` → 提取 YAML 和 Markdown

### 5.3 CacheManager (`cache_manager.py`)

**快取層級**：
- **L1**: metadata（YAML frontmatter）
- **L2**: markdown（指令部分）
- **自動過期**：可配置 TTL

### 5.4 Executor (`executor.py`)

**執行方式**：
```python
def execute_handler(skill_id: str, operation_id: str, input_data: dict, timeout: int = 30) -> dict:
    """
    通過子進程執行 handler 文件。
    
    1. 構建 handler 路徑：skills/{skill_id}/scripts/handler_{operation_id}.py
    2. 啟動子進程：subprocess.Popen(['python3', handler_path])
    3. 通過 stdin 傳遞 JSON 輸入
    4. 捕獲 stdout JSON 輸出
    5. 返回結果
    """
```

### 5.5 Agent (`agent.py`)

協調加載流程和快取管理。

---

## 6. API 端點設計

### 6.1 端點清單

| 方法 | 路由 | 功能 | 層級 | 返回 |
|------|------|------|------|------|
| GET | `/api/skills` | 列表所有技能（第 1 層） | 1 | metadata 列表 |
| GET | `/api/skills/{skill_id}` | 獲取技能詳情（第 2 層） | 2 | metadata + markdown |
| POST | `/api/skills/{skill_id}/{operation_id}/execute` | 執行子技能（第 3 層） | 3 | 執行結果 |
| GET | `/health` | 健康檢查 | - | `{"status": "ok"}` |

### 6.2 API 響應示例

**第 1 層：技能列表**
```json
{
  "code": 200,
  "data": [
    {
      "skill_id": "text-processor",
      "name": "Text Processor",
      "description": "Provides text transformation...",
      "operations": [
        {
          "id": "lowercase",
          "name": "Convert to Lowercase",
          "description": "Transform text to lowercase"
        }
      ]
    }
  ]
}
```

**第 2 層：技能詳情（包括 markdown）**
```json
{
  "code": 200,
  "data": {
    "skill_id": "text-processor",
    "name": "Text Processor",
    "description": "...",
    "markdown": "# Text Processor\n\nText transformation utility...",
    "operations": [
      {
        "id": "lowercase",
        "name": "Convert to Lowercase",
        "description": "...",
        "input_schema": {...},
        "output_schema": {...},
        "examples": [...]
      }
    ]
  }
}
```

**第 3 層：執行結果**
```json
{
  "code": 200,
  "data": {
    "skill_id": "text-processor",
    "operation_id": "lowercase",
    "status": "success",
    "result": {
      "result": "hello world"
    },
    "execution_time": 0.123,
    "timestamp": "2026-05-26T10:30:00Z"
  }
}
```

---

## 7. 前端交互流程

### 7.1 JavaScript 實現流程

```javascript
// 第 1 層：加載技能列表（應用啟動）
async function loadSkills() {
  const response = await fetch('/api/skills');
  const { data: skills } = await response.json();
  renderSkillList(skills);
}

// 第 2 層：用戶點擊技能時加載詳情
async function expandSkill(skillId) {
  const response = await fetch(`/api/skills/${skillId}`);
  const { data: skillDetails } = await response.json();
  renderSkillDetails(skillDetails);
}

// 第 3 層：執行操作
async function executeOperation(skillId, operationId, formData) {
  const response = await fetch(
    `/api/skills/${skillId}/${operationId}/execute`,
    {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(formData)
    }
  );
  const result = await response.json();
  displayResult(result.data);
}
```

---

## 8. 開發步驟（分階段）

### 階段 1：後端基礎（第 1 周）
- [ ] 項目初始化
- [ ] 實現 `SkillLoader`（解析 YAML frontmatter + markdown）
- [ ] 實現 `CacheManager`（三層快取）
- [ ] 實現 `Executor`（子進程調用）
- [ ] 實現 `Agent`（協調加載）
- [ ] 單元測試

### 階段 2：FastAPI 集成（第 2 周）
- [ ] 實現 3 個 API 端點
- [ ] Pydantic 數據模型
- [ ] 集成測試
- [ ] 錯誤處理和日誌

### 階段 3：示例技能包（第 2 周）
- [ ] 創建 text-processor 技能包（3 個子技能）
- [ ] 創建 calculator 技能包
- [ ] 測試和文檔

### 階段 4：前端（第 3 周）
- [ ] HTML/CSS/JS
- [ ] 三層加載流程實現
- [ ] 動態表單生成
- [ ] 結果展示

### 階段 5：集成和優化（第 4 周）
- [ ] 端到端測試
- [ ] 性能優化
- [ ] 文檔完善
- [ ] Docker 配置

---

## 9. 環境配置 (`.env`)

```bash
# 應用配置
APP_PORT=8000
APP_HOST=0.0.0.0
DEBUG=False

# 技能配置
SKILLS_DIR=./skills

# 執行配置
DEFAULT_SKILL_TIMEOUT=30
MAX_CONCURRENT_EXECUTIONS=10

# 快取配置
ENABLE_CACHE=True
CACHE_TTL_METADATA=3600      # metadata 快取時間（秒）
CACHE_TTL_MARKDOWN=3600      # markdown 快取時間（秒）
```

---

**文檔版本**：3.0（官方 Agent Skills 標準）  
**最後更新**：2026 年 5 月 26 日  
**狀態**：等待確認

1. ✅ **Skills 由 Python 開發**
   - 支持獨立 Python 腳本（`.py` 文件）
   - 支持完整 Python 包（帶 `setup.py`、依賴等）
   - 支持混合型（部分獨立腳本，部分完整包）

2. ✅ **自動加載和漸進式揭露**
   - 通過 `.env` 設定技能包資料夾路徑
   - **第一階段**：自動加載技能包的 metadata（名稱、描述）
   - **第二階段**：確認用戶意圖後，加載技能包中 `SKILL.md` 的指令部分
   - 支持內存快取，避免重複加載

3. ✅ **分層技能結構**
   - 支持技能包下的子技能/指令集（如：`text-processing` 包含 `lowercase`、`uppercase`、`reverse`）
   - 層級化的 metadata 結構
   - API 始終探露完整的子技能/指令集列表

4. ✅ **Agent 協調多個技能的執行**
   - 動態加載技能
   - 執行單個技能或子技能
   - 支持技能鏈（串聯執行）
   - 管理技能生命週期和依賴

5. ✅ **Web UI 用於用戶交互**
   - 列表展示可用技能（基本信息）
   - 動態展開子技能/指令集
   - 根據子技能 schema 動態生成表單
   - 提交和執行技能
   - 展示執行結果

6. ✅ **支持技能生命週期管理和依賴解析**
   - 驗證技能配置
   - 檢查依賴可用性
   - 資源初始化和清理
   - 錯誤處理和日誌記錄

---

## 2. 架構設計

### 2.1 系統架構圖

```
┌─────────────────────────────────────────────────┐
│            Web 前端 (JavaScript + HTML + CSS)     │
│  ├─ 技能列表展示                                  │
│  ├─ 動態表單生成                                  │
│  └─ 執行結果展示                                  │
└────────────┬────────────────────────────────────┘
             │ REST API / WebSocket
             ▼
┌─────────────────────────────────────────────────┐
│         FastAPI 後端 (Python)                     │
│  ├─ /api/skills          (GET)   列表技能        │
│  ├─ /api/skills/{id}     (GET)   獲取詳情        │
│  └─ /api/skills/{id}/execute (POST) 執行技能    │
└────────────┬────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────┐
│         Agent 協調層                              │
│  ├─ SkillRegistry   (技能註冊表)                 │
│  ├─ Agent           (協調器)                     │
│  └─ Executor        (執行引擎)                   │
└────────────┬────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────┐
│         技能層 (Python 腳本/包)                   │
│  ├─ calculator_skill.py                         │
│  ├─ text_processor_skill.py                     │
│  ├─ data_analyzer_skill.py                      │
│  └─ ...其他技能                                  │
└─────────────────────────────────────────────────┘
```

### 2.2 技能加載流程（漸進式揭露）

```
** 初始化階段（應用啟動時）**
1. 讀取 .env，獲取技能包資料夾路徑
   ↓
2. Agent 自動加載所有技能包的 metadata
   ├─ skill_id, name, description
   ├─ 子技能列表（id, name, description）
   └─ 緩存到內存

↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓

** 前端展示階段 **
3. 前端調用 API: GET /api/skills
   ↓
4. 後端返回技能列表（基本信息 + 子技能列表）
   ↓
5. 前端展示技能列表，用戶可展開查看子技能

↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓

** 用戶選擇子技能 **
6. 用戶選擇某個子技能，前端調用 API: GET /api/skills/{skill_id}/details
   ↓
7. **如果首次加載該技能**：
   ├─ Agent 從磁碟加載該技能的 SKILL.md（指令部分）
   ├─ 解析 input_schema / output_schema
   ├─ 緩存到內存
   └─ 返回完整的技能詳情
   ↓
   **如果已緩存**：
   └─ 直接返回快取中的詳情
   ↓
8. 前端根據 schema 動態生成表單

↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓

** 執行階段 **
9. 用戶提交表單
   ↓
10. 前端調用 API: POST /api/skills/{skill_id}/{sub_skill_id}/execute
   ↓
11. 後端驗證輸入 (Pydantic schema)
   ↓
12. Agent 查詢 SkillRegistry，獲取技能配置
   ↓
13. Executor 啟動子進程執行 Python 腳本
    ├─ 傳入 JSON 格式的輸入參數
    ├─ 監控執行（超時、錯誤）
    └─ 捕獲 JSON 格式的輸出
    ↓
14. Agent 收集執行結果
    ↓
15. 後端返回結果 (JSON)
    ↓
16. 前端展示結果
```

---

## 3. 核心模塊設計

### 3.1 後端文件結構

```
backend/
├── app/
│   ├── core/
│   │   ├── __init__.py
│   │   ├── skill_interface.py      # 技能規範和抽象基類
│   │   ├── skill_registry.py       # 技能註冊表（支持分層加載）
│   │   ├── agent.py                # Agent 協調器
│   │   ├── executor.py             # 執行引擎
│   │   └── cache_manager.py        # 內存快取管理
│   ├── api/
│   │   ├── __init__.py
│   │   └── endpoints.py            # FastAPI 路由
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py              # Pydantic 模型
│   └── main.py                     # FastAPI 應用入口
├── skills/
│   ├── text_processor/
│   │   ├── metadata.json           # 技能基本信息
│   │   ├── SKILL.md                # 指令部分（漸進式加載）
│   │   ├── lowercase_skill.py      # 子技能實現
│   │   ├── uppercase_skill.py      # 子技能實現
│   │   ├── reverse_skill.py        # 子技能實現
│   │   └── requirements.txt        # 依賴
│   ├── calculator/
│   │   ├── metadata.json
│   │   ├── SKILL.md
│   │   ├── add_skill.py
│   │   ├── subtract_skill.py
│   │   └── requirements.txt
│   └── data_analyzer/
│       ├── metadata.json
│       ├── SKILL.md
│       ├── script.py
│       └── requirements.txt
├── tests/
│   ├── __init__.py
│   ├── test_registry.py
│   ├── test_agent.py
│   ├── test_executor.py
│   ├── test_cache_manager.py
│   └── test_api.py
├── requirements.txt                # Python 依賴
├── .env                            # 環境配置（本地開發）
├── run.py                          # 啟動腳本
└── README.md
```

### 3.2 前端文件結構

```
frontend/
├── index.html                      # 主入口 HTML
├── css/
│   └── style.css                   # 樣式
├── js/
│   ├── app.js                      # 主應用邏輯
│   ├── api-client.js               # API 調用封裝
│   └── ui-renderer.js              # UI 動態生成
└── assets/
    └── (圖片、圖標等)
```

---

## 4. 核心組件詳細設計

### 4.1 技能規範 (`skill_interface.py`)

**技能結構**：
```
技能包（Skill）
├─ metadata.json        # 技能基本信息（自動加載）
├─ SKILL.md            # 指令集部分（按需加載）
└─ 子技能實現文件
   ├─ lowercase_skill.py
   ├─ uppercase_skill.py
   └─ reverse_skill.py
```

**技能描述文件格式** (`metadata.json`)：
```json
{
  "skill_id": "text_processor",
  "name": "文本處理技能",
  "description": "提供多種文本轉換功能",
  "version": "1.0.0",
  "dependencies": {
    "python": ">=3.8"
  },
  "sub_skills": [
    {
      "id": "lowercase",
      "name": "轉小寫",
      "description": "將文本轉換為小寫",
      "script_path": "lowercase_skill.py"
    },
    {
      "id": "uppercase",
      "name": "轉大寫",
      "description": "將文本轉換為大寫",
      "script_path": "uppercase_skill.py"
    },
    {
      "id": "reverse",
      "name": "反轉文本",
      "description": "反轉文本內容",
      "script_path": "reverse_skill.py"
    }
  ]
}
```

**指令部分** (`SKILL.md`)：
```markdown
# 文本處理技能指令

## 子技能詳細信息

### 1. 轉小寫
- **輸入**：
  - text (string): 要轉換的文本
- **輸出**：
  - result (string): 轉換結果
- **依賴**：無
- **超時**：5秒
- **示例**：
  ```
  輸入: "HELLO WORLD"
  輸出: "hello world"
  ```

### 2. 轉大寫
- **輸入**：
  - text (string): 要轉換的文本
- **輸出**：
  - result (string): 轉換結果
- **示例**：
  ```
  輸入: "hello world"
  輸出: "HELLO WORLD"
  ```

### 3. 反轉文本
- **輸入**：
  - text (string): 要反轉的文本
- **輸出**：
  - result (string): 反轉結果
- **示例**：
  ```
  輸入: "hello"
  輸出: "olleh"
  ```
```

**Pydantic 模型** (`schemas.py`)：

```python
# 基本技能信息（第一階段加載）
class SubSkillInfo(BaseModel):
    id: str
    name: str
    description: str
    script_path: str

class SkillMetadata(BaseModel):
    skill_id: str
    name: str
    description: str
    version: str
    dependencies: Dict[str, str]
    sub_skills: List[SubSkillInfo]

# 詳細技能信息（第二階段加載）
class SubSkillDetails(BaseModel):
    id: str
    name: str
    description: str
    input_schema: Dict  # JSON Schema
    output_schema: Dict  # JSON Schema
    dependencies: List[str]
    timeout: int
    examples: List[Dict]

class SkillDetails(BaseModel):
    skill_id: str
    name: str
    description: str
    sub_skills: List[SubSkillDetails]
    skill_md: str  # SKILL.md 的內容

# 執行結果
class SkillExecutionResult(BaseModel):
    skill_id: str
    sub_skill_id: str
    status: str  # "success", "failed", "timeout"
    data: Optional[Dict]
    error: Optional[str]
    error_stack: Optional[str]
    execution_time: float
    timestamp: str
```

### 4.2 SkillRegistry (`skill_registry.py`)

**核心方法**：
- `__init__(skills_dir: str)` - 初始化，掃描技能目錄
- `load_skills()` - **第一階段**：從目錄加載所有技能的 metadata（輕量級）
- `get_skill_metadata(skill_id: str) -> SkillMetadata` - 獲取技能基本信息（來自快取）
- `get_skill_details(skill_id: str) -> SkillDetails` - **第二階段**：加載技能的詳細信息（包括 SKILL.md）
- `get_sub_skill(skill_id: str, sub_skill_id: str) -> SubSkillDetails` - 獲取子技能詳細信息
- `list_skills() -> List[SkillMetadata]` - 列表所有技能（第一階段數據）
- `validate_dependencies(skill_id: str, sub_skill_id: str) -> bool` - 驗證依賴可用性
- `resolve_dependencies(skill_id: str, sub_skill_id: str) -> Dict` - 解析依賴

**加載策略**：

| 階段 | 操作 | 內容 | 時機 |
|------|------|------|------|
| **第一階段** | `load_skills()` | metadata.json | 應用啟動時 |
| **第二階段** | `get_skill_details()` | SKILL.md + 詳細 schema | 用戶首次選擇技能時 |
| **快取** | 內存快取 | 已加載的 metadata 和 details | 後續請求直接返回 |

**特點**：
- 延遲加載（Lazy Loading）：只在需要時加載完整信息
- 內存快取：避免重複磁碟讀取
- 分層結構：支持技能 + 子技能

### 4.3 CacheManager (`cache_manager.py`)

**核心方法**：
- `cache_metadata(skill_id: str, metadata: SkillMetadata)` - 快取技能基本信息
- `get_cached_metadata(skill_id: str) -> Optional[SkillMetadata]` - 獲取快取的基本信息
- `cache_details(skill_id: str, details: SkillDetails)` - 快取詳細信息
- `get_cached_details(skill_id: str) -> Optional[SkillDetails]` - 獲取快取的詳細信息
- `clear_cache(skill_id: str = None)` - 清空快取
- `get_cache_stats()` - 獲取快取統計信息

**特點**：
- 內存快取（無文件持久化）
- 支持按技能清空快取
- 可擴展為分布式快取（Redis）

### 4.4 Executor (`executor.py`)

**核心方法**：
- `execute(script_path: str, sub_skill_id: str, input_data: dict, timeout: int = 30) -> dict` - 執行腳本
  - 通過 `subprocess.Popen()` 啟動子進程
  - 傳遞 JSON 格式的輸入
  - 捕獲 JSON 格式的輸出
  - 超時控制
  - 錯誤捕獲

**特點**：
- 環境隔離
- 超時管理
- 錯誤堆棧捕獲
- 進程終止機制

### 4.5 Agent (`agent.py`)

**核心方法**：
- `__init__(skills_dir: str)` - 初始化 Agent、SkillRegistry 和 CacheManager
- `list_skills() -> List[SkillMetadata]` - 列表所有技能（第一階段，快速返回）
- `get_skill_details(skill_id: str) -> SkillDetails` - 獲取技能詳細信息（第二階段，按需加載）
- `execute_sub_skill(skill_id: str, sub_skill_id: str, input_data: dict) -> SkillExecutionResult` - 執行子技能
- `execute_skill_chain(skill_id: List[str], sub_skill_ids: List[str]) -> List[SkillExecutionResult]` - 串聯執行

**特點**：
- 協調技能執行
- 支持分階段加載
- 快取管理
- 生命週期管理
- 錯誤處理
- 日誌記錄

### 4.6 FastAPI 路由 (`endpoints.py`)

**端點設計**：

| 方法 | 路由 | 功能 | 返回 |
|------|------|------|------|
| GET | `/api/skills` | **第一階段**：列表所有技能（基本信息） | `List[SkillMetadata]` |
| GET | `/api/skills/{skill_id}` | **第二階段**：獲取技能詳情（包括 SKILL.md） | `SkillDetails` |
| GET | `/api/skills/{skill_id}/{sub_skill_id}` | 獲取子技能詳細信息 | `SubSkillDetails` |
| POST | `/api/skills/{skill_id}/{sub_skill_id}/execute` | 執行子技能 | `SkillExecutionResult` |
| POST | `/api/skills/chain` | 串聯執行多個子技能 | `List[SkillExecutionResult]` |
| GET | `/health` | 健康檢查 | `{"status": "ok"}` |

---

## 5. API 端點示例

### 5.1 第一階段：獲取技能列表（輕量級）

**請求**：
```
GET /api/skills
```

**響應** (快速返回，基本信息)：
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "skill_id": "text_processor",
      "name": "文本處理技能",
      "description": "提供多種文本轉換功能",
      "version": "1.0.0",
      "sub_skills": [
        {
          "id": "lowercase",
          "name": "轉小寫",
          "description": "將文本轉換為小寫"
        },
        {
          "id": "uppercase",
          "name": "轉大寫",
          "description": "將文本轉換為大寫"
        },
        {
          "id": "reverse",
          "name": "反轉文本",
          "description": "反轉文本內容"
        }
      ]
    }
  ]
}
```

### 5.2 第二階段：獲取技能詳細信息（包括指令）

**請求**：
```
GET /api/skills/text_processor
```

**響應** (包括 SKILL.md 內容和詳細 schema)：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "skill_id": "text_processor",
    "name": "文本處理技能",
    "description": "提供多種文本轉換功能",
    "skill_md": "# 文本處理技能指令\n\n## 子技能詳細信息\n\n### 1. 轉小寫\n- **輸入**：...",
    "sub_skills": [
      {
        "id": "lowercase",
        "name": "轉小寫",
        "description": "將文本轉換為小寫",
        "input_schema": {
          "type": "object",
          "properties": {
            "text": {
              "type": "string",
              "description": "要轉換的文本"
            }
          },
          "required": ["text"]
        },
        "output_schema": {
          "type": "object",
          "properties": {
            "result": {
              "type": "string",
              "description": "轉換結果"
            }
          }
        },
        "timeout": 5,
        "examples": [
          {
            "input": {"text": "HELLO WORLD"},
            "output": {"result": "hello world"}
          }
        ]
      }
    ]
  }
}
```

### 5.3 執行子技能

**請求**：
```
POST /api/skills/text_processor/lowercase/execute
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
    "skill_id": "text_processor",
    "sub_skill_id": "lowercase",
    "status": "success",
    "data": {
      "result": "hello world"
    },
    "error": null,
    "error_stack": null,
    "execution_time": 0.123,
    "timestamp": "2026-05-26T10:30:00Z"
  }
}
```

---

## 6. 環境配置 (`.env`)

```bash
# 技能包資料夾路徑
SKILLS_DIR=./skills

# 應用配置
APP_PORT=8000
APP_HOST=0.0.0.0
DEBUG=False

# 技能執行配置
DEFAULT_SKILL_TIMEOUT=30
MAX_CONCURRENT_SKILLS=10

# 快取配置
ENABLE_CACHE=True
CACHE_TTL=3600  # 秒
```

---

## 7. 前端交互流程

### 7.1 頁面加載時

```javascript
// 1. 獲取技能列表（第一階段）
async function loadSkills() {
  const response = await fetch('/api/skills');
  const data = await response.json();
  
  // 2. 渲染技能列表（基本信息）
  renderSkillList(data.data);
}

// 3. 用戶展開某個技能
async function expandSkill(skillId) {
  // 獲取技能詳細信息（第二階段）
  const response = await fetch(`/api/skills/${skillId}`);
  const details = await response.json();
  
  // 4. 展示 SKILL.md 和子技能
  renderSkillDetails(details.data);
}

// 5. 用戶選擇子技能
async function selectSubSkill(skillId, subSkillId) {
  // 獲取子技能的表單 schema
  const details = await fetch(
    `/api/skills/${skillId}`
  ).then(r => r.json());
  
  const subSkill = details.data.sub_skills.find(
    s => s.id === subSkillId
  );
  
  // 6. 根據 schema 動態生成表單
  renderForm(subSkill.input_schema);
}

// 7. 用戶提交表單
async function executeSubSkill(skillId, subSkillId, formData) {
  const response = await fetch(
    `/api/skills/${skillId}/${subSkillId}/execute`,
    {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(formData)
    }
  );
  
  const result = await response.json();
  
  // 8. 展示執行結果
  renderResult(result.data);
}
```

---

## 5. 數據模型

### 5.1 SkillExecutionResult

```python
{
  "skill_id": "calculator",
  "status": "success" | "failed" | "timeout",
  "data": {...},  # 技能輸出
  "error": str | null,  # 錯誤信息
  "error_stack": str | null,  # 錯誤堆棧
  "execution_time": float,  # 執行時間（秒）
  "timestamp": str  # ISO 8601 格式
}
```

### 5.2 API 響應格式

**成功響應**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "result": 10,
    "operation": "add"
  }
}
```

**錯誤響應**：
```json
{
  "code": 400,
  "message": "Validation error",
  "errors": [
    {
      "field": "operand1",
      "message": "value must be a number"
    }
  ]
}
```

---

## 8. 開發步驟（分階段）

### 階段 1：後端基礎架構（第一周）
- [ ] 項目初始化（虛擬環境、依賴）
- [ ] 實現 `skill_interface.py` (技能規範 - 支持分層結構)
- [ ] 實現 `cache_manager.py` (內存快取管理)
- [ ] 實現 `skill_registry.py` (技能註冊表 - 支持漸進式加載)
- [ ] 實現 `executor.py` (執行引擎)
- [ ] 實現 `agent.py` (Agent 協調器 - 支持分階段加載)
- [ ] 單元測試

### 階段 2：FastAPI 集成（第二周）
- [ ] 實現 `endpoints.py` (API 路由 - 第一、二階段端點)
- [ ] 實現 `schemas.py` (Pydantic 模型 - 分層結構)
- [ ] 集成測試
- [ ] 錯誤處理和日誌

### 階段 3：示例技能（第二周）
- [ ] 創建 `text_processor` 技能包（含 metadata.json 和 SKILL.md）
  - [ ] lowercase 子技能
  - [ ] uppercase 子技能
  - [ ] reverse 子技能
- [ ] 創建 `calculator` 技能包
  - [ ] add 子技能
  - [ ] subtract 子技能
- [ ] 創建 `data_analyzer` 技能包
- [ ] 測試和文檔

### 階段 4：前端開發（第三周）
- [ ] HTML 基本結構
- [ ] CSS 樣式
- [ ] JavaScript API 客戶端 (api-client.js)
- [ ] UI 動態生成 (ui-renderer.js)
- [ ] 技能列表展示（第一階段）
- [ ] 技能詳情展開（第二階段）
- [ ] 動態表單生成
- [ ] 表單提交和結果展示

### 階段 5：集成和優化（第四周）
- [ ] 端到端集成測試
- [ ] 前後端聯調
- [ ] 性能優化（快取、預加載）
- [ ] 文檔完善
- [ ] Docker 配置（可選）

---

## 9. 技術決策和理由

| 決策 | 選擇 | 理由 |
|------|------|------|
| 語言 | Python 而非 Node.js | 直接運行 Python 技能，避免語言邊界開銷 |
| 框架 | FastAPI 而非 Flask | 異步支持、自動 API 文檔、高性能 |
| 技能執行 | subprocess 隔離 | 每個技能獨立進程，避免環境污染 |
| 技能結構 | 分層結構（技能 + 子技能） | 支持複雜的技能組合，提升代碼複用性 |
| 加載策略 | 漸進式揭露 | 先加載 metadata（快速），後加載詳情（按需），提升用戶體驗 |
| 快取策略 | 內存快取 | 避免重複磁碟讀取，提升性能；可擴展為 Redis |
| 前端 | 原生 JS 而非框架 | 簡單項目，快速開發，易於理解 |
| 配置 | JSON 描述文件 | 易於解析、可編輯、無代碼入侵 |

---

## 10. 質量保證

### 8.1 測試策略

- **單元測試**：每個模塊獨立測試
- **集成測試**：模塊間協作測試
- **API 測試**：端點功能測試
- **端到端測試**：完整流程測試

### 8.2 代碼標準

- Python: PEP 8
- 代碼註釋和文檔字符串
- 類型提示（Type Hints）
- 錯誤日誌記錄

### 8.3 性能要求

- API 響應時間 < 100ms（不含技能執行）
- 技能執行超時設置：30 秒（可配置）
- 並發支持：10+ 同時執行

---

## 11. 部署和運行

### 11.1 開發環境

```bash
# 後端
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 配置 .env
SKILLS_DIR=./skills

# 啟動後端
python run.py

# 訪問：http://localhost:8000
```

### 11.2 API 文檔

- Swagger UI：`http://localhost:8000/docs`
- ReDoc：`http://localhost:8000/redoc`

### 11.3 Docker（可選）

```bash
docker-compose up
```

---

## 12. 風險評估和緩解

| 風險 | 可能性 | 影響 | 緩解措施 |
|------|--------|------|--------|
| Python 版本不兼容 | 中 | 中 | 指定 Python 版本 3.8+，使用虛擬環境 |
| 技能依賴衝突 | 中 | 高 | 每個技能隔離執行，獨立虛擬環境 |
| 長時間運行任務 | 中 | 中 | 實現超時機制，非同步後台任務 |
| 前端 JavaScript 兼容性 | 低 | 中 | 測試主流瀏覽器，避免新特性 |

---

## 13. 預期成果

### 13.1 完成後的系統特點

✅ **模塊化**：Agent、Skill、Executor、CacheManager 完全解耦  
✅ **分層結構**：技能包 + 子技能，支持複雜的技能組合  
✅ **漸進式加載**：metadata 快速加載，詳情按需加載，提升用戶體驗  
✅ **智能快取**：內存快取避免重複加載，可擴展為分布式快取  
✅ **可擴展**：輕鬆添加新技能無需修改框架代碼  
✅ **易於維護**：清晰的代碼結構和完善的文檔  
✅ **高效執行**：技能隔離執行，支持並發  
✅ **用戶友好**：Web UI 直觀易用  

### 13.2 交付物

- 完整的後端代碼（包含 CacheManager）
- 完整的前端代碼
- 三個示例技能包（text_processor、calculator、data_analyzer）
- 單元測試和集成測試
- API 文檔（Swagger）
- 項目文檔和使用指南
- Docker 配置文件

---

## 14. 後續優化方向

1. **實時進度反饋**：使用 WebSocket 或 Server-Sent Events
2. **技能市場**：支持上傳和共享技能
3. **權限管理**：技能執行的訪問控制
4. **性能監控**：技能執行統計和分析
5. **版本控制**：技能版本管理和回滾
6. **容器化**：每個技能獨立 Docker 容器運行
7. **分布式快取**：使用 Redis 進行跨進程快取
8. **動態依賴管理**：自動識別和安裝技能依賴

---

**文檔版本**：2.0（已支持漸進式揭露）  
**最後更新**：2026 年 5 月 26 日  
**狀態**：等待確認
