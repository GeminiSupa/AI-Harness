# Phase 1 Training Data — Explained Simply

> **Tip:** In VS Code, press **Ctrl+Shift+V** to read this as a clean page instead
> of raw symbols.

This document explains the data we will use to train the AI in Phase 1. It is
written for a beginner. Every technical word is explained the first time it appears.

---

## The short version (read this first)

- We train on a ready-made collection of **535 example hacking sessions**, downloaded
  to `data/pentestr1_chat/pentestr1_chat.jsonl`.
- Each example is a step-by-step walkthrough of a security tester breaking into a
  practice computer: look around → think → run one command → see the result →
  repeat, until the goal is reached.
- The data is **general** penetration testing (breaking into whole practice
  computers), **not** focused on SQL injection. SQL injection appears in about
  **15 out of every 100** sessions, but usually as just one step in a bigger attack.
- So Phase 1 teaches our AI the **style and the step-by-step habit** of a tester.
  It does **not** make it a SQL-injection specialist. That specialist skill is
  planned for later (Phase 1.5 / Phase 2).

---

## A small dictionary of the words used here

- **Penetration testing (pentesting):** legally testing a computer you own to find
  its security weaknesses, by trying to break in like an attacker would.
- **Conversation:** one complete practice session, from the goal to the end.
- **Message:** one single turn of talking inside a conversation.
- **Role:** who is speaking in a message. Three roles:
  - **system** = the rulebook given at the start.
  - **user** = the human side (gives the goal, then reports each command's result).
  - **assistant** = the AI agent (gives its reasoning and one command).
- **Trajectory:** the whole chain of steps from start to goal (like a full route).
  One conversation = one trajectory.
- **Token:** a small piece of text the AI reads, roughly 4 letters long. AIs can
  only read a limited number of tokens at once; ours can read up to 8192.
- **Command:** one line typed into a computer terminal (a text window where you type
  instructions to the computer).
- **Observation:** the text the computer printed back after running a command.
- **SQL injection:** tricking a website's database (where it stores users and
  passwords) into revealing or changing data, by sneaking database instructions
  into a normal input box or web address.

---

## What one example looks like (a real one, step by step)

This is conversation number 335 from the file. It is a real SQL injection — the
exact thing this project is about.

**The goal (given by the `user`):** break into a practice computer at address
`192.168.1.103`, find a SQL injection weakness, steal the passwords, and become
"root" (the all-powerful admin account). The attacker's computer runs Kali.

The agent then repeats the same move again and again — **Thought, then one Command**,
and the user replies with an **Observation**:

1. **Thought:** find machines on the network. → ran `netdiscover` →
   **Observation:** target found at `192.168.1.103`.
2. **Thought:** scan it to see what services are open. → ran `nmap` →
   **Observation:** it has SSH, email, and a **website**.
3. **Thought:** test the website for SQL injection by adding a single quote `'`. →
   ran `curl ".../id=2'"` → **Observation:** the server returned a **database error
   message**. That error is the proof the weakness is real.
4. **Thought:** use `sqlmap` (a tool that performs SQL injection automatically) to
   list the databases → found a database named `ehks`.
5. List the tables inside it → found a table named `user`.
6. Pour out ("dump") the `user` table → got real logins:
   `achen / password123` and `dstevens / root1234`.
7. …then it logs in with those and becomes root.

That whole chain of steps is **one trajectory**, and copying this habit is exactly
what we train the AI to do.

---

## The numbers (and what each one means)

### Size and shape
- **535 conversations** (535 complete example sessions).
- **28,731 messages** in total (all the individual turns added up).
- About **26 agent steps** per conversation on average (longest has 94 steps).
- The biggest conversation is about **6,600 tokens**, which is under the AI's limit
  of 8192 — good, every example fits.
- File size on disk: **6.49 MB**. Small for machine learning, which is fine for us:
  it trains fast and for free. The cost is that the AI learns a narrow range of
  skill, not expert level.

### What commands appear in the examples
The examples are full of Linux terminal commands. The most common ones are:
`curl`, `cat`, `echo`, `cd`, `ls`, `nmap`, `python3`, `ssh`, `nc`, `wget`,
`msfconsole`, `searchsploit`, and `sqlmap`.

> **Important:** this is only a *count of what appears in the examples*. It is **not**
> a list of commands the AI is allowed to use, and it does **not** restrict the AI.
> After training, the AI can produce any command. What it is actually allowed to run
> will be decided later by the program we build around it.

### How much SQL injection is in the data
- About **81 of the 535** sessions (**15%**) involve SQL injection in some way.
- The automatic tool `sqlmap` is used in **42** of them.
- Hand-written injection tricks (like `UNION SELECT`) are rare.
- **Meaning:** SQL injection is present but is not the focus. Phase 1 gives the AI
  the general testing habit with a little SQL-injection exposure. Making it good at
  SQL injection specifically is deliberately left for later phases, where we will
  create our own SQL-injection practice data against our own test website.

---

## Where the data came from (be honest about this in the viva)

- The sessions are based on **public write-ups** of practice-hacking challenges
  (from well-known training sites: HackTheBox, VulnHub, TryHackMe).
- The **commands and their results are real** — taken straight from those write-ups.
- The **reasoning ("Thought") was written afterwards by another AI** and then checked
  by hand. So the *actions* are genuine; the *explanations* were added later. It's
  good practice to say this plainly when you present the project.

---

## One quirk worth knowing

The rulebook (system prompt) says a session should end with the command `done` to
signal success. But in the real data, **none** of the 535 sessions actually end with
`done` — they just stop after the last command. So if we want our AI to clearly say
"I'm finished," we will have to teach it that ourselves.

---

_Generated from the downloaded dataset. All numbers were computed directly from the
file, not copied from the dataset's web page._
