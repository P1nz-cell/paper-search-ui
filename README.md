# 📚 论文查询助手 (Paper Search Assistant)

基于 Dify 工作流的学术论文查询 Web UI，支持中英文关键词同时检索 **arXiv** 和 **Semantic Scholar** 数据库。

[![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

---

## ✨ 功能特性

- 🔍 **中英论文并行检索** — 输入一个关键词，同时查询 arXiv（英文预印本）和 Semantic Scholar（中英文学术论文）
- 🤖 **AI 驱动翻译** — LLM 自动将中文关键词翻译为英文，优化搜索效果
- 📊 **智能去重排序** — 按标题自动去重，按年份倒序排列结果
- 🎨 **现代 Web UI** — 响应式设计，支持桌面和移动端，Markdown 渲染展示
- 🔒 **安全架构** — API Key 存储在服务端，通过代理转发请求，避免前端暴露

### UI 预览

| 搜索界面 | 结果展示 |
|:---:|:---:|
| 简洁搜索框 + 快捷标签 | Markdown 渲染论文列表 |

---

## 🚀 快速开始

### 前提条件

- **Python 3.7+** （首选）或 **Node.js 20+**
- 已部署并发布的 **Dify 工作流**（参见 [Dify 工作流配置指南](../论文查询工作流-Dify配置指南.md)）
- Dify 应用的 **API Key**

### 1. 克隆项目

```bash
git clone https://github.com/YOUR_USERNAME/paper-search-ui.git
cd paper-search-ui
```

### 2. 配置 API Key

**方式一：环境变量（推荐）**

```bash
# Linux / macOS
export DIFY_API_KEY="app-xxxxxxxxxxxxxxxx"
export DIFY_BASE_URL="https://cloud.dify.ai"

# Windows PowerShell
$env:DIFY_API_KEY="app-xxxxxxxxxxxxxxxx"
$env:DIFY_BASE_URL="https://cloud.dify.ai"
```

**方式二：直接修改 `server.py`**

编辑 `server.py`，修改第 23-24 行：

```python
DIFY_API_KEY = os.environ.get('DIFY_API_KEY', 'app-你的API密钥')
DIFY_BASE_URL = os.environ.get('DIFY_BASE_URL', 'https://cloud.dify.ai')
```

> ⚠️ **请勿将包含真实 API Key 的代码提交到 GitHub！**

### 3. 启动服务

**使用 Python（推荐）：**

```bash
python server.py
```

**使用 Node.js（备选）：**

```bash
npm install
node server.js
```

### 4. 打开浏览器

访问 **http://localhost:3456**，输入关键词即可搜索论文。

---

## 📁 项目结构

```
paper-search-ui/
├── index.html          # 前端页面（搜索界面 + Markdown 结果渲染）
├── server.py           # Python 后端代理（推荐）— 跨域代理 + API Key 保护
├── server.js           # Node.js 后端代理（备选）
├── package.json        # Node.js 依赖配置
├── .gitignore          # Git 忽略规则
└── README.md           # 本文件
```

---

## 🏗️ 架构设计

```
┌─────────────────┐     POST /api/proxy      ┌──────────────────┐     POST /v1/workflows/run     ┌─────────────────┐
│   浏览器 (UI)    │ ──────────────────────► │  后端代理 (Python) │ ──────────────────────────► │   Dify 平台      │
│                 │                          │                  │                             │                 │
│  index.html     │ ◄────────────────────── │  server.py       │ ◄────────────────────────── │  工作流执行      │
│  JavaScript     │     JSON 响应            │  Port: 3456      │    { outputs: { ... } }      │  论文检索 + LLM  │
└─────────────────┘                          └──────────────────┘                             └─────────────────┘
```

### 为什么需要后端代理？

| 问题 | 解决方案 |
|------|----------|
| **跨域 (CORS)** | 浏览器直接请求 Dify API 会被阻止 → 服务端代理中转 |
| **API Key 泄露** | 前端代码公开可见 → Key 存于环境变量，仅服务端持有 |
| **超时控制** | 学术搜索耗时较长 → 代理层统一设置 120s 超时 |

---

## 🔧 Dify 工作流说明

配套的 Dify 工作流流程：

```
用户输入关键词
    │
    ▼
LLM 节点 (deepseek) → 翻译中文关键词、判断学科分类
    │
    ▼
代码执行 → 构建 arXiv + Semantic Scholar 搜索 URL
    │
    ▼
迭代节点 (并行) → 同时调用 arXiv API 和 Semantic Scholar API
    │
    ▼
代码执行 → 合并结果、标题去重、按年份排序
    │
    ▼
LLM 节点 → 格式化输出 Markdown 论文列表
    │
    ▼
输出 → 返回结果给 UI
```

详细配置步骤见：[论文查询工作流 Dify 配置指南](../论文查询工作流-Dify配置指南.md)

---

## 🎨 UI 特性

| 特性 | 说明 |
|------|------|
| 🔍 搜索输入框 | 支持 Enter 回车搜索，输入校验 |
| 🏷️ 快捷标签 | 一键填入常见研究关键词 |
| ⏳ 加载动画 | 搜索过程显示三点跳动等待动画 |
| 📝 Markdown 渲染 | 将 LLM 返回的 Markdown 格式渲染为 HTML |
| ⚠️ 错误处理 | 网络异常、API 错误等友好用户提示 |
| 📱 响应式设计 | 适配手机、平板和桌面端 |
| 🎨 现代风格 | 圆角卡片、柔和阴影、过渡动画 |

---

## 🐛 常见问题

<details>
<summary><b>Q: 搜索报错 "请求失败"</b></summary>

1. 确认 `server.py` 或 `server.js` 已启动
2. 确认 `DIFY_API_KEY` 环境变量已正确设置
3. 确认 Dify 工作流已点击「发布」
4. 运行健康检查：`curl http://localhost:3456/api/health`
</details>

<details>
<summary><b>Q: Dify 返回 401 Unauthorized</b></summary>

API Key 无效或已过期，请在 Dify 后台「API 访问」页面重新生成，并更新环境变量。
</details>

<details>
<summary><b>Q: Dify 返回 400 Bad Request</b></summary>

检查工作流「开始」节点的输入变量名是否为 `keyword`。如果不一致，请修改 `index.html` 中 `inputs: { keyword: ... }` 里的字段名。
</details>

<details>
<summary><b>Q: 端口 3456 被占用</b></summary>

设置环境变量 `PORT=8080`（或其他端口），然后重新启动服务：

```bash
# Linux / macOS
PORT=8080 python server.py

# Windows PowerShell
$env:PORT=8080; python server.py
```
</details>

<details>
<summary><b>Q: 如何自定义输出变量名？</b></summary>

如果 Dify 工作流输出变量名不是 `text`，修改 `index.html` 中第 587 行：

```javascript
const output = data.data.outputs.your_output_name || '';
```
</details>

---

## 🛠️ 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | 原生 HTML / CSS / JavaScript（无框架依赖） |
| 后端代理 | Python 3 (http.server) / Node.js (express) |
| 工作流引擎 | Dify Workflow |
| LLM | DeepSeek (deepseek-chat) |
| 数据源 | arXiv API、Semantic Scholar API |
| Markdown 解析 | 自建轻量解析器 |

---

## 📄 License

MIT License — 详见 [LICENSE](LICENSE) 文件。

---

## 🤝 致谢

- [Dify](https://dify.ai) - AI 应用开发平台
- [arXiv](https://arxiv.org) - 开放获取学术论文库
- [Semantic Scholar](https://www.semanticscholar.org) - 学术论文搜索引擎
- [DeepSeek](https://deepseek.com) - 大语言模型服务
