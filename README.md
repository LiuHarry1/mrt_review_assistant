# MRT Review Agent (Python/FastAPI)

基于通义千问（Qwen）的 MRT 手动回归测试用例审查智能体。系统提供 **传统 Checklist 审查模式** 与 **对话式 Agent 模式**，能够根据预置 Checklist 自动识别测试用例中的缺陷，并给出改进建议及对应的检查项编号。

## 功能概览

- **Checklist Review**：上传或粘贴 MRT 内容，一键调用 Qwen 对照 Checklist 输出问题清单与改进建议。
- **Agent Chatbot**：与审查 Agent 对话，补充上下文或追问细节，Agent 在掌握 MRT 与 Checklist 后自动触发审查。
- **可视化结果**：界面展示问题编号（Checklist ID）、严重程度、反馈详情，以及摘要信息。
- **可扩展 Checklist**：默认 Checklist 存储于 `app/data/checklist.json`，可自定义或替换。

## 技术栈

- 后端：FastAPI + Jinja2 模板
- 前端：原生 HTML/CSS/JavaScript
- LLM 接入：DashScope API（通义千问 Qwen 系列模型）
- HTTP 客户端：httpx

## 快速开始

1. **安装依赖**

   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows PowerShell
   pip install -r requirements.txt
   ```

2. **配置环境变量**

   ```powershell
   $Env:DASHSCOPE_API_KEY = "你的 DashScope Key"
   # 可选：自定义模型
   $Env:DASHSCOPE_MODEL = "qwen-plus"
   ```

   支持在项目根目录创建 `.env` 文件，格式如下：

   ```
   DASHSCOPE_API_KEY=sk-xxxx
   DASHSCOPE_MODEL=qwen-plus
   DASHSCOPE_API_BASE=https://dashscope.aliyuncs.com/api/v1
   ```

3. **启动服务**

   ```bash
   uvicorn app.main:app --reload
   ```

4. **访问页面**

   - `http://127.0.0.1:8000/review`：传统审查模式
   - `http://127.0.0.1:8000/chat`：对话式智能 Agent

## 项目结构

```
app/
├── main.py                  # FastAPI 应用入口
├── config.py                # 环境配置与全局常量
├── data/checklist.json      # 默认 Checklist
├── routers/
│   ├── review.py            # 表单审查路由
│   └── chat.py              # 对话机器人路由
├── services/
│   ├── llm_client.py        # DashScope API 封装
│   └── mrt_review.py        # MRT 审查核心逻辑
├── templates/               # Jinja2 页面模板
└── static/css/styles.css    # 页面样式
```

## 核心流程说明

1. **Checklist 加载**：`mrt_review.load_default_checklist` 从 JSON 读取检查项，转为结构化对象。
2. **审查 Prompt 构建**：`build_review_messages` 将 Checklist 与用户 MRT 合并为 prompt，要求 LLM 输出 JSON 结构化结果。
3. **DashScope 调用**：`DashScopeClient.generate_chat_completion` 负责调用 `/services/aigc/v1/chat/completions` 接口并处理异常。
4. **结果解析**：`parse_review_response` 尝试解析 LLM 返回的 JSON，若失败提供降级提示。
5. **UI 展示**：模板渲染包含 Checklist、审查结果、错误提示等信息。

## 自定义与扩展

- **Checklist**：直接编辑 `app/data/checklist.json` 或新增接口支持用户上传 Checklist。
- **模型参数**：通过环境变量修改 DashScope 模型、超时及 API 基址。
- **UI/布局**：在 `templates` 与 `static/css` 下定制界面。
- **对话策略**：`chat.py` 中的系统提示可进一步强化任务策略或约束输出格式。

## 注意事项

- DashScope API Key 为敏感信息，请通过环境变量或密钥管理服务注入，切勿硬编码。
- 若 Qwen 返回内容未严格遵守 JSON 结构，可在 `parse_review_response` 中增强纠错逻辑或启用函数调用能力。
- 示例项目未实现持久化会话或多 Checklist 选择，生产环境可结合数据库或缓存扩展。

## 开发脚本

常用命令：

```bash
uvicorn app.main:app --reload          # 本地开发服务
pytest                                 # 如增添测试后运行
```

欢迎根据业务需求继续扩展，例如加入用户身份管理、审查历史记录或多语言支持。





项目名称
MRT Review Agent Based on LLM
（基于大语言模型的手动回归测试用例审查智能体

项目目标

实现一个基于 **大语言模型（LLM）** 的 **MRT（Manual Regression Test）自动审查系统**。
系统可根据预定义的 **MRT审查检查清单（Checklist）**，对用户提交的测试用例进行自动化审查，并输出改进建议与对应的检查项编号。


系统功能概述

功能模块 1：MRT Review（传统审查模式）

用户通过界面上传或输入 MRT 内容，系统使用 LLM 自动执行审查。

流程说明：

1. 用户输入或上传 **MRT文本内容**。
2. 用户点击 **“Review” 按钮**。
3. 系统调用 LLM 模型，对输入的 MRT 按照预设的 **Checklist** 逐项进行审查。
4. 系统在 UI 中展示审查结果，包括：

   * 每条改进建议
   * 对应的 Checklist ID
   * 可选：审查结果摘要或评分（如后期扩展）


功能模块 2：Agent Chatbot（智能对话模式）

通过对话形式完成 MRT 审查，让用户以自然语言与审查代理互动。

流程说明：

1. 用户启动与 **MRT Review Agent** 的对话。
2. Agent 引导用户提供：

   * MRT 内容
   * （如未提供）加载或选择审查 Checklist
3. 当 Agent 同时获取到 **Checklist 与 MRT** 后，自动执行审查过程。
4. 审查完成后，Agent 以对话形式返回每条建议及对应 Checklist ID。
5. 用户可进一步提问，如：

   * “为什么这条被标记为问题？”
   * “帮我优化第 3 条建议的表达方式。”

---

## 🤖 技术架构

| 模块          | 说明                                                                   |
| ----------- | -------------------------------------------------------------------- |
| **LLM 模型**  | 使用通义千问（Qwen）模型进行自然语言理解与审查逻辑推理。                                       |
| **模型接入方式**  | 通过 DashScope API 接口调用。                                               |
| **API Key** | `DASHSCOPE_API_KEY="sk-f256c03643e9491fb1ebc278dd958c2d"`（示例值，需安全存储） |
| **输入数据**    | MRT 文本（用户输入） + Checklist（预置）                                         |
| **输出数据**    | 审查报告（建议 + Checklist 对应项）                                             |
| **UI交互**    | 支持“表单式审查模式”与“对话式智能体模式”。                                              |



## ✅ 示例交互（对话模式）

**用户**：我想让你帮我审查一个MRT。
**Agent**：好的，请提供你的MRT内容。
**用户**：（提供MRT文本）
**Agent**：我已获取到MRT。请确认是否使用默认Checklist？
**用户**：是的。
**Agent**：正在根据Checklist执行审查……
**Agent**：完成！以下是审查结果：

* [CL-02] 步骤2未包含预期结果 → 建议补充期望输出。
* [CL-05] 描述含糊 → 建议更清晰地定义输入条件。

---