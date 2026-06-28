#!/usr/bin/env python3
"""Surface frustration and repeated-correction signals from chat transcripts.

Conservative by design: it does not decide the guardrail. It extracts evidence
(angry/correcting user turns) and, most importantly, finds instructions the user
has had to repeat across multiple sessions. The agent inspects the output.

Schema-aware for Claude Code JSONL transcripts:
- type=="user" with message.role=="user"  -> message.content is the human turn
  (string, or a block list; tool_result blocks are skipped)
- operation=="enqueue" with string content -> a queued user prompt
Plain text / markdown / log files are also scanned line by line.

Usage:
    python3 extract_failure_signals.py ~/.claude/projects/<slug>/*.jsonl
    python3 extract_failure_signals.py <file-or-dir> ...
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

# Frustration / correction markers. Repetition matters more than profanity, so
# correction tells ("no, ...", "I said", "again") are weighted alongside anger.
FRUSTRATION_PATTERNS = [
    # English anger / correction
    r"\bwtf\b", r"\bfuck(?:ing)?\b", r"\bdamn\b", r"\bffs\b",
    r"\bwhy\b.*\b(not|didn'?t|again)\b",
    r"\bi (?:said|told you|asked)\b",
    r"\b(?:not )?again\b", r"\brepeat(?:ing)? myself\b",
    r"\bevery time\b", r"\bstop\b", r"\bnever\b.*\bagain\b",
    r"\bof course\b", r"\bgoes without saying\b",
    r"^\s*no[\s,!.-]", r"\bthis is (?:not|wrong)\b", r"\bi don'?t (?:like|want)\b",
    r"\bwhere is\b", r"\bwhy is\b",
    # Arabic anger / correction
    r"\bلا\b", r"قلت لك", r"قلتلك", r"نفس الغلط", r"نفس الخطأ",
    r"مرة ثانية", r"مرة ثانيه", r"مره ثانية", r"ليش", r"وش هذا",
    r"مو كذا", r"مو كذه", r"غلط", r"خطأ", r"كل مرة", r"كل مره",
    r"عاد", r"يا أخي", r"يا اخي", r"ما طلبت", r"مب كذا",
]

# Topic labels for "what the repeated frustration is about".
REPEAT_PATTERNS = [
    ("source-of-truth", r"\b(source of truth|update everything|live page|served|deployed)\b"),
    ("verification", r"\b(verify|verified|check(?:ed)?|prove|confirm)\b|تأكد|تحقق"),
    ("path/account", r"\b(wrong path|wrong (?:repo|branch|account|folder|mailbox)|not in)\b|المسار|الحساب الغلط"),
    ("git/push", r"\b(commit|push(?:ed)?|remote|head)\b"),
    ("client-facing", r"\b(client[- ]facing|internal|leak)\b|للعميل|داخلي"),
    ("em-dash/style", r"\b(em dash|hype|register|tone)\b|em.?dash|شرطة|مبالغة"),
    ("language/dialect", r"\b(arabic|english|dialect|translate)\b|عربي|سعودي|لهجة"),
    ("missing", r"\b(missing|forgot|left out|skipped)\b|ناقص|نسيت"),
]

TEXT_EXTENSIONS = {".txt", ".md", ".log", ".html"}

# Stopwords to drop when building a repetition fingerprint (EN + light AR).
STOP = set("""a an the to of and or in on for with is are was were be been this that
it its as at by from i you we my your me do does did not no yes please can could
would should will just make made use using update الى من في على عن مع هذا هذه ان
ايش وش لي لك انا انت ما لا""".split())


def iter_files(paths):
    for path in paths:
        p = Path(path)
        if p.is_file():
            yield p
        elif p.is_dir():
            for child in p.rglob("*"):
                if child.is_file() and (child.suffix.lower() in TEXT_EXTENSIONS
                                        or child.suffix.lower() == ".jsonl"):
                    yield child


# Harness scaffolding that arrives as user-role turns but is not a human typing.
NOISE_MARKERS = (
    "<command-name>", "<command-message>", "<command-args>",
    "<local-command", "</local-command",
    "<bash-stdout>", "<bash-stderr>", "<bash-input>",
    "[Request interrupted", "[Image:",
    "Base directory for this skill",
    "Caveat: The messages below were generated",
    "This session is being continued from a previous conversation",
    "Summarize the current session as a handover",
)


def is_noise(text: str) -> bool:
    return any(m in text for m in NOISE_MARKERS)


def block_text(content):
    """message.content may be a str or a list of blocks. Keep human text only."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for b in content:
            if isinstance(b, dict) and b.get("type") == "text" and b.get("text"):
                parts.append(b["text"])
            # tool_result / tool_use / image blocks are not human turns -> skip
        return "\n".join(parts)
    return ""


def iter_user_turns(path):
    """Yield (session_id, text) for human turns; falls back to plain lines."""
    if path.suffix.lower() == ".jsonl":
        for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                d = json.loads(raw)
            except Exception:
                continue
            sid = d.get("sessionId") or str(path)
            if d.get("type") == "user":
                msg = d.get("message") or {}
                if msg.get("role") == "user":
                    text = block_text(msg.get("content")).strip()
                    if text and not is_noise(text):
                        yield sid, text
            elif d.get("operation") == "enqueue" and isinstance(d.get("content"), str):
                text = d["content"].strip()
                if text and not is_noise(text):
                    yield sid, text
    else:
        sid = str(path)
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if line and not is_noise(line):
                yield sid, line


def fingerprint(text):
    """Normalized signature for cross-session repetition detection."""
    low = text.lower()
    # drop slash-commands, urls, and absolute paths (noise, not repeated rules)
    if low.startswith("/") or low.startswith("$"):
        return None
    low = re.sub(r"https?://\S+", " ", low)
    low = re.sub(r"/\S+", " ", low)
    words = [w for w in re.findall(r"[\w؀-ۿ']+", low) if w not in STOP and len(w) > 2]
    if len(words) < 4:
        return None
    return " ".join(words[:12])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--limit", type=int, default=60, help="max evidence lines shown")
    args = ap.parse_args()

    frustration_re = re.compile("|".join(FRUSTRATION_PATTERNS), re.I)
    repeat_res = [(label, re.compile(rx, re.I)) for label, rx in REPEAT_PATTERNS]

    hits = []                                  # (session, snippet)
    topic_counts = Counter()
    session_hits = Counter()
    fp_sessions = defaultdict(set)             # fingerprint -> {sessions}
    fp_example = {}                            # fingerprint -> example text

    for path in iter_files(args.paths):
        for sid, text in iter_user_turns(path):
            compact = re.sub(r"\s+", " ", text).strip()
            # cross-session repetition (every human turn, not only angry ones)
            fp = fingerprint(compact)
            if fp:
                fp_sessions[fp].add(sid)
                fp_example.setdefault(fp, compact[:160])
            # frustration / correction evidence
            if frustration_re.search(compact):
                hits.append((sid[:8], compact[:300]))
                session_hits[sid] += 1
                for label, rx in repeat_res:
                    if rx.search(compact):
                        topic_counts[label] += 1

    print("# Failure Signal Scan\n")
    print(f"Sessions with frustration hits: {len(session_hits)}")
    print(f"Total frustration/correction hits: {len(hits)}\n")

    repeated = sorted(((len(s), fp) for fp, s in fp_sessions.items() if len(s) >= 2),
                      reverse=True)
    if repeated:
        print("## Repeated Across Sessions (highest-value signal)\n")
        print("Instructions/phrasings that recur in 2+ distinct sessions:\n")
        for n, fp in repeated[:20]:
            print(f"- [{n} sessions] {fp_example.get(fp, fp)}")
        print()

    if topic_counts:
        print("## What The Frustration Is About\n")
        for label, count in topic_counts.most_common():
            print(f"- `{label}`: {count}")
        print()

    if session_hits:
        print("## Sessions With Most Hits\n")
        for sid, count in session_hits.most_common(15):
            print(f"- `{sid[:8]}`: {count}")
        print()

    print("## Evidence Lines\n")
    for sid, line in hits[: args.limit]:
        print(f"- `{sid}` {line}")
    if len(hits) > args.limit:
        print(f"- ... {len(hits) - args.limit} more hits omitted")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
