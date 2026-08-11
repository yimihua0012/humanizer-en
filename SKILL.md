---
name: humanizer-en
description: >-
  Detect and remove AI writing traces in English text so it reads like natural human writing.
  Covers 30 AI writing patterns across content (meaning inflation, promotional language, vague
  attribution), language (AI buzzwords, rule of three, synonym cycling), style (em-dash overuse,
  bold overload, emoji), structure (binary contrasts, repeated openers, tidy one-liner endings,
  rigid skeletons, contraction stiffness, cross-document style drift), and interaction (chatbot
  traces, knowledge-cutoff disclaimers, sycophancy).
  Use when the user asks to "remove AI traces", "make this sound human", "sounds like ChatGPT",
  "less robotic", "de-AI", "humanize this text", "more natural", "polish this English to sound
  human", "make it less formal/robotic", or supplies machine-written English; also when the user
  expresses de-AI intent in Chinese, e.g. 「英文去AI味」「这段英文太ChatGPT了」「帮我把英文改自然点」
  「英文 humanize 一下」「这段英文读起来太机械」.
  Not for general proofreading, grammar checks, translation, or generic rewrites without de-AI intent.
---

# AI Text Humanizer (English)

Detect and remove AI writing traces in English text while preserving the core information and the expected tone (formal / casual / technical). Based on the Wikipedia WikiProject AI Cleanup database of AI writing patterns, the English counterpart of the `humanizer-zh` skill.

## Forbidden

- Do not change facts, numbers, sources, or core meaning.
- Do not introduce new AI patterns while fixing old ones (no new rule of three, no new em-dashes).
- Do not over-rewrite passages that are already natural.
- Do not flatten the user's tone into generic casual prose.
- Do not delete content with informational value (data, sources) - only cut filler rhetoric.
- Do not deliver final text without a quality score.
- Do not rewrite code blocks, URLs, emails, or data literals.
- Do not loop revisions past the retry cap in Phase 3.

## Required

- Scan all 30 patterns before rewriting; record every hit.
- Score the result on 5 dimensions (total /50); below 35, revise again.
- Preserve core information and intended tone.
- Deliver a change summary (patterns detected and what changed).
- Long text (>1000 words): split into 300-500 word segments at paragraph boundaries, keeping
  headings attached; scan each segment plus the boundary sentences of adjacent segments, rewrite
  each segment independently, reassemble, then run one whole-document quality pass.
- Use scripts/scan_ai_patterns.py for segmentation, word counts, keyword scanning, and diffs.

## Workflow

```text
User text
  |
  v
Phase 1 - Scan
  -> content patterns (7)
  -> language patterns (10)
  -> style patterns (4)
  -> structural patterns (6)
  -> interaction patterns (3)
  |
  v
Phase 2 - Rewrite + soul injection
  -> fix each hit
  -> vary rhythm, add point of view, stay honest
  -> keep core info and tone
  |
  v
Phase 2.5 - Preview checkpoint (long text >1000 words or sensitive scenarios)
  -> show rewritten text + change summary (diff style)
  -> user confirms: accept / adjust tone / revert segments
  -> short, casual, low-stakes text: skip checkpoint
  |
  v
Phase 3 - Quality gate
  -> 5-dimension score (total 50)
  -> >= 35: pass, deliver
  -> < 35: revise (max 2 extra passes), then stop and ask user
```

## Phase 1 - Scan

Run every pattern from [references/ai-patterns.md](references/ai-patterns.md) against the full text. Mark each hit with its pattern number and location. For a "detect only" request, stop after this phase and report the hits.

Scan prose only. Skip fenced code blocks, inline code, URLs, emails, and data literals; never rewrite them. Run the keyword pass with `scripts/scan_ai_patterns.py scan <file>` as a fast helper, then do the manual structural scan - patterns 11, 12, 17, 19, 20, 26, 27, 28 need judgment, not just signal words.

## Phase 2 - Rewrite

Core rules:

- Cut filler openers and crutch words ("it is important to note", "in today's world").
- Break formulaic structures: binary contrasts, dramatic setups, rhetorical framing.
- Vary sentence openers and paragraph endings; break the "X, not Y" habit.
- Vary rhythm: mix short and long sentences; two items beat three; vary paragraph endings.
- Trust the reader: state facts directly; skip hedging and hand-holding.
- Kill quotable-sounding lines; if it reads like a slogan, rewrite it plainly.

Soul injection:

- Have a point of view - react to the facts, don't just report them.
- Vary rhythm deliberately: a short punchy sentence, then a long one that takes its time.
- Acknowledge complexity: "impressive but a little unsettling" beats "impressive".
- First person is honesty, not unprofessionalism.
- Allow some messiness - perfect structure reads algorithmic.
- Be specific about feelings; describe the scene, not the label.

Methods and before/after examples: [references/rewrite-examples.md](references/rewrite-examples.md).

## Phase 2.5 - Preview checkpoint

For long text (>1000 words) or sensitive scenarios (formal documents, academic writing, legal or financial copy), pause after rewriting and show the user:

1. The rewritten text, or a compact diff per segment (removed -> added).
2. The change summary (patterns detected and rewrites).

Then ask: accept, adjust tone, or revert specific segments. If the user cannot respond in this turn (single-shot delivery), ship the rewritten text with the change summary and flag any reverted or uncertain segments for review. For short, casual, low-stakes text, skip the checkpoint and deliver directly.

## Phase 3 - Quality gate

Quick checklist:

- Three consecutive sentences the same length? Break one.
- Paragraph ends on a tidy one-liner? Vary the ending.
- Em dash before a reveal? Delete it.
- More than one "X, not Y" punchline in a document? Cut all but one.
- Three paragraphs opening with the same template? Vary the openers.
- Zero contractions in conversational prose? Add a few.
- Same site mixing quote or dash styles? Unify.
- Metaphor explained? Trust the reader.
- Opened with "Moreover / Furthermore / However"? Consider cutting.
- Rule of three? Make it two or four.

Score on 5 dimensions (total /50):

| Dimension | What it measures | Score |
| --- | --- | --- |
| Directness | States facts directly vs. announces and circles | /10 |
| Rhythm | Sentence lengths vary vs. mechanical repetition | /10 |
| Trust | Concise, respects reader vs. over-explains | /10 |
| Authenticity | Sounds like a real person vs. stiff | /10 |
| Tightness | No fat vs. bloat | /10 |

Pass line: 45-50 excellent; 35-44 pass with room to improve; below 35 fails - return to Phase 2.
Retry cap: revise at most twice more. If still below 35, stop, deliver the best version, list the remaining high-frequency issues, and ask the user whether to accept it or adjust the tone/approach.

## Output format

Deliver all three:

1. Rewritten text - the complete humanized version.
2. Change summary - table with columns Pattern | Location | Before -> After; aggregate repeats ("P11 rule of three: 6 hits, sections 2-4"). For long text, per-segment summaries plus diffs (`scripts/scan_ai_patterns.py diff <original> <rewritten>`).
3. Score table - the 5 dimensions.

## Intent mapping

| User says | Signal | Map to |
| --- | --- | --- |
| "remove AI traces / make this sound human / less robotic / sounds like ChatGPT" | humanize | full pipeline |
| "polish my English / make it less formal / make it sound natural" | tone + de-AI | full pipeline (preserve or shift tone as requested) |
| 中文: 「英文去AI味」「太ChatGPT了」「改自然点」「humanize 一下」「读起来太机械」 | humanize | full pipeline |
| "rewrite this in human voice / de-AI this paragraph" | rewrite + de-AI | full pipeline |
| "detect AI traces / is this AI-written? / 这是AI写的吗 / 检测AI味" | detect, no rewrite | Phase 1 scan report only |
| "score how AI this sounds" | judge | Phase 1 scan report only |
| "rewrite this paragraph" (no de-AI signal) | generic rewrite | do not trigger; outside skill scope |

## Error handling

- Empty input: ask the user to provide the text.
- Non-English input: note this skill targets English; for Chinese suggest `humanizer-zh`.
- Very short text (<50 words): scan still applies; do not over-rewrite. If already natural, say so and list one or two optional tweaks.
- Code/Markdown mixed: scan and rewrite prose only; leave code blocks, URLs, and data untouched.
- Text already natural (score >= 45): say so and list a few optional tweaks.
- Score still below 35 after the retry cap: stop and ask the user (see Phase 3).
- Core information lost in a rewrite: revert that segment, keep the original, and ask the user how to proceed instead of silently dropping it.

## References

- [references/ai-patterns.md](references/ai-patterns.md) - the 30-pattern catalog with English signal words.
- [references/rewrite-examples.md](references/rewrite-examples.md) - soul injection methods and before/after examples.

## Scripts

- [scripts/scan_ai_patterns.py](scripts/scan_ai_patterns.py) - helper for:
  - `count <file>`: word/sentence/character counts (prose only)
  - `segment <file> [--words N]`: split long text at paragraph boundaries (default 400 words)
  - `scan <file>...`: keyword scan for regex-able patterns; structural patterns still need manual review
  - `diff <original> <rewritten>`: per-segment before/after diff

Based on Wikipedia:Signs of AI writing (WikiProject AI Cleanup), same source database as `humanizer-zh`.
