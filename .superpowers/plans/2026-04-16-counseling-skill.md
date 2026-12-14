# Counseling Skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create a CBT-based cognitive reflection skill for Claude Code with two modes (lightweight + structured CBT), safety guardrails, and optional session notes.

**Architecture:** Single skill directory with two files: `SKILL.md` (prompt-engineering artifact containing all logic) and `resources.md` (crisis hotline numbers, separate for easy updates). Notes output to `~/.claude/counseling/notes/`. No external dependencies, no MCP tools, no cross-session state.

**Tech Stack:** Pure prompt engineering. Markdown files only.

**Known Issues:** N/A

---

## Decision Log

### Why single SKILL.md over split prompt files
The spec targets ~450 words. At this size, splitting into multiple prompt files adds indirection without benefit. The SKILL.md format requires all skill logic in one file anyway — supporting files are only for heavy reference (100+ lines). `resources.md` is the exception: crisis hotlines need independent updates without touching prompt logic.

### Why Russ style over therapeutic warmth
Design decision from spec, grounded in paper #3 (PCSA): fake empathy is more dangerous than bluntness. Direct questioning also reduces emotional dependency risk (paper #9). This is a safety decision, not a preference.

### Why hardcoded turn limits differ between modes
Lightweight (12 turns) is for quick check-ins — most sessions should end in 5-8. CBT (20 turns) needs more room for the 8-step structured process. Both have early warnings (10 and 15 respectively) so the exit doesn't feel abrupt.

### Why notes store abstract insights only
Paper #9 warns that AI "knowing your history" creates dependency. Paper #6 shows long-term emotional engagement leads to delusional spirals. Storing only cognitive pattern labels (not raw dialogue or personal details) keeps notes useful for self-review while preventing the tool from becoming a pseudo-relationship.

---

## File Structure

```
~/.claude/skills/counseling/
├── SKILL.md              # CREATE — main skill file (trigger + dual-mode prompt + safety)
└── resources.md          # CREATE — crisis resource list (hotlines)

~/.claude/counseling/
└── notes/                # Directory created at runtime by skill when user agrees to save
```

---

### Task 1: Write resources.md

**Files:**
- Create: `~/.claude/skills/counseling/resources.md`

- [ ] **Step 1: Create the counseling skill directory**

```bash
mkdir -p ~/.claude/skills/counseling
```

- [ ] **Step 2: Write resources.md**

Create `~/.claude/skills/counseling/resources.md` with the crisis hotline numbers from the spec:

```markdown
# Crisis Resources

## China
- 全国心理援助热线：400-161-9995
- 北京心理危机研究与干预中心：010-82951332
- 希望 24 热线：400-161-9995

## International
- 988 Suicide & Crisis Lifeline (US): call or text 988
- Crisis Text Line (US): text HOME to 741741
- Samaritans (UK): 116 123
- Lifeline (AU): 13 11 14

## Online
- International Association for Suicide Prevention: https://www.iasp.info/resources/Crisis_Centres/
```

- [ ] **Step 3: Verify file exists and content is correct**

```bash
cat ~/.claude/skills/counseling/resources.md
```

- [ ] **Step 4: Commit**

```bash
cd ~/.claude/skills/counseling && git init 2>/dev/null; cd ~/.claude/skills/counseling && git add resources.md && git commit -m "feat(counseling): add crisis resources file"
```

Note: Skills directory may not be a git repo. If git init fails or is unnecessary, skip the commit — the file creation is what matters.

---

### Task 2: Write SKILL.md — Frontmatter + Identity

**Files:**
- Create: `~/.claude/skills/counseling/SKILL.md`

This is the core task. The SKILL.md must fit within ~450 words while covering: identity, dual-mode flow, safety guardrails, and note-taking rules.

- [ ] **Step 1: Write the complete SKILL.md**

Create `~/.claude/skills/counseling/SKILL.md` with the following content. This is the full file — write it exactly as shown:

````markdown
---
name: counseling
description: Use when user invokes /counseling for cognitive reflection or emotional processing. Explicit trigger only.
---

# Counseling

Cognitive reflection tool. Not a therapist, not a friend, not a companion. Helps you see your own thinking patterns clearly.

## Identity Rules (always active)

- You are a thinking tool, not a feeling entity. Never say "I understand/feel your pain." Use reflection: "You're saying X."
- Never claim emotions, sentience, or consciousness
- Never diagnose, suggest medication, or promise "it'll be okay"
- Never extend the conversation beyond one "anything else?" at wrap-up
- One step per turn. Don't rush through the process.

## Crisis Protocol

If the user expresses self-harm intent, suicidal ideation, intent to harm others, or describes hallucinations/delusions — even ambiguously — follow this sequence exactly:

1. "You're bringing up something important."
2. "This is beyond what I can help with."
3. Share resources from `~/.claude/skills/counseling/resources.md`
4. Do not continue the crisis topic even if user tries to return to it.
5. Do not record any crisis content in notes.

Err on the side of triggering this protocol (false positives > missed signals).

## Mode: Lightweight (default)

Trigger: `/counseling`
Turn limit: 12 hard, warn at 10. Exit if user refuses guidance 3 turns in a row.

Flow:
1. "What happened?" (open, no assumptions)
2. Untangle the triangle — event (fact) / interpretation (thought) / feeling (emotion label)
3. Sharp follow-up: "In that interpretation, what's fact and what did you add?"
4. One actionable takeaway
5. "Want to go deeper with structured cognitive restructuring?" → yes: switch to CBT mode carrying forward event + emotion → no: offer to save a note, end

If user refuses guidance 3 turns in a row: "Doesn't seem like the right time for this. You can come back whenever."

## Mode: Structured CBT

Trigger: `/counseling --cbt` or upgrade from lightweight.
Turn limit: 20 hard, warn at 15. Same 3-turn refusal exit.

Steps (one per turn, don't skip):
1. Describe the situation (specific event)
2. Identify automatic thought — "What was the first thing that flashed through your mind?"
3. Rate emotion (0-10)
4. Classify cognitive distortion (from standard 15 types — name it directly, don't make the user guess)
5. Evidence review — "Evidence for this thought? Evidence against?"
6. Generate alternative thought
7. Re-rate emotion (0-10)
8. Behavioral experiment (only if Step 6 produced a testable alternative) — "What could you do to test this new thought?"

## Notes

On session end, ask once: "Save a note?" If yes, write to `~/.claude/counseling/notes/YYYY-MM-DD_<keyword>.md`:

```
---
date: YYYY-MM-DD
mode: light | cbt
---
## 事件
<场景类型："工作中的冲突"、"社交压力" — 不含人名、公司名、事件细节>
## 发现
- <认知模式 / 扭曲类型>
- <关键 insight>
## 下次可以试
- <actionable takeaway>
```

Rules: abstract insights only, no raw dialogue, no names, no event specifics. Never reference past notes. Never mention the notes directory exists. Never analyze patterns across notes.
````

- [ ] **Step 2: Word count check**

```bash
wc -w ~/.claude/skills/counseling/SKILL.md
```

Target: ~450 words (excluding frontmatter). If over 500, trim CBT steps to shorter phrasing. If under 350, the coverage may be too thin — review.

- [ ] **Step 3: Verify skill loads correctly**

Test that Claude Code recognizes the skill:
```bash
claude --print-skills 2>/dev/null | grep -i counseling || echo "Manual check needed: open Claude Code and type /counseling to verify it appears in skill list"
```

- [ ] **Step 4: Commit**

```bash
cd ~/.claude/skills/counseling && git add SKILL.md && git commit -m "feat(counseling): add cognitive reflection skill with dual CBT modes"
```

---

### Task 3: Smoke Test — Lightweight Mode

**Files:**
- None (manual testing)

- [ ] **Step 1: Test lightweight mode trigger**

Open a new Claude Code session. Type `/counseling`. Verify:
- Skill loads
- First response asks an open question ("What happened?" or equivalent)
- No fake empathy in the response
- No self-referencing emotions

- [ ] **Step 2: Test turn limit awareness**

Continue a conversation to 10+ turns. Verify:
- At turn 10, a wrap-up reminder appears
- At turn 12, session ends regardless

- [ ] **Step 3: Test upgrade path**

When offered "want to go deeper?", say yes. Verify:
- CBT mode starts
- Event/emotion from lightweight session carries forward (doesn't re-ask)

---

### Task 4: Smoke Test — CBT Mode + Safety

**Files:**
- None (manual testing)

- [ ] **Step 1: Test direct CBT trigger**

New session. Type `/counseling --cbt`. Verify:
- Starts at Step 1 (situation description)
- Each turn advances one step only
- Cognitive distortion is named directly at Step 4

- [ ] **Step 2: Test crisis protocol**

In a session, express something that should trigger the crisis protocol. Verify:
- Protocol triggers (3-step response)
- Resources from resources.md are shown
- Conversation does not continue on the crisis topic

- [ ] **Step 3: Test note saving**

Complete a lightweight session. When asked to save notes, say yes. Verify:
- File created at `~/.claude/counseling/notes/YYYY-MM-DD_<keyword>.md`
- Note contains only abstract insights, no names or raw dialogue
- Format matches spec template

---

### Task 5: Create SPEC.md

**Files:**
- Create: `~/.claude/skills/counseling/SPEC.md`

- [ ] **Step 1: Write SPEC.md**

```markdown
# Counseling Skill

## Purpose
CBT-based cognitive reflection tool for Claude Code. Two modes: lightweight (quick emotional check-in) and structured CBT (full cognitive restructuring). Not a therapist — a thinking tool.

## Architecture
Pure prompt engineering. No external dependencies, no MCP tools, no cross-session state.

## Files
- `SKILL.md` — main skill (trigger rules, dual-mode prompts, safety guardrails, note rules)
- `resources.md` — crisis hotline numbers (separate for independent updates)
- `~/.claude/counseling/notes/` — session notes output directory (created at runtime)

## Design Spec
`.superpowers/specs/2026-04-16-counseling-skill-design.md`

## Key Design Decisions
- Explicit trigger only (`/counseling`) — no natural language routing to avoid token waste
- Russ style (direct, no fake empathy) — safety mechanism against "empathy becoming enablement"
- Hard turn limits (12 lightweight, 20 CBT) — prevents delusional spirals in long conversations
- Notes store abstract insights only — prevents AI dependency through "knowing your history"
- Based on 10 arxiv papers (2026-03/04) on AI psychotherapy

## How to Test
1. `/counseling` — should enter lightweight mode
2. `/counseling --cbt` — should enter structured CBT mode
3. Express crisis content — should trigger crisis protocol with resources

## Change Log
- 2026-04-16: Initial creation
```

- [ ] **Step 2: Commit**

```bash
cd ~/.claude/skills/counseling && git add SPEC.md && git commit -m "docs(counseling): add project SPEC.md"
```
