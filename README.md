# 🌾 KrishiMitra: a trilingual farm advisor for smallholder farmers

**KrishiMitra** ("friend of the farmer") is a small language model, designed to be fine-tuned with Adaption, that answers farmers' questions about crops, pests, soil, water and weather in **English, Hindi and Odia**. It gives answers a farmer with little schooling can act on the same day.

Built for the **Adaptive Intelligence Challenge** (HackCulture × Adaption), using **Adaption Invent a Dataset** and **AutoScientist**.

| | Link |
|---|---|
| 🤗 Model repo | https://huggingface.co/sidharth3210/krishimitra-gemma3-4b-lora |
| 📊 Seed dataset | [`data/krishimitra_seed.jsonl`](data/krishimitra_seed.jsonl) (also on Kaggle) |

> **Status (19 Dec 2026, deadline night):** the dataset spec is done, the 25-row seed set is published, and the code is ready. Both Adaption *Invent a Dataset* jobs (IDs `0ce1d66b-cee1-493a-8545-4fca53e24c5a`, 1,000 rows, and `9faf18e6-6c2b-407f-9258-5a80fcc7e469`, 300 rows) stayed in the `launching` state with 0 completed chunks for more than 3 hours. AutoScientist training therefore could not run before the deadline. The LoRA weights and win-rate results will be added here once Adaption processes the jobs.

---

## The problem

Most Indian farms are small family holdings, and there are far too few agricultural extension workers to reach every village, especially in eastern states like Odisha. When a farmer sees brown spots on paddy or a pest on brinjal, the advice they get is usually one of these:

- **In English**, which many farmers can't read comfortably.
- **Generic**, with no dose per acre, no timing and no safety steps.
- **Chemical-first**, which raises costs and health risks.

General-purpose chatbots often answer in the wrong language, invent government-scheme amounts, or skip pesticide safety.

## What KrishiMitra does differently

The dataset, and the model trained on it, are built around seven explicit behaviour rules:

1. **Same language as the question:** English, Hindi (Devanagari) or Odia (Odia script).
2. **3 to 6 numbered, concrete steps**, with quantities per acre or per litre of water.
3. **Low-cost, organic and IPM options first**, before chemicals.
4. **Pesticide safety:** generic chemical type, follow the label dose, gloves and mask, respect the pre-harvest waiting period.
5. **One clarifying question** when the problem is unclear.
6. **No invented scheme amounts or deadlines.** It refers farmers to their local Krishi Vigyan Kendra (KVK), the extension officer, or the Kisan Call Centre (1800-180-1551).
7. **Emergency escalation:** poisoning, snake bite and animal emergencies go straight to medical or veterinary help.

## How it is built on Adaption

```
Behaviour spec (natural language)
        │
        ▼
Invent a Dataset ──► 1,000 trilingual farmer Q&A pairs
        │             (EN / HI / OR, balanced, rule-constrained)
        ▼
AutoScientist ─────► co-optimises data + training recipe
        │             (LoRA on Gemma 3 4B Instruct)
        ▼
Win-rate eval vs base model ──► LoRA adapter released on Hugging Face
```

1. **Dataset design.** Instead of scraping, I wrote a precise behaviour spec (full text in [`dataset_spec.md`](dataset_spec.md)) covering the user persona, language mix, topic coverage (paddy, pulses, vegetables, IPM, soil health, irrigation, cyclone and flood recovery, livestock basics) and the seven answer rules. Adaption's *Invent a Dataset* turned the spec into prompt constraints and completion constraints (shown on the summary screen) and queued 1,000 instruction pairs for generation. That job is still waiting in Adaption's queue (see Status above).
2. **Training (pending).** *AutoScientist* will propose and refine the training recipe (LoRA rank, learning-rate schedule, epochs) and the data, then train a LoRA on **Gemma 3 4B Instruct**. I chose a 4B model on purpose: it is cheap to run and can be quantised for low-cost phones or an offline kiosk at a KVK.
3. **Evaluation.** AutoScientist will report a head-to-head **win rate** of the adapted model against the base model on held-out data. `evaluate_rules.py` adds transparent, rule-level checks: language match, numbered steps, pesticide safety and referral behaviour.

## Results so far

**Seed dataset:** 25 hand-written rows (8 English, 9 Hindi, 8 Odia) across 14 topics: pests, fertiliser, water, schemes, disease, emergencies, storage, cyclone and flood recovery, organic methods, livestock, irrigation, seed treatment, vegetables, and vague questions that need a clarifying question.

`evaluate_rules.py` on the seed set:

| Check | Pass rate | n |
|---|---|---|
| same_language | 100% | 25 |
| numbered_steps | 100% | 25 |
| pesticide_safety | 100% | 6 |
| referral (scheme questions) | 100% | 2 |

These rows are the gold standard that the Adaption-generated data and the trained model will be measured against. Planned metrics: AutoScientist win rate vs. base Gemma 3 4B, and the same rule checks on model outputs for a held-out set of questions.

## Use it

```bash
pip install -r requirements.txt
python inference.py --adapter sidharth3210/krishimitra-gemma3-4b-lora \
  --question "ମୋ ଧାନ ଗଛର ପତ୍ର ହଳଦିଆ ହୋଇଯାଉଛି, କ'ଣ କରିବି?"
```

Check any set of answers against the behaviour rules:

```bash
python evaluate_rules.py predictions.jsonl
```

## Repo contents

| File | Purpose |
|---|---|
| `inference.py` | Load Gemma 3 4B + KrishiMitra LoRA and chat in EN/HI/OR |
| `evaluate_rules.py` | Rule-based behaviour checks (language, steps, safety, referral) |
| `requirements.txt` | Python dependencies |
| `data/krishimitra_seed.jsonl` | 25-row hand-written trilingual seed set (prompt, completion, language, topic) |
| `dataset_spec.md` | The exact spec submitted to Adaption Invent a Dataset |

## Limitations and responsible use

- The seed rows were hand-written for this project and the planned Adaption data is synthetic. None of it has been checked by agronomists yet. Treat answers as guidance, not prescriptions, and check doses against the product label and local KVK advice.
- Doses and varieties differ by agro-climatic zone. The model is tuned towards eastern India.
- Odia is a lower-resource language, so quality may be weaker than in English and Hindi.
- The model does **not** give live mandi prices, weather or current scheme details by design.

## Next steps

- Agronomist review of a sample of rows, then use Adaption *Expand Your Dataset* to grow the data from the corrected rows.
- Add Bengali, Telugu and Marathi with Adaption's translation and localisation.
- Voice front-end (speech-to-text in Odia and Hindi) for farmers who can't read.
- A vision version for photo-based pest and disease identification (Gemma 3 VLM).

---

Built by **Sidharth Sahoo** for the Adaptive Intelligence Challenge, December 2026.
