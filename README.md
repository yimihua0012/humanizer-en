# AI Text Humanizer (humanizer-en)

英文 AI 写作痕迹检测与改写技能：识别并移除英文文本中的 AI 写作痕迹，让输出读起来更像自然的人类写作，同时保留核心信息与预期语气（正式 / 随意 / 技术）。模式库基于 Wikipedia WikiProject AI Cleanup（Signs of AI writing），是 `humanizer-zh`（中文版）的英文对应技能。

> 注意：本 README 是给人看的说明文档。Codex 运行时只读取 `SKILL.md`，不会加载本文件。

## 适用场景

英文或中文意图均可触发：

- “remove AI traces / make this sound human / less robotic / sounds like ChatGPT / de-AI”
- “polish this English to sound human / make it less formal / make it sound natural”
- 中文：「英文去AI味」「这段英文太ChatGPT了」「帮我把英文改自然点」「英文 humanize 一下」「这段英文读起来太机械」

不触发：一般校对、语法检查、翻译，以及没有去AI意图的泛化改写（如 “rewrite this paragraph”）。

## 目录结构

| 路径 | 说明 |
| --- | --- |
| `SKILL.md` | 技能主文件：工作流、质量门禁、输出规范、意图映射 |
| `references/ai-patterns.md` | 30 种 AI 写作模式目录（信号词 + 问题 + 修复建议） |
| `references/rewrite-examples.md` | 改写前后示例与“灵魂注入”方法 |
| `scripts/scan_ai_patterns.py` | 辅助脚本：分段、字数统计、关键词扫描、diff |
| `agents/openai.yaml` | 界面元数据（显示名、简短描述、默认提示） |

## 工作流程

```text
Phase 1 扫描（30 模式，记录命中；只检测请求在此结束）
  -> Phase 2 重写（修复命中、变化节奏、注入观点）
  -> Phase 2.5 预览确认（长文本/敏感场景，用户确认后继续）
  -> Phase 3 质量门禁（5 维评分 /50，<35 最多再改两轮）
```

1. **Phase 1 扫描**：对全文跑 30 模式，标记模式编号与位置。只检测（detect）时输出扫描报告即可。
2. **Phase 2 重写**：修复每条命中，打破公式化结构，变化句子开头与段落结尾，保持核心信息与语气。
3. **Phase 2.5 预览确认**：长文本（>1000 词）或敏感场景（公文、学术、法务/财务文案）先展示改写稿 + 逐段 diff + 变更摘要，由用户确认（接受 / 调整语气 / 回退段落）；短文本直接交付。
4. **Phase 3 质量门禁**：Directness / Rhythm / Trust / Authenticity / Tightness 五维评分（总分 50，及格 35）；低于 35 最多再改两轮，仍不达标则停止，交付最佳版本并询问用户。

## 30 模式概览

| 分类 | 模式 |
| --- | --- |
| 内容类（P1–P7） | 意义膨胀、声誉膨胀、分词尾缀、广告语言、模糊归因、挑战展望套话、泛泛积极结尾 |
| 语言类（P8–P17） | AI 热词、动词回避、not only…but also、三连排比、同义词轮换、假范围、堆叠模糊词、填充短语、引号/排版不一致、标题大小写误用 |
| 风格类（P18–P21） | 破折号滥用、加粗滥用、列表内联标题、emoji 滥用 |
| 交互类（P22–P24） | 聊天痕迹、知识截止声明、奉承话 |
| 结构类（P25–P30） | “X, not Y”二元对比、开头模板重复、金句式段落结尾、结构僵化、缩略语僵硬、跨文档风格漂移 |

完整信号词与修复建议见 `references/ai-patterns.md`。

## 辅助脚本用法

```bash
# 字数 / 句数 / 破折号 / 弯引号统计（自动剔除代码块、内联代码、URL）
python scripts/scan_ai_patterns.py count article.md

# 按段落边界分段（默认 400 词，可调）
python scripts/scan_ai_patterns.py segment article.md --words 400

# 关键词扫描（可传多文件，自动做 P30 跨文档风格漂移检查）
python scripts/scan_ai_patterns.py scan article1.md article2.md

# 原文 vs 改写稿的 diff（供 Phase 2.5 预览与变更摘要使用）
python scripts/scan_ai_patterns.py diff original.md rewritten.md
```

脚本只覆盖可用正则表达的模式；结构类模式（P11/P12/P17/P19/P20/P26/P27/P28）仍需人工判断。

## 只检测模式

“detect AI traces / is this AI-written? / 这是AI写的吗 / 检测AI味” 等请求只输出 Phase 1 扫描报告（模式命中 + 位置 + 示例），不做任何改写。

## 输出格式

完整改写交付以下三部分：

1. 改写后的完整文本
2. 变更摘要：表格式（Pattern | Location | Before → After），重复命中聚合计数（如 “P11 rule of three: 6 hits, sections 2-4”）
3. 五维评分表（Directness / Rhythm / Trust / Authenticity / Tightness，共 /50）

## 边界处理

- **超短文本（<50 词）**：照常扫描，不过度改写；本来就自然的直接说明并给一两条可选建议。
- **代码 / Markdown 混合**：只扫描和改写正文，代码块、URL、邮件、数据字面量一律不动。
- **多语言输入**：本技能只检测英文；中文建议使用 `humanizer-zh`，日 / 西 / 德 / 法暂无对应人化技能。

## 维护说明

- 修改后校验：`python scripts/quick_validate.py <skill-folder>`；本机若文件含中文，需先设置 `PYTHONUTF8=1`（校验脚本按系统默认编码读文件）。
- 保持 `SKILL.md` 精简，详细模式内容放 `references/`，新增模式时同步更新 `SKILL.md` 的模式计数、`references/ai-patterns.md` 与 `scripts/scan_ai_patterns.py` 的 `PATTERNS` 表。
