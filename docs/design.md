# resume-cli 详细设计文档

## 1. 背景与目标

`resume-cli` 是一个用于招聘场景的命令行工具。它读取本地 PDF 简历，提取简历文本，调用大模型生成结构化候选人信息，并根据岗位描述 JD 给出匹配评分。

本项目的重点不是实现复杂招聘系统，而是交付一个小而完整的 AI CLI Demo，体现以下能力：

- PDF 文件处理能力
- 命令行工具设计能力
- 大模型 API 调用能力
- JSON 结构化输出约束与校验能力
- 错误处理与可演示能力
- 基础工程组织与测试能力

## 2. 需求范围

### 2.1 必须实现

工具至少支持以下命令：

```bash
resume-cli parse <pdf_path>
resume-cli extract <pdf_path>
resume-cli score <pdf_path> --jd <jd_path>
```

各命令职责如下：

- `parse`：读取 PDF 简历并输出文本内容。
- `extract`：读取 PDF 简历，调用 AI 提取结构化候选人信息。
- `score`：读取 PDF 简历和 JD 文本，调用 AI 进行匹配评分。

### 2.2 强烈建议实现

- 使用 `.env` 管理 AI 配置。
- 支持 `--mock`，无 API Key 时也能演示。
- 支持 `--output result.json` 保存结果。
- AI 返回结果必须经过 JSON 解析和 schema 校验。
- 对常见 JSON 格式问题进行本地修复。
- 对 AI 格式错误进行有限重试。
- 提供基础测试。

### 2.3 暂不实现

以下内容超出当前 Demo 范围：

- OCR 扫描版简历识别。
- Web 页面或前端系统。
- 简历批量处理。
- 数据库存储。
- 用户登录与权限系统。
- 复杂招聘流程管理。
- 代理配置处理。

如果 PDF 是扫描版图片，当前版本只提示“未提取到文本，可能需要 OCR”，不实现 OCR。

## 3. 配置设计

项目使用 `.env` 管理 AI 相关配置，不要求用户手动设置 shell 环境变量。

当前项目使用 Anthropic-compatible API 配置。建议提供 `.env.example`：

```env
ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic
ANTHROPIC_AUTH_TOKEN=
ANTHROPIC_MODEL=deepseek-v4-pro[1m]
ANTHROPIC_DEFAULT_OPUS_MODEL=deepseek-v4-pro[1m]
ANTHROPIC_DEFAULT_SONNET_MODEL=deepseek-v4-pro[1m]
ANTHROPIC_DEFAULT_HAIKU_MODEL=deepseek-v4-flash
CLAUDE_CODE_SUBAGENT_MODEL=deepseek-v4-flash
CLAUDE_CODE_EFFORT_LEVEL=max
```

字段说明：

- `ANTHROPIC_AUTH_TOKEN`：真实 AI 模式必填。
- `ANTHROPIC_BASE_URL`：Anthropic-compatible API 地址。
- `ANTHROPIC_MODEL`：默认业务模型，用于 `extract` 和 `score`。
- `ANTHROPIC_DEFAULT_OPUS_MODEL` / `ANTHROPIC_DEFAULT_SONNET_MODEL` / `ANTHROPIC_DEFAULT_HAIKU_MODEL`：兼容 Claude Code 或 Anthropic SDK 的模型别名配置。
- `CLAUDE_CODE_SUBAGENT_MODEL` / `CLAUDE_CODE_EFFORT_LEVEL`：Claude Code 相关配置，业务 CLI 可不直接依赖。

`.env` 文件应加入 `.gitignore`，避免泄露密钥。

代理配置暂不纳入代码设计。若用户运行环境需要代理，由系统环境或本地网络工具自行处理。

## 4. CLI 设计

### 4.1 parse

命令：

```bash
resume-cli parse ./resume.pdf
```

职责：

1. 校验文件路径。
2. 校验文件类型是否为 PDF。
3. 读取 PDF 文本。
4. 输出文本内容到终端。

错误处理：

- 文件不存在。
- 路径不是文件。
- 文件不是 PDF。
- PDF 无法读取。
- PDF 文本为空。

PDF 文本为空时，应提示：

```text
No text found in PDF. It may be a scanned PDF without OCR text.
```

### 4.2 extract

命令：

```bash
resume-cli extract ./resume.pdf
resume-cli extract ./resume.pdf --mock
resume-cli extract ./resume.pdf --output result.json
```

职责：

1. 复用 `parse` 的 PDF 文本提取能力。
2. 将简历文本发送给 AI。
3. 要求 AI 返回候选人结构化 JSON。
4. 校验 JSON 格式与字段结构。
5. 输出格式化 JSON。

输出结构：

```json
{
  "name": "姓名",
  "phone": "电话",
  "email": "邮箱",
  "city": "所在城市",
  "education": [
    {
      "school": "学校",
      "major": "专业",
      "degree": "学历",
      "graduation_time": "毕业时间"
    }
  ],
  "skills": ["技能1", "技能2"]
}
```

字段缺失时允许返回空字符串或空数组，但字段本身必须存在。

### 4.3 score

命令：

```bash
resume-cli score ./resume.pdf --jd ./jd.txt
resume-cli score ./resume.pdf --jd ./jd.txt --mock
resume-cli score ./resume.pdf --jd ./jd.txt --output result.json
```

职责：

1. 读取 PDF 简历文本。
2. 读取 JD 文本。
3. 调用 AI 评估候选人与 JD 的匹配度。
4. 校验评分结构。
5. 程序侧根据固定权重计算 `overall_score`。
6. 输出格式化 JSON。

输出结构：

```json
{
  "overall_score": 82,
  "skill_score": 88,
  "experience_score": 80,
  "education_score": 75,
  "comment": "候选人具备较好的全栈开发基础，技能与岗位要求较匹配，但缺少明确的大模型应用经验。",
  "interview_questions": [
    "请介绍一个你主导过的全栈项目。",
    "你是否有调用大模型 API 的实际经验？"
  ]
}
```

JD 错误处理：

- JD 文件不存在。
- JD 路径不是文件。
- JD 文件为空。
- JD 文件读取失败。

## 5. AI 输出与重试策略

### 5.1 基本原则

大模型返回结果不可完全信任。所有 AI 返回内容都必须经过：

1. JSON 提取。
2. JSON 解析。
3. schema 校验。
4. 必要的重试或失败提示。

正常 JSON 输出走 stdout，错误信息走 stderr。

### 5.2 本地修复

在重试前，先尝试修复常见格式问题：

- 去掉 Markdown code fence，例如 ```json。
- 去掉 JSON 前后的说明文字。
- 从响应中截取第一个 `{` 到最后一个 `}`。

修复范围应保持克制，只处理常见包装问题，不做复杂猜测式修复。

### 5.3 重试策略

对以下情况进行有限重试：

- AI 返回不是合法 JSON。
- AI 返回 JSON 但缺少必要字段。
- 字段类型错误。
- 评分字段不是整数。
- 评分字段超出 `0-100`。

默认最多重试 2 次，即总计最多 3 次 AI 请求：

```text
initial request + retry 1 + retry 2
```

不进行重试的情况：

- API Key 缺失。
- 认证失败。
- PDF 文本为空。
- JD 文本为空。
- 本地文件错误。
- 明确的请求参数错误。

### 5.4 重试 Prompt

重试时应带上失败原因，而不是简单重复原 prompt。

示例：

```text
Your previous response was not valid JSON.
Error: Expecting value at line 1 column 1.

Return the result again as valid JSON only.
Do not include Markdown code fences.
Do not include explanation text.
```

schema 校验失败时：

```text
Your previous JSON did not match the required schema.
Validation error: skill_score must be between 0 and 100.

Return a corrected JSON object only.
```

## 6. 数据模型设计

建议使用 Pydantic 定义输出模型。

### 6.1 候选人信息模型

```python
class Education(BaseModel):
    school: str = ""
    major: str = ""
    degree: str = ""
    graduation_time: str = ""


class ResumeInfo(BaseModel):
    name: str = ""
    phone: str = ""
    email: str = ""
    city: str = ""
    education: list[Education] = []
    skills: list[str] = []
```

注意：实际代码中不要直接使用可变对象作为默认值，应使用 `default_factory`。

### 6.2 匹配评分模型

AI 可以只输出三个维度分数和解释：

```python
class ScoreDraft(BaseModel):
    skill_score: int
    experience_score: int
    education_score: int
    comment: str
    interview_questions: list[str]
```

程序侧计算最终结果：

```python
overall_score = round(
    skill_score * 0.45
    + experience_score * 0.40
    + education_score * 0.15
)
```

最终输出模型：

```python
class ScoreResult(ScoreDraft):
    overall_score: int
```

所有分数字段必须满足：

```text
0 <= score <= 100
```

## 7. JD 匹配评分设计

### 7.1 实现边界

评分框架通过 prompt 告诉大模型，程序侧负责固定权重计算与格式校验。

不建议在代码中实现复杂关键词评分，因为 JD 和简历匹配属于语义判断，更适合由大模型完成。

推荐边界：

- AI 负责：理解 JD、理解简历、判断技能/经验/教育三个维度分数，生成简要匹配理由和面试问题。
- 程序负责：校验结构、校验分数范围、按固定权重计算 `overall_score`。

### 7.2 评分维度

默认权重：

```text
skill_score: 45%
experience_score: 40%
education_score: 15%
```

该权重是项目默认启发式策略，不代表招聘方官方标准。由于题目未提供权重，本项目按全栈工程师岗位的一般评估重点设定默认值：技能和项目经验优先，教育背景作为辅助因素。后续如果 JD 或招聘方提供明确权重，应优先使用外部配置覆盖默认值。

#### skill_score

衡量候选人技能栈和 JD 技术要求的匹配程度。

关注点：

- 编程语言是否匹配。
- 前端或后端框架是否匹配。
- 数据库、中间件、云服务等基础工程技能是否匹配。
- 是否具备 AI API、LLM、Agent、RAG、工作流等相关经验。
- 必须技能缺失应明显扣分。
- 加分技能只能小幅提高分数。

#### experience_score

衡量候选人的项目经历、工作经历和岗位职责的匹配程度。

关注点：

- 是否有完整项目交付经验。
- 是否有全栈开发经验。
- 是否有后端 API、前端页面、数据库设计、部署上线经验。
- 是否接触过 AI 应用、科研计算、云计算或自动化流程。
- 项目描述是否具体，是否能体现个人职责和成果。

#### education_score

衡量学历、专业和学术背景与岗位要求的匹配程度。

关注点：

- 计算机、软件工程、人工智能、数据科学等专业更匹配。
- 数学、物理、化学、生物信息、计算科学等背景对 AI for Science 岗位有价值。
- 是否满足 JD 的最低学历要求。
- 如果 JD 不强调学历，教育分不应过度影响最终结果。

### 7.3 分数区间

```text
90-100：高度匹配，核心技能、项目经验和岗位职责都非常贴合。
80-89：较高匹配，主要要求基本满足，存在少量短板。
70-79：中等匹配，有一定相关基础，但关键能力或经验存在不足。
60-69：较低匹配，只有部分技能或背景相关，需要较多培养。
0-59：不匹配，核心要求缺失。
```

### 7.4 证据原则

评分必须基于简历和 JD 中明确出现的信息：

- 不能假设候选人具备未提到的技能。
- 简历未体现的能力应按“未体现”处理。
- 项目描述空泛时，经验分不能过高。
- 必须技能缺失应明显影响技能分和综合分。
- 加分项不能掩盖核心要求缺失。

### 7.5 匹配理由与面试问题生成

`comment` 应简洁说明评分依据。`interview_questions` 应围绕关键短板或不确定点生成，用于辅助后续评估。

`comment` 建议包含：

- 主要匹配点。
- 主要短板或未体现的信息。
- 是否建议继续进入后续招聘流程。

`interview_questions` 建议满足：

- 问题数量控制在 2-5 个。
- 聚焦 JD 的关键要求、候选人的短板或简历中未充分证明的能力。
- 不输出泛泛的问题。
- 不假设候选人具备简历未体现的经历。

示例：

```text
候选人具备 Python、React 和后端 API 项目经验，与全栈岗位基础要求较匹配；但简历中未体现大模型 API 或 Agent 应用经验。建议进入后续评估流程时进一步确认 AI 应用集成能力。
```

## 8. Prompt 设计

### 8.1 extract Prompt 要点

要求模型：

- 作为招聘简历解析助手。
- 只基于简历文本提取信息。
- 输出合法 JSON。
- 不输出 Markdown。
- 不输出解释性文字。
- 缺失字段用空字符串或空数组。

输出字段必须包含：

- `name`
- `phone`
- `email`
- `city`
- `education`
- `skills`

### 8.2 score Prompt 要点

要求模型：

- 作为招聘匹配评估助手。
- 根据简历文本和 JD 文本打分。
- 使用固定评分维度。
- 基于证据判断，不臆测。
- 输出合法 JSON。
- 不输出 Markdown。
- 不输出解释性文字。

建议要求 AI 输出：

```json
{
  "skill_score": 88,
  "experience_score": 80,
  "education_score": 75,
  "comment": "候选人与岗位的主要匹配点和短板。",
  "interview_questions": [
    "请介绍一个你主导过的全栈项目。",
    "你是否有调用大模型 API 的实际经验？"
  ]
}
```

然后由程序补充 `overall_score`。

## 9. Mock 模式设计

`--mock` 用于在没有 API Key 或网络不可用时演示完整流程。

原则：

- `parse` 不需要 mock。
- `extract --mock` 返回稳定的候选人 JSON。
- `score --mock` 返回稳定的评分 JSON。
- mock 可以做少量规则提取，例如从简历文本中提取 email 和 phone。
- mock 不追求智能，只保证演示链路可跑通。

示例：

```bash
resume-cli extract ./resume.pdf --mock
resume-cli score ./resume.pdf --jd ./jd.txt --mock
```

## 10. 进度与 token usage

`extract` 和 `score` 可支持 `--verbose` 参数，用于输出执行进度和 token 消耗。

示例：

```bash
resume-cli extract ./resume.pdf --verbose
```

输出原则：

- 业务 JSON 结果始终输出到 stdout。
- 进度、模型名、token usage 等诊断信息输出到 stderr。
- 这样用户可以安全地使用 `>` 将 JSON 重定向到文件，不会混入进度日志。

示例 stderr：

```text
[1/5] Reading PDF...
[2/5] Extracted 4216 characters from PDF.
[3/5] Calling AI model: deepseek-v4-pro[1m]
[3/5] Waiting for AI response...
[4/5] Token usage: input=2310, output=420, total=2730
[5/5] Done.
```

mock 模式不调用模型，token usage 应显示为 0：

```text
[3/5] Using mock extraction.
[4/5] Token usage: input=0, output=0, total=0
```

token usage 不写入业务 JSON，避免偏离题目要求的输出结构。

真实 AI 调用耗时较长时，`--verbose` 模式可以显示 loading 动画。loading 动画只输出到 stderr，并在模型响应完成后结束，不影响 stdout 的 JSON 结果。

实现建议：

- 定义 `TokenUsage`，包含 `input_tokens`、`output_tokens`、`total_tokens`。
- 定义泛型结果包装 `AiResult[T]`，包含 `data` 和 `usage`。
- 真实 AI 调用从 Anthropic-compatible response 的 `usage` 字段读取 token。
- 如果 provider 未返回 usage，则显示 `unavailable` 或省略 token 信息。

## 11. 错误处理设计

错误信息应清晰、可行动。

文件错误示例：

```text
File not found: ./resume.pdf
Not a PDF file: ./resume.txt
Failed to read PDF: <reason>
No text found in PDF. It may be a scanned PDF without OCR text.
```

JD 错误示例：

```text
JD file not found: ./jd.txt
JD file is empty: ./jd.txt
```

AI 错误示例：

```text
ANTHROPIC_AUTH_TOKEN is not set. Please add it to .env or use --mock.
AI request failed: <reason>
AI returned invalid JSON after 2 retries.
AI response schema validation failed: <reason>
```

默认不打印完整 AI 原始响应，避免泄露简历隐私。后续可以增加 `--debug` 输出调试信息。

## 12. 项目结构建议

推荐 Python 项目结构：

```text
resume-cli/
  README.md
  pyproject.toml
  .env.example
  .gitignore
  docs/
    design.md
  examples/
    jd-fullstack.txt
  resume_cli/
    __init__.py
    cli.py
    config.py
    pdf.py
    jd.py
    ai.py
    models.py
    json_utils.py
    mock.py
  tests/
    test_models.py
    test_json_utils.py
```

模块职责：

- `cli.py`：命令行入口和参数定义。
- `config.py`：读取 `.env` 配置。
- `pdf.py`：PDF 文件校验与文本提取。
- `jd.py`：JD 文件读取与空文件校验。
- `ai.py`：真实 AI API 调用、重试与 schema 校验。
- `models.py`：Pydantic 数据模型。
- `json_utils.py`：JSON 提取与常见格式修复。
- `mock.py`：mock 模式输出。

## 12. 测试策略

至少提供 1-2 个基础测试。

建议测试：

- `json_utils` 能从 Markdown code fence 中提取 JSON。
- 分数模型能拒绝超出 `0-100` 的分数。
- JD 空文件校验能返回错误。
- mock 输出满足 schema。

不强制测试真实 AI API，因为它依赖网络、密钥和模型稳定性。

## 13. 验收标准

基础验收：

```bash
resume-cli --help
resume-cli parse ./examples/resume.pdf
resume-cli extract ./examples/resume.pdf --mock
resume-cli score ./examples/resume.pdf --jd ./examples/jd.txt --mock
resume-cli extract ./examples/resume.pdf --mock --output result.json
```

测试验收：

```bash
pytest
```

真实 AI 验收：

```bash
cp .env.example .env
# Fill ANTHROPIC_AUTH_TOKEN in .env
resume-cli extract ./examples/resume.pdf
resume-cli score ./examples/resume.pdf --jd ./examples/jd.txt
```

## 14. 关键设计结论

- API Key 使用 `.env` 管理，不在代码中硬编码。
- 代理配置暂不关注。
- AI 输出必须做 JSON 解析和 schema 校验。
- 常见 JSON 包装问题先本地修复。
- AI 格式错误最多重试 2 次。
- JD 匹配评分框架通过 prompt 传达给 AI。
- AI 负责语义判断，程序负责固定权重计算。
- `overall_score` 由程序根据 `45% / 40% / 15%` 权重计算。
- `--mock` 是必要的演示能力，不是临时替代品。
