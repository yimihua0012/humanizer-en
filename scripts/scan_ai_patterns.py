#!/usr/bin/env python3
"""Helper for the humanizer-en skill.

Usage:
  python scan_ai_patterns.py count <file>
  python scan_ai_patterns.py segment <file> [--words N]
  python scan_ai_patterns.py scan <file>...
  python scan_ai_patterns.py diff <original> <rewritten>

Notes:
- All commands operate on prose only: fenced code blocks, inline code, and URLs
  are stripped before counting, scanning, or segmenting.
- The keyword scan covers regex-able patterns only. Structural patterns
  (11, 12, 17, 19, 20, 26, 27, 28) still need manual review.
"""

import argparse
import difflib
import re
import sys
from pathlib import Path


FENCE = re.compile(r"```.*?```", re.S)
INLINE_CODE = re.compile(r"`[^`]+`")
URL = re.compile(r"https?://\S+")
SENTENCE_END = re.compile(r"[.!?](?:\s|$)")

EM_DASH = "\u2014"
EN_DASH = "\u2013"
CURLY_QUOTES = re.compile(r"[\u2018\u2019\u201c\u201d]")


def read_text(path: str) -> str:
    return Path(path).read_text(encoding="utf-8", errors="replace")


def prose(text: str) -> str:
    """Strip code blocks, inline code, and URLs so prose-only checks stay clean."""
    return URL.sub(" ", INLINE_CODE.sub(" ", FENCE.sub(" ", text)))


def word_count(text: str) -> int:
    return len(prose(text).split())


def sentence_count(text: str) -> int:
    return len(SENTENCE_END.findall(prose(text)))


def segment(text: str, max_words: int = 400):
    """Split at paragraph boundaries, grouping until a segment reaches max_words.

    Keeps headings attached to their body and never splits inside a paragraph.
    """
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    segments, current = [], ""
    for para in paragraphs:
        candidate = (current + " " + para).strip()
        if current and word_count(candidate) > max_words:
            segments.append(current)
            current = para
        else:
            current = candidate
    if current:
        segments.append(current)
    return segments


# Pattern number -> (regex, short label). Structural patterns needing judgment
# are deliberately absent; the agent must review them manually.
PATTERNS = {
    1: (r"stands as a testament|serves as a testament|marks a milestone|signals a shift in|reflects a broader trend|underscores the importance|highlights the significance|embodies the spirit|leaves an indelible mark", "meaning inflation"),
    2: (r"independently reported|widely cited|boasts an active|hailed by critics|praised by industry insiders", "reputation inflation"),
    3: (r",\s+(showcasing|ensuring|underscoring|reflecting|highlighting|further cementing|turning|making|creating|building|giving|becoming)\b[^,;.]*$", "participial afterthought"),
    4: (r"\b(seamless|intuitive|user-friendly|cutting-edge|state-of-the-art|revolutionary|game-changing|unparalleled|effortless|vibrant|breathtaking|captivating|world-class|best-in-class)\b", "promotional language"),
    5: (r"experts say|industry reports suggest|some researchers believe|critics argue|multiple sources indicate|studies show", "vague attribution"),
    6: (r"despite these challenges|while obstacles remain|looking ahead|the road ahead|future outlook|as we move forward", "challenges-outlook boilerplate"),
    7: (r"the future looks bright|the possibilities are endless|an exciting time|only time will tell|a journey toward excellence", "generic positive conclusion"),
    8: (r"\b(delve|crucial|moreover|furthermore|additionally|tapestry|landscape|ecosystem|foster|cultivate|nurture|elevate|underscore|highlight|pivotal|robust|comprehensive|myriad|plethora|harness|leverage|unlock|empower|navigate|explore|unveil|showcase|testament|realm|journey|ever-evolving|dynamic|multifaceted|intricate|revolutionize)\b", "AI buzzwords"),
    9: (r"serves as|acts as|functions as|stands as|constitutes|plays the role of|represents a", "copula avoidance"),
    10: (r"not only [^.]* but also|not just [^.]* it is|not merely [^.]* but |is not just", "not-only construction"),
    11: (r"\b([a-zA-Z]+),\s*([a-zA-Z]+),\s*(?:and|or)\s+([a-zA-Z]+)\b", "rule of three (list-level flag)"),
    13: (r"\bfrom [A-Za-z]+ to [A-Za-z]+\b", "false range"),
    14: (r"\b(arguably|potentially|possibly|essentially|fundamentally|virtually|somewhat)\b|it could be argued that|one might say", "hedge stack"),
    15: (r"in order to|due to the fact that|at this point in time|it is important to note|it should be noted|in today's|when it comes to|in the realm of", "filler phrase"),
    16: (r"[\u2018\u2019\u201c\u201d]", "curly quotes (check mixing with straight)"),
    18: (r"[\u2014\u2013]", "em/en dash (check density)"),
    21: (r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", "emoji"),
    22: (r"I hope this helps|Of course!|Absolutely!|Let me know if you have any questions|Feel free to reach out", "chatbot trace"),
    23: (r"as of my last knowledge cutoff|based on my training data|I don't have real-time access|as an AI language model", "knowledge-cutoff disclaimer"),
    24: (r"Great question!|That's an excellent point|You're absolutely right|This is a great observation|I completely agree", "sycophancy"),
    25: (r",\s+not\s+(?:a|an|the|just|really|turn|erase|tie|your|another|to)\b", "binary contrast"),
    29: (r"\b\w+n't\b", "contractions (0 hits can signal stiffness)"),
}


def cmd_count(args):
    text = read_text(args.file)
    print(f"words: {word_count(text)}")
    print(f"sentences: {sentence_count(text)}")
    print(f"characters (prose): {len(prose(text))}")
    print(f"em dashes: {text.count(EM_DASH)}  en dashes: {text.count(EN_DASH)}")
    print(f"curly quotes: {len(CURLY_QUOTES.findall(text))}")


def cmd_segment(args):
    segments = segment(read_text(args.file), args.words)
    for i, seg in enumerate(segments, 1):
        head = " ".join(seg.split())[:70]
        print(f"[{i}/{len(segments)}] {word_count(seg)} words: {head}...")


def cmd_scan(args):
    files = args.files
    drift_curly = {}
    for path in files:
        text = read_text(path)
        body = prose(text)
        hits = []
        for number, (regex, label) in PATTERNS.items():
            matches = list(re.finditer(regex, body, re.IGNORECASE))
            if not matches:
                continue
            examples = []
            for m in matches[:3]:
                s = max(0, m.start() - 40)
                e = min(len(body), m.end() + 40)
                examples.append(" ".join(body[s:e].split()))
            hits.append((number, label, len(matches), examples))
        drift_curly[path] = len(CURLY_QUOTES.findall(text))
        print(f"== {path} (words={word_count(text)}, sentences={sentence_count(text)}) ==")
        if not hits:
            print("   no keyword-level hits")
        for number, label, count, examples in sorted(hits):
            print(f"  P{number} {label}: {count}")
            for ex in examples:
                print(f"    - {ex}")
        contract = len(re.findall(r"\b\w+n't\b", body, re.IGNORECASE))
        em = text.count(EM_DASH)
        en = text.count(EN_DASH)
        print(f"  notes: contractions={contract} em_dashes={em} en_dashes={en} curly_quotes={drift_curly[path]}")
    if len(files) > 1:
        values = set(drift_curly.values())
        if len(values) > 1:
            print(f"\nP30 cross-document drift: curly-quote counts differ across files ({dict(drift_curly)}). Unify quote style.")
        else:
            print("\nP30 cross-document drift: curly-quote counts consistent across files.")


def cmd_diff(args):
    original = read_text(args.original)
    rewritten = read_text(args.rewritten)
    diff = difflib.unified_diff(
        original.splitlines(keepends=True),
        rewritten.splitlines(keepends=True),
        fromfile=args.original,
        tofile=args.rewritten,
        n=1,
    )
    sys.stdout.writelines(diff)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    parser = argparse.ArgumentParser(description="humanizer-en helper")
    sub = parser.add_subparsers(dest="command", required=True)

    p_count = sub.add_parser("count")
    p_count.add_argument("file")

    p_seg = sub.add_parser("segment")
    p_seg.add_argument("file")
    p_seg.add_argument("--words", type=int, default=400)

    p_scan = sub.add_parser("scan")
    p_scan.add_argument("files", nargs="+")

    p_diff = sub.add_parser("diff")
    p_diff.add_argument("original")
    p_diff.add_argument("rewritten")

    args = parser.parse_args()
    {
        "count": cmd_count,
        "segment": cmd_segment,
        "scan": cmd_scan,
        "diff": cmd_diff,
    }[args.command](args)


if __name__ == "__main__":
    main()
