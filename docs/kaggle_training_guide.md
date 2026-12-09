# Running the training on Kaggle — step by step

> **Tip:** In VS Code press **Ctrl+Shift+V** to read this as a clean page.

This explains how to fine-tune the AI model using the free computer power on Kaggle.
We do the training on Kaggle because your own computer's graphics card is too small.

**Plain-word reminders:**
- **Fine-tuning** = teaching a ready-made AI model new behaviour by showing it examples.
- **GPU** = a graphics processor; it does the heavy maths for AI training.
- **Notebook** = a document that holds code in boxes ("cells") you run top to bottom.
- **Adapter** = the small file we get at the end; it holds what the model learned.

The notebook to run is in this project at **`model/train_sft.ipynb`**.

---

## Step 1 — Make a Kaggle account
1. Go to **kaggle.com** and sign up (free). You can sign in with Google.

## Step 2 — Verify your phone (REQUIRED, easy to miss)
Kaggle only lets you use the **GPU and the Internet** after you verify a phone number.
1. Click your profile picture (top-right) → **Settings**.
2. Find **Phone verification** → enter your number → enter the code they text you.

> Without this, Steps 5–6 (turning on GPU and Internet) will be greyed out.

## Step 3 — Upload the notebook
1. Top-left **Create** → **New Notebook**.
2. In the notebook, menu **File → Import Notebook**.
3. Upload the file **`model/train_sft.ipynb`** from this project.

## Step 4 — Turn on GPU and Internet
On the right side, open **Session options** (sometimes a "⋮" or a settings icon):
- **Accelerator:** choose **GPU T4 x2** (or **P100** if offered).
- **Internet:** switch **On**.

## Step 5 — Run it
- Menu **Run → Run all**.
- The first cell installs Unsloth (takes a few minutes). Then it loads the model,
  loads the data, and **trains**. Training takes roughly **1–3 hours**.
- Watch the **loss** number while it trains — it should generally go **down**. That
  means it's learning.

## Step 6 — Get the result
- When it finishes, the last cell makes **`lora_adapter.zip`**.
- On the right panel open the **Output** tab, find `lora_adapter.zip`, and
  **download** it.
- Send/keep that file — back on your machine we'll plug it into the agent so the AI
  (not the placeholder list) chooses the attacks.

---

## What "success" looks like
- Training runs to the end with no red errors.
- The adapter is saved (`lora_adapter` folder / `lora_adapter.zip`).
- The **smoke test** cell near the end prints something in the
  `Thought: ... / Command: ...` style — that means the model learned the pentest
  reasoning format. (It does **not** have to be perfect or SQLi-specific yet.)

## If something goes wrong
- **"CUDA out of memory":** the GPU ran out of room. In the notebook, change
  `max_seq_length = 4096` to `2048`, and/or `per_device_train_batch_size = 2` to `1`,
  then Run all again.
- **A line errors because a library changed:** open Unsloth's official Llama-3.1
  notebook (linked from https://github.com/unslothai/unsloth) and copy the matching
  line. Our notebook follows the same recipe.
- **GPU/Internet options greyed out:** you skipped Step 2 (phone verification).

## For your viva — what you can say
"Fine-tuning the full model is impossible on my GPU, so I used QLoRA: the big model
is frozen and loaded in a memory-saving 4-bit form, and I train only a small adapter
on top. I ran this for free on Kaggle's GPU using the Unsloth library, on ~500
penetration-testing walkthroughs, then downloaded the adapter to run locally."
