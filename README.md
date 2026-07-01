# resume-cli

## 项目简介

`resume-cli` 是一个面向招聘场景的 AI 命令行工具。它可以读取本地 PDF 简历，提取简历文本，调用大模型生成结构化候选人信息，并根据岗位 JD 输出匹配评分。

项目目标不是实现完整招聘系统，而是交付一个小而完整的 AI CLI Demo，重点展示 PDF 文件处理、命令行设计、AI JSON 输出约束、字段校验、错误处理和 mock 演示能力。

## 技术选型

- Python 3.9+
- Typer：构建命令行交互
- pypdf：提取 PDF 文本
- Anthropic SDK：调用 Anthropic-compatible API
- Pydantic：定义和校验 AI 返回结构
- python-dotenv：读取 `.env` 配置
- pytest：自动化测试

## 已实现功能

- `parse`：读取 PDF 简历并输出文本。
- `extract`：调用 AI 提取结构化候选人信息。
- `score`：调用 AI 根据 JD 生成匹配评分。
- `--mock`：无 API Key 或无网络时演示完整流程。
- `--output`：保存 JSON 输出到文件。
- `--verbose`：输出进度和 token usage。
- AI 返回内容支持 JSON 提取、常见包装修复、schema 校验和有限重试。
- `overall_score` 由程序按 `45% / 40% / 15%` 权重计算。

## 环境变量配置方式

真实 AI 调用使用 Anthropic-compatible API。复制配置模板：

```bash
cp .env.example .env
```

Windows PowerShell：

```powershell
Copy-Item .\.env.example .\.env
```

编辑 `.env`：

```env
ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic
ANTHROPIC_AUTH_TOKEN=your_token_here
ANTHROPIC_MODEL=deepseek-v4-pro[1m]
```

关键字段：

- `ANTHROPIC_BASE_URL`：模型服务地址。
- `ANTHROPIC_AUTH_TOKEN`：真实 AI 模式必填。
- `ANTHROPIC_MODEL`：`extract` 和 `score` 使用的模型。

没有 API Key 时可以使用 `--mock` 演示，不需要配置 `.env`。

## 安装方式

在项目根目录执行：

```bash
python -m pip install -e .[dev]
```

检查安装结果：

```bash
resume-cli --help
```

运行测试：

```bash
python -m pytest
```

## CLI 命令说明

### parse

读取 PDF 简历并输出纯文本：

```bash
resume-cli parse ./examples/resume.pdf
```

### extract

提取结构化候选人信息：

```bash
resume-cli extract ./examples/resume.pdf --mock
```

真实 AI 模式：

```bash
resume-cli extract ./examples/resume.pdf
```

保存结果：

```bash
resume-cli extract ./examples/resume.pdf --mock --output result.json
```

显示进度和 token usage：

```bash
resume-cli extract ./examples/resume.pdf --mock --verbose
```

### score

根据简历和 JD 输出匹配评分：

```bash
resume-cli score ./examples/resume.pdf --jd ./examples/jd-fullstack.txt --mock
```

真实 AI 模式：

```bash
resume-cli score ./examples/resume.pdf --jd ./examples/jd-fullstack.txt --verbose
```

## 示例输入和输出

项目内置了两个演示文件：

- `examples/resume.pdf`：示例简历 PDF。
- `examples/jd-fullstack.txt`：全栈工程师 JD。

### extract 输出示例

```bash
resume-cli extract ./examples/resume.pdf --mock
```

```json
{
  "name": "Alex Chen",
  "phone": "138-0000-0000",
  "email": "alex.chen@example.com",
  "city": "Beijing",
  "education": [
    {
      "school": "Tsinghua University",
      "major": "Computer Science Bachelor",
      "degree": "Bachelor",
      "graduation_time": "2020.06"
    }
  ],
  "skills": [
    "Python",
    "Go",
    "TypeScript",
    "React",
    "Vue",
    "FastAPI",
    "MySQL",
    "Redis",
    "Docker",
    "Kubernetes",
    "Linux",
    "Git",
    "LLM",
    "RAG",
    "Agent"
  ]
}
```

### score 输出示例

```bash
resume-cli score ./examples/resume.pdf --jd ./examples/jd-fullstack.txt --mock
```

```json
{
  "overall_score": 84,
  "skill_score": 91,
  "experience_score": 75,
  "education_score": 90,
  "comment": "Mock 评分：候选人与 JD 匹配的技能包括 Agent, Docker, Git, Go, Kubernetes, Linux, Python, React, Vue。该结果基于简单关键词和经历线索生成，仅用于无 API Key 时演示。",
  "interview_questions": [
    "请介绍一个你主导过的全栈项目，包括前端、后端和部署环节。",
    "请说明你在项目中如何定位和解决一个复杂工程问题。",
    "你是否独立完成过 Docker 或 Kubernetes 部署？请说明具体过程。",
    "你是否有调用大模型 API 或构建 Agent 工作流的实际经验？"
  ]
}
```

`score` 的三个子分由 AI 或 mock 逻辑生成，最终综合分由程序计算：

```text
overall_score = skill_score * 45% + experience_score * 40% + education_score * 15%
```

## 项目结构

```text
resume_cli/
  cli.py          # CLI 命令入口
  config.py       # .env 配置读取
  pdf.py          # PDF 文本提取
  jd.py           # JD 文件读取
  ai.py           # 大模型调用、JSON 校验和重试
  models.py       # Pydantic 数据模型
  json_utils.py   # JSON 提取与常见格式修复
  mock.py         # mock 演示逻辑
tests/            # 自动化测试
examples/         # 示例 PDF 和 JD
```

## 已知问题或未完成内容

- 不支持 OCR。扫描版或图片 PDF 会提示 `No text found in PDF. It may be a scanned PDF without OCR text.`
- 不支持批量处理简历。
- 不提供 Web 页面或数据库存储。
- 不实现用户登录、权限系统或复杂招聘流程。
- mock 模式只用于演示，基于简单规则和关键词，不代表真实招聘判断。
- 真实 AI 调用依赖模型服务、网络和 `ANTHROPIC_AUTH_TOKEN`。
