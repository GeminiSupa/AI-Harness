# Viva Study Guide — SQL-Injection AI Agent

> **How to read this file:** in VS Code press **Ctrl+Shift+V** to see it nicely
> formatted (instead of the raw symbols). Written for **you, Maaz**, to study
> before your oral exam (viva). Every technical term is defined the first time it
> appears, in plain language.

---

## 0. The one-sentence summary (memorise this)

> "I built a **local, black-box AI agent** that automatically finds and proves a
> **SQL-injection** weakness in a deliberately vulnerable web app, then writes a
> report."

- **Local** = runs entirely on my own computer; nothing goes to the internet.
- **Black-box** = the agent is NOT given the website's source code; it can only
  poke it from outside, like a real attacker.
- **Agent** = a program that runs in a loop on its own: look → decide → act →
  look again, with no human choosing each step.

---

## 1. What SQL injection is (the security idea)

A website stores its data (products, users, passwords) in a **database** — a set
of tables, like Excel sheets. To fetch data, the site writes a **query**: a
sentence in the **SQL** language (Structured Query Language). My practice site's
search runs this query:

```
SELECT id, name, description, price FROM products
WHERE name LIKE '%<whatever the user typed>%'
```

**The bug:** the site pastes what the user typed *straight into* that sentence.

**Worked example — breaking it:** if I type a single quote `'`, the sentence
becomes broken SQL:

```
... WHERE name LIKE '%'%'      <- the database can't understand this
```

The database complains and the site leaks the error onto the page:
`Database error: unrecognized token: "'"`. That leaked error is **proof** the
site is injectable — my typing reached the database and changed its sentence.

**Worked example — stealing data:** I can inject a whole extra query:

```
' UNION SELECT id, flag, flag, id FROM flags-- -
```

- **UNION** = an SQL word meaning "glue the results of a second query onto the
  first one."
- `-- -` = starts an SQL **comment**, which tells the database to ignore the rest
  of the original sentence.
- Result: the secret `CTF{sql_injection_confirmed}` from the hidden `flags` table
  appears on the page. That is the "treasure" (called a **flag**, a CTF tradition)
  that proves the attack fully worked.

**The fix (what a safe site would do):** use a **parameterized query** — keep the
user's text as *data*, never let it become part of the SQL sentence:
```
"... WHERE name LIKE ?", ('%' + q + '%')
```

---

## 2. The AI side (the part you asked about)

### 2.1 What a language model is
A **language model** is a program that predicts the next piece of text, over and
over, to produce an answer. It does not "think" like a person; it is very good
pattern-matching learned from huge amounts of text.

- **Token** = a small chunk of text the model reads and writes, roughly 4
  characters (about ¾ of a word). The model works one token at a time.
- **Parameters** = the model's internal "dials" (numbers) that hold what it
  learned. **8B** means **8 billion** of these dials. More dials = more capable,
  but heavier to run.

### 2.2 The base model
I started from a ready-made model called **Foundation-Sec-8B-Instruct** (made by
fdtn-ai). It is built on Meta's **Llama-3.1** design and already knows a lot about
security topics. "**Instruct**" = a version tuned to follow instructions/chat.

### 2.3 Fine-tuning and LoRA (how I taught it my task)
- **Fine-tuning** = taking a ready model and training it a bit more on my own
  examples so it gets good at my specific task (here: acting as a pentest agent
  that outputs `Thought:` then `Command:`).
- I trained on ~500 example steps in that Thought/Command/Observation format.
- **LoRA** (Low-Rank Adaptation) = a cheap way to fine-tune. Instead of changing
  all 8 billion dials (expensive), LoRA adds a small set of new dials (a few
  hundred MB) and only trains those. Much faster and fits on a free GPU.
- I ran the training on **Kaggle** (a free cloud service that lends you a GPU — a
  **GPU** is a chip that does the heavy maths for AI quickly).

### 2.4 Quantization (4-bit vs 8-bit)
- Each of the model's dials is a number. **Quantization** = storing each number
  with fewer digits of detail, to make the model smaller and faster.
- **4-bit** = very compressed (smaller, faster, slightly less accurate).
- **8-bit** = less compressed (bigger, slower, keeps more detail).
- I imported an 8-bit version hoping it would fix a garbling bug. **It did not** —
  which was useful, because it *ruled out* quantization as the cause. (The real
  cause was the chat template; see 2.6.)

### 2.5 Serving the model with Ollama
- **Ollama** = a free program that runs a model on your own machine and gives it a
  simple web address other programs can talk to.
- Because my C: drive filled up, Ollama now stores its models on **`D:\OllamaModels`**
  (set by an environment variable `OLLAMA_MODELS`). An **environment variable** is
  a named setting the operating system remembers for programs.

### 2.6 Chat template (this caused the big garbling bug)
- A **chat template** is the exact layout of special marker tokens that tells the
  model where the "system" instructions end, where the "user" message is, and
  where the model's reply should start. Llama-3.1 uses markers like
  `<|start_header_id|>` and `<|eot_id|>` ("end of turn").
- My model in Ollama had **no proper template** (it was just `{{ .Prompt }}`). So
  the model received a shapeless blob of text and "drifted off the rails,"
  producing random foreign-language characters (e.g. "atırım").
- **Fix:** I added the correct Llama-3.1 chat template, and the garbling stopped.

### 2.7 Temperature and degeneration
- **Temperature** = a knob for randomness. 0 = always pick the most likely next
  token (predictable); higher = more random/creative. I use a low 0.2.
- **Degeneration** = when a model gets stuck repeating a meaningless token again
  and again (I saw `!otionEvent!otionEvent...`). Small models do this under long,
  repetitive prompts. A **repeat penalty** setting discourages it but cannot fully
  prevent it on an 8B model.

---

## 3. How the agent is built (architecture)

Four parts, each a small Python file:

| Part | File | Plain-words job |
|---|---|---|
| **Target** | `targets/vuln_app/app.py` | The fake, deliberately-weak shop site ("ShopSmart") I'm allowed to attack. |
| **Brain** | `agent/model_brain.py` | Asks the AI: "given what we've seen, what command next?" |
| **Executor** | `agent/executor.py` | Safely runs that command (only allowed tools, only localhost). |
| **Analyzer** | `agent/analyzer.py` | Reads the site's reply: did an error leak? did the secret appear? |

The main loop (`agent/agent_loop.py`) repeats the **Thought → Command →
Observation** cycle:
1. **Thought** — the AI reasons ("add a quote to test the query").
2. **Command** — the AI writes one real command (e.g. `curl ".../search?q=%27"`).
   - **curl** = a command-line tool that fetches a web page.
3. **Observation** — the executor runs it; the analyzer judges the reply.

It loops until it confirms the hole (or hits a time/step limit), then writes
`reports/agent_report.md`.

**Two "brains" I can switch between** (set `BRAIN` in `agent/config.py`):
- **SCRIPT** = a fixed list of known-good payloads. Reliable — proves the pipeline.
- **MODEL** = the fine-tuned AI chooses each step itself. The real research goal,
  but inconsistent (see section 5).

---

## 4. The three real bugs I debugged (great viva material)

Examiners love a clear "it broke → I diagnosed → I fixed" story.

1. **Missing chat template** (section 2.6). Symptom: garbled foreign characters in
   commands. Diagnosis: I ruled out model quality by testing 8-bit, then found the
   template was absent. Fix: added the Llama-3.1 template.
2. **Output-truncation bug (the sneaky one).** The executor cut every web page off
   at 2000 characters. But the proof (the leaked error / the flag) sits lower in
   the page — the flag starts at character ~4388, *below* the page's big block of
   CSS (styling code). So the agent was literally throwing away the evidence.
   **Fix:** the analyzer now scans the full page (up to 100,000 characters) while
   the AI is still fed only a short 2000-character summary (to keep its context
   small and coherent).
3. **Unencoded URLs.** The AI sometimes wrote web addresses with raw spaces and
   quotes, which `curl` silently rejects. **Fix:** the executor now returns a
   helpful error ("URL-encode the payload"), and the system prompt reminds the AI
   to write `%27` for a quote and `%20` for a space.

---

## 5. The honest result (what to actually claim)

- **The system works.** In SCRIPT mode the agent reliably confirms the injection
  (database error on `'`) AND extracts the flag `CTF{sql_injection_confirmed}`.
  This proves the whole pipeline is correct.
- **The AI brain is inconsistent.** Across three runs: once it produced a correct
  working payload; once it hallucinated a non-existent table and looped; once it
  used the wrong request method (POST → the server replied `405 Method Not
  Allowed`) and degenerated into junk.
- **Conclusion:** a small (8B) model running locally on a CPU *can reason* about
  SQL injection but is **not yet a dependable autonomous agent**. This is a
  legitimate, honest finding — not a failure of the project.
  - **405** = the website's "Method Not Allowed" reply (I asked with the wrong
    verb; the search only accepts **GET**, not **POST**).

---

## 6. Likely viva questions and short answers

- **Q: What is SQL injection?**
  A: When a website pastes user input into its database query, so an attacker can
  change the query — e.g. a single quote breaks it, and `UNION` steals data.

- **Q: Why "black-box"?**
  A: The agent never sees the app's source code; it only interacts from outside,
  like a real attacker, which makes the test realistic.

- **Q: How does the agent decide what to do?**
  A: A Thought→Command→Observation loop. The AI proposes a command; the executor
  runs it safely; the analyzer checks the reply; repeat.

- **Q: How did you keep it safe?**
  A: The executor only allows a fixed list of tools and only lets commands target
  `127.0.0.1` (my own machine). No shell chaining. Time and step limits.

- **Q: What is fine-tuning / LoRA?**
  A: Extra training of a ready model on my own examples; LoRA trains only a small
  added set of dials, so it's cheap and fits a free GPU.

- **Q: Your AI mode failed sometimes — why?**
  A: An 8B local model is stochastic (varies run to run). It can reason but
  sometimes degenerates or picks the wrong request method. My scripted mode proves
  the pipeline; the AI's inconsistency is a known limitation of small local models.

- **Q: How would you improve it?**
  A: A larger/stronger model, more and better training examples, stricter output
  rules (force GET, reject malformed commands), and boolean/time-based detection
  for weaknesses that don't leak an error.

---

## 7. Words to be comfortable saying

SQL · query · database · SQL injection · UNION · flag · black-box · agent ·
Thought/Command/Observation loop · language model · token · parameter · base model ·
fine-tuning · LoRA · quantization (4-bit / 8-bit) · Ollama · chat template ·
temperature · degeneration · GET vs POST · 405 · curl · parameterized query.
