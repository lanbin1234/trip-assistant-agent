# Trip Assistant

Trip Assistant 是一个面向真实出行场景的多智能体旅游规划应用。

项目的目标不是生成“看起来像攻略”的文字，而是在用户提供出发地、目的地、日期、预算和偏好后，调用真实工具获取交通、天气、景点、酒店与美食信息，再整合生成一份可直接参考的短途旅游计划。当前版本主要面向 **1 到 3 天的短时旅行规划**。

## 项目特性

- 基于多智能体协作完成旅行规划
- 使用真实工具结果，不使用伪造兜底数据
- 输出交通建议、天气摘要、景点推荐、酒店候选、美食建议与每日行程
- 支持前端页面展示与 PDF 导出

项目遵循一条核心原则：

> 优先返回真实结果；如果工具没有查到数据，就明确告诉用户“未查到”，而不是编造内容。

## 多智能体协作方式

后端围绕多个职责单一的 Agent 组织：

- `transport_agent`
  - 负责调用交通相关工具
  - 优先查询直达高铁或动车，没有合适直达时再考虑中转

- `weather_agent`
  - 负责查询目的地旅行日期附近的天气信息

- `poi_agent`
  - 负责查询目的地景点与游览地点

- `hotel_agent`
  - 负责查询酒店候选结果

- `food_agent`
  - 负责通过 `TavilySearch` 搜索当地代表性菜名和美食

- `planner_agent`
  - 不直接查外部工具
  - 负责整合上游 Agent 的真实结果，生成最终结构化旅游计划

整体流程如下：

```text
用户输入
  -> transport_agent
  -> weather_agent
  -> poi_agent
  -> hotel_agent
  -> food_agent
  -> planner_agent
  -> 前端展示 / PDF 导出
```

为了保证稳定性，当前版本中的工具型 Agent 主要按顺序执行，而不是大规模并发调用。因此生成速度会偏慢，但能减少远程 MCP 会话并发导致的失败率。

## 技术栈

### 后端

- FastAPI
- SQLAlchemy
- SQLite
- Redis
- LangChain
- LangChain `create_agent`
- LangChain MCP Adapters
- Tavily Search
- Pillow

### 前端

- Vue 3
- TypeScript
- Vite
- Ant Design Vue
- Axios
- Vue Router
- jsPDF

## 目录结构

```text
TripAssistent/
|-- backend/
|   |-- app/
|   |   |-- agents/
|   |   |-- api/v1/
|   |   |-- core/
|   |   |-- mcp/
|   |   |-- models/
|   |   |-- prompts/
|   |   |-- services/
|   |   `-- storage/
|   |-- data/
|   `-- requirements.txt
|-- frontend/
|   |-- public/
|   |-- src/
|   `-- package.json
|-- utils/
|-- .env.example
`-- README.md
```

## 运行环境

- Python 3.11 或 3.12
- Node.js 18+
- Redis

SQLite 不需要单独启动，后端会自动创建本地数据库文件。

## 安装依赖

### 1. 安装后端依赖

```bash
pip install -r backend/requirements.txt
```

### 2. 安装前端依赖

```bash
cd frontend
npm install
cd ..
```

## 环境变量配置

先复制示例文件：

```bash
copy .env.example .env
```

示例内容如下：

```env
OPENAI_API_KEY=
OPENAI_BASE_URL=
AGENT_MODEL=gpt-4.1-mini
TAVILY_API_KEY=

MY12306_MCP_URL=
AMAP_MCP_URL=
HOTEL_MCP_URL=

REDIS_URL=redis://127.0.0.1:6379/0
SQLITE_URL=sqlite+aiosqlite:///./backend/data/trip_assistant.db
```

字段说明：

- `OPENAI_API_KEY`
  - 后端 Agent 使用的大模型 API Key

- `OPENAI_BASE_URL`
  - 可选的 OpenAI 兼容接口地址

- `AGENT_MODEL`
  - Agent 使用的模型名称

- `TAVILY_API_KEY`
  - 美食搜索 Agent 所需的 Tavily Key

- `MY12306_MCP_URL`
  - 12306 相关 MCP 的 SSE 地址

- `AMAP_MCP_URL`
  - 高德地图相关 MCP 的 SSE 地址

- `HOTEL_MCP_URL`
  - 酒店相关 MCP 的 SSE 地址

- `REDIS_URL`
  - Redis 连接地址

- `SQLITE_URL`
  - SQLite 连接地址

## MCP 配置说明

项目中的 MCP 地址不直接写死在仓库里，而是通过环境变量注入。

相关文件：

- `backend/app/mcp/config.py`
- `backend/app/mcp/config.example.py`

你只需要在 `.env` 中填入自己的 MCP 地址，例如：

```env
MY12306_MCP_URL=your_12306_sse_url
AMAP_MCP_URL=your_amap_sse_url
HOTEL_MCP_URL=your_hotel_sse_url
```

## 启动方式

### 1. 启动 Redis

```bash
redis-server
```

### 2. 启动后端

在项目根目录执行：

```bash
uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```

健康检查地址：

```text
http://127.0.0.1:8000/api/v1/health
```

### 3. 启动前端

```bash
cd frontend
npm run dev -- --host 127.0.0.1 --port 4173
```

访问地址：

```text
http://127.0.0.1:4173
```

## 核心接口

- `GET /api/v1/health`
  - 后端健康检查

- `POST /api/v1/trips/plan`
  - 生成旅游计划的主接口

## 当前范围与限制

- 当前重点是 1 到 3 天的短时旅游规划
- 由于依赖多个外部工具，整条生成链可能较慢
- MCP 服务可用性会直接影响结果完整度
- 美食模块的结果质量依赖 Tavily 搜索结果
- 仓库不会内置生产可用的 MCP 地址，需要自行配置

## 推荐启动顺序

1. 启动 Redis
2. 启动后端
3. 访问 `http://127.0.0.1:8000/api/v1/health` 确认服务正常
4. 启动前端
5. 打开 `http://127.0.0.1:4173`

