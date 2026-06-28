---
name: frustrate-me-once
description: Detect repeated user frustration, repeated corrections, missed source-of-truth updates, path drift, and verification failures across the current chat and related prior sessions, then install a permanent guardrail so the same mistake cannot recur. Use when the user says /frustrate-me-once, /FrustrateMeOnce, $frustrate-me-once, frustrate me once, failure guardrail, permanent solution, stop making me repeat myself, why did this happen again, prevent this next time, add a guardrail, make a hook, update the playbook, curses or asks the agent to learn from a frustrating interaction. The skill audits evidence, proposes a durable guardrail at the right enforcement tier, waits for confirmation, then implements and verifies it.
---

# Frustrate Me Once

## Principle

Turn one frustration into a durable operating rule. Do not just apologize or patch the immediate issue. Identify the repeated failure mode, propose a prevention mechanism at the right enforcement tier, get confirmation, then implement and verify it. The user should have to frustrate you with a given mistake exactly **once**.

## Default Shape

Use this as a **skill first**. Create hooks, scripts, memory files, CLAUDE.md rules, or repo changes only when a confirmed fix needs durable enforcement. The skill is for noticing the pattern and designing the fix; the artifact it installs is the permanent part.

## Environment Note (read first)

This skill targets two hosts. Detect which one you are in and use the matching paths:

- **Claude Code** (default): transcripts live in `~/.claude/projects/<slug>/*.jsonl`; durable guardrails land in `~/.claude/projects/<slug>/memory/*.md` (+ `MEMORY.md` index), `~/.claude/CLAUDE.md`, or hooks in `~/.claude/hooks/` wired through `~/.claude/settings.json`. The `<slug>` is your project's home path with `/` replaced by `-` (e.g. `-Users-you`).
- **Codex**: use its own session/rollout logs and `AGENTS.md` / playbook files. The escalation ladder below still applies; only the paths differ.

If unsure which host, prefer Claude Code paths and say so.

## Workflow

### 1. Gather Evidence

Use the smallest sufficient source set, strongest signal first:

- **Current chat**: user corrections, anger, repeated wording, selected/quoted text, short user turns that immediately follow a long agent turn (a correction tell).
- **Prior sessions** (the "you keep making me repeat myself" case): in Claude Code, use the `search_session_transcripts` MCP tool first for semantic recall of the complaint across sessions. Then, for raw scanning, run the bundled scanner over the transcript store:

```bash
python3 ~/.claude/skills/frustrate-me-once/scripts/extract_failure_signals.py \
  ~/.claude/projects/<slug>/*.jsonl
```

  The scanner is bilingual (EN + Arabic) and reports a **cross-session repetition** section: the same instruction surfacing in multiple sessions is the highest-value signal, stronger than any single angry message.
- **Named local files / live state**: read them when the frustration is about a "done" claim, a pushed file, a live URL, or source-of-truth drift.
- **Existing guardrails**: always read what already exists before proposing (see step 3).

### 2. Name The Failure Mode

Classify in concrete terms. Prefer one or two exact labels:

- **source-of-truth drift**: one artifact was updated but the real/live/served artifact was not.
- **verification gap**: success was claimed without checking the actual user-facing state.
- **path mismatch**: the edit happened in the wrong folder, branch, account, mailbox, browser, repo, or URL.
- **scope leakage**: internal notes, adversarial review, or implementation detail leaked into a client-facing artifact.
- **repeat clarification**: the user had to repeat a rule that should have been carried forward.
- **tool-assumption failure**: a tool/source was assumed unavailable, sufficient, authenticated, or current without verifying.
- **dirty-worktree risk**: unrelated local changes made the normal commit/push path unsafe.
- **handoff ambiguity**: deliverables, live previews, source files, and writer-facing materials were not mapped as a bundle.
- **automation gap**: the task needs a deterministic check, sync script, hook, CI job, or template rule.

### 3. Dedup Against Existing Guardrails (do this before proposing)

A recurring frustration often means a soft rule already exists and is being ignored. Check first:

```bash
grep -rin "<keyword>" ~/.claude/projects/<slug>/memory/MEMORY.md ~/.claude/CLAUDE.md
ls ~/.claude/hooks/
```

Then branch:

- **No existing rule** → propose a new guardrail at the lightest tier that holds (see ladder).
- **Rule exists but was violated anyway** → do not write a duplicate note. The soft rule failed; **escalate one tier** (memory/CLAUDE.md rule → deterministic hook). Say explicitly: "a memory rule for this already existed and was violated, so the fix is enforcement, not another note."

### 4. Propose Guardrails

Produce a short proposal before changing anything:

```markdown
## Failure Pattern
- What happened:
- Why it frustrated you:
- Evidence (sessions/files/lines):
- Existing guardrail?  none | exists-and-was-violated (-> escalate)

## Permanent Guardrail Options
1. Procedural rule (memory / CLAUDE.md):
2. Deterministic check (hook / script):
3. Source-of-truth update:

## Recommended Fix
- Tier: hook | memory | CLAUDE.md | script/template
- I recommend:
- Why this is the lightest reliable fix (or why escalation is needed):
- Files I will change after you confirm:
- How I will verify the old failure is now caught:
```

The recommendation must be concrete enough to execute. Never propose "be more careful."

### 5. Confirmation Gate

Do not implement until the user confirms. Accept clear go-aheads ("go ahead", "do it", "implement", "yes", "commit it"). If the user is still comparing options, keep refining the proposal.

### 6. Implement At The Right Tier (escalation ladder)

Pick the lightest tier that durably holds. Escalate one rung when a lower-tier rule already existed and was violated.

1. **Memory file** (default for judgment rules) — write `~/.claude/projects/<slug>/memory/<type>_<slug>.md` in the documented format, then add a one-line pointer to `MEMORY.md`. Use frontmatter `metadata: { node_type: memory, type: feedback|project|reference, originSessionId: <current> }`. For `feedback`/`project` bodies, include `**Why:**` and `**How to apply:**`. Link related memories with `[[name]]`.
2. **CLAUDE.md rule** — for always-on global behavior that should load every session regardless of recall.
3. **Hook** (`~/.claude/hooks/*.sh` wired in `~/.claude/settings.json`) — for machine-checkable failures that must be caught deterministically (forbidden string in output, missing cache-bust link after push, wrong-path edit). This is the top of the ladder and where repeat violations land. Match the style of your existing hooks in `~/.claude/hooks/`.
4. **Script / template / change-checklist** — when two artifacts must stay synchronized or future work starts from a repeatable artifact.

When touching git, commit only the files relevant to the guardrail unless the user asks otherwise.

### 7. Verify Against The Triggering Failure

Verification must prove the **old failure would now be caught or prevented**, not just that a file was written.

- Live-page mismatch → diff local source against the live URL.
- Internal text leaking to a client artifact → grep the forbidden text in the client-facing output.
- Commit/push confusion → verify remote head and target URL.
- Stale source use → confirm the intended source file/tool/account.
- Hook → trigger it against the original bad input and show the pass/fail output.
- Memory/CLAUDE.md rule → re-read it back and confirm the `MEMORY.md` pointer exists.

### 8. Close With A Guardrail Record

End with: what was frustrating; what permanent rule now exists and at which tier; which files/hooks were added or changed; the exact verification performed; and any remaining limitation.

## Hard Rules

- Never make the user hunt for which artifact was updated.
- Never treat local, draft, generated, and live artifacts as interchangeable.
- Never put internal risk review, adversarial review, debugging notes, or implementation detail into a client-facing deliverable unless explicitly requested.
- Never call a guardrail permanent if it is only a promise in chat.
- Memory **is** a valid durable target on this host. Write memory files directly in the documented format, but only after the confirmation gate, and always add the `MEMORY.md` pointer.
- If a hook, CI workflow, or connector cannot be installed because of permissions, say so plainly and install the next-best enforceable guardrail.
- A frustration that recurs despite an existing rule means the rule is too soft. Escalate; do not restate.

## Output Tone

Be direct and practical. The user is frustrated because the system cost them extra attention. Do not over-explain feelings. Show the mechanism that reduces future attention cost. No em dashes; no hype language.
