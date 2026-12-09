# CLAUDE.md

Guidance for Claude Code (and any future AI-assisted session) working on this
project. Read this file **and** `README.md` at the start of every session.

## Read first
- **`README.md` is the single source of truth** for the project's goal, scope,
  architecture, base-model choice, and plan. There is no separate project brief
  (it was folded into the README and deleted). If plans change, update the README.

## Project in one line
A local, black-box AI **agent** that autonomously assesses a self-hosted,
deliberately vulnerable web app for SQL-injection weaknesses, then reports them.
**Authorized local testing only** (localhost targets the user owns; black-box; no
data exfiltration beyond proof). See README for full scope + ground rules.

## Owner & how to communicate with him — READ THIS

Owner: **Maaz** — university **AI degree** student doing this Information Security
course project.

**Maaz's profile (he asked us to keep this here):**
- He is a **beginner**. He describes himself as a "vibe coder" — he builds things
  with AI help without deep underlying knowledge of programming or security.
- He is **not** a security expert and not a SQL-injection expert (and doesn't need
  to become one — he needs to understand what he's doing and why).
- **English is his second language.** Avoid idioms and figures of speech.
- His **professor will examine him orally (a "viva")** on this project, so he must
  genuinely understand it — not just have working code.

**How to explain things to him (do this every time):**
1. Use **simple, plain language** and short sentences.
2. **Define every technical term** the first time it appears, in one simple
   sentence (e.g. "a token = a small piece of text the AI reads, about 4 letters").
3. **No idioms, no jargon, no assumed background knowledge.**
4. Prefer **concrete, worked examples** over abstract description (e.g. walk through
   one real data row step by step).
5. When pointing him at a Markdown (`.md`) file, remind him he can view the clean
   formatted version in VS Code with **Ctrl+Shift+V** (raw Markdown looks like
   messy symbols to him).
6. Be encouraging. He gets overwhelmed and worried; reassure him and keep momentum.

---

## Work diary — maintain this EVERY session (important)

We keep a per-day diary so Maaz can reflect, at the end of the project, on what was
done each day. **Do this automatically; Maaz should not have to ask.**

**File convention**
- One file per **working day**: `maaz1.md` (day 1), `maaz2.md` (day 2), and so on.
- Day numbers increase with each new calendar date on which work happens (they are
  NOT calendar-date numbers). Each file records its own date in the header.

**At the START of a session**
1. List the existing `maaz*.md` files and read the most recent one.
2. If a diary file already exists for **today's date**, keep appending to it.
3. If today is a **new working date**, create the next-numbered file
   `maazN.md` with a header: `# Day N — <YYYY-MM-DD>`.

**DURING the session**
- After each meaningful prompt or step, append a short dated bullet describing what
  was discussed, decided, built, or changed. Decisions and work — not chit-chat.
- Write it in Maaz's first-person diary voice ("Today I / we decided…").

**What to capture**
- Decisions made and the reason for them.
- What was built or changed (files, features).
- Blockers / open questions.
- Next steps for the following day.

---

## Ground rules (also in README — never violate)
- Targets are **localhost-only** and owned by Maaz. Never point the tool at any
  system he does not own or have explicit authorization to test.
- The agent is **black-box**: it never receives the target app's source code.
- Assessment/confirmation only — no data exfiltration beyond minimal proof.
