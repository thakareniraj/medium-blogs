# AI Evaluation Explained: Precision, Recall, F1, and Beyond

*How to actually measure whether your LLM, RAG pipeline, or AI agent is working — without relying on vibes.*

![Cover illustration showing the three pillars of AI evaluation: Precision and Recall, RAG Faithfulness, and Agent pass@k reliability](images/cover.png)
*Modern AI evaluation combines classic retrieval metrics (Precision, Recall, F1) with LLM faithfulness checks and multi-run agent reliability.*

**Table of contents**

- [Why "it looks good to me" breaks in production](#why-it-looks-good-to-me-breaks-in-production)
- [1. What is AI evaluation?](#1-what-is-ai-evaluation)
- [2. Why plain accuracy lies to you](#2-why-plain-accuracy-lies-to-you)
- [3. Precision, Recall, and F1 in plain English](#3-precision-recall-and-f1-in-plain-english)
- [4. The three layers of modern AI evaluation](#4-the-three-layers-of-modern-ai-evaluation)
- [5. Evaluating RAG: Context Precision, Context Recall, and Faithfulness](#5-evaluating-rag-context-precision-context-recall-and-faithfulness)
- [6. Evaluating AI Agents: pass@k vs. pass^k](#6-evaluating-ai-agents-passk-vs-passk)
- [7. How to actually grade outputs (Code, LLM-as-a-Judge, Humans)](#7-how-to-actually-grade-outputs-code-llm-as-a-judge-humans)
- [8. Which metric should you optimize first?](#8-which-metric-should-you-optimize-first)

---

## Why "it looks good to me" breaks in production

You tweak a system prompt, test three questions in your browser, see nice answers, and push to production. Two hours later, a user reports that the bot missed an obvious policy page or invented a refund rule that doesn't exist.

That is why **AI evaluation** (running repeatable, automated checks against a test set every time you change a prompt, retriever, or model) matters so much. Here is how core metrics like **Precision**, **Recall**, and **F1** actually work in AI apps, how they extend to RAG and agents, and which metric to care about first.

---

## 1. What is AI evaluation?

**AI evaluation** (usually called **evals**) is the practice of measuring how well an AI system performs on a fixed set of real test cases instead of eyeballing a handful of chats.

In normal software, unit tests are binary: `add(2, 2)` either returns `4` or fails. AI outputs are probabilistic and messy, so evals score *how often* your retriever grabs the right documents, *how faithful* the LLM stays to those documents, and *how reliably* an agent finishes a multi-step job.

---

## 2. Why plain accuracy lies to you

The first metric most beginners reach for is **accuracy** (percentage of answers the model got right). On balanced toy datasets, accuracy works fine. On real production problems, it hides disasters.

Take a fraud-detection or toxic-message filter where only 1% of incoming traffic is actually bad. A broken model that blindly predicts "safe" on every single message scores **99% accuracy** while missing 100% of real fraud. Whenever false alarms and missed cases carry different costs, accuracy stops telling the truth — which is why **Precision** and **Recall** exist.

---

## 3. Precision, Recall, and F1 in plain English

Skip the dry textbook equations and think of a **metal detector at airport security**:

- **Precision** asks: *When the detector beeps, how often was it actually a real threat?* High precision means very few false alarms (you aren't pulling innocent travelers out of line).
- **Recall** asks: *Out of all the real threats walking through the gate, how many did the detector catch?* High recall means very few misses (nothing dangerous slips past).

Now look at how that exact same trade-off shows up in a **RAG (Retrieval-Augmented Generation)** search step. Suppose your knowledge base holds **10 documents** that actually answer a user's question. Your retriever returns **8 documents**, and **6** of them are genuinely relevant:

![Worked example showing Precision (6/8 = 75%), Recall (6/10 = 60%), and F1 (66.7%) on a RAG retrieval query](images/fig1_precision_recall.png)
*Worked example (illustrative numbers): Precision measures how clean your returned results are (6/8 = 75%), while Recall measures how much of the true answer set you actually found (6/10 = 60%).*

- **Precision = 6 / 8 = 75%.** Two of the eight chunks were noise that wastes context tokens and can distract the LLM.
- **Recall = 6 / 10 = 60%.** Four relevant documents were never retrieved, so the LLM cannot possibly mention facts inside them.
- **F1 Score = 66.7%.** F1 is the harmonic mean of Precision and Recall — one balanced number that punishes you if *either* precision or recall collapses. You can't cheat F1 by returning all 10,000 documents in your database (100% recall, terrible precision) or by returning only 1 ultra-safe document (100% precision, terrible recall).

---

## 4. The three layers of modern AI evaluation

Precision and Recall alone are not enough once an LLM generates free-form text or calls tools. Modern production teams evaluate across three distinct layers:

![Diagram showing the three layers of modern AI evaluation: Retrieval and Classification, Generation Quality, and Agent End-to-End Reliability](images/fig2_eval_layers.png)
*Each layer catches a different failure mode: retrieval metrics catch missing docs, generation metrics catch hallucinations, and agent metrics catch broken tool loops.*

If you only grade the final chat message, you can't tell *why* an answer failed. Separating retrieval checks from generation checks tells you immediately whether to fix your search index or fix your prompt.

---

## 5. Evaluating RAG: Context Precision, Context Recall, and Faithfulness

Frameworks like **RAGAS** popularized splitting RAG evaluation into two halves so you can debug them independently:

**Context Precision (Retrieval Precision).** Did your vector or hybrid search put the relevant chunks at the top, or did it stuff the prompt with unrelated paragraphs? If Context Precision is low, your LLM wastes tokens reading noise and gets confused. *(Ranking metrics like **MRR** and **NDCG** go one step further by checking whether the best chunk landed at rank #1 instead of rank #8.)*

**Context Recall (Retrieval Recall).** Did the retrieved chunks contain all the facts needed to answer the question? If Context Recall is low, upgrading to a smarter LLM won't fix the bug — the missing fact was never in the prompt to begin with.

**Faithfulness (Groundedness).** Once the LLM writes an answer, can every claim in that answer be traced directly back to the retrieved chunks? Low faithfulness means the model is hallucinating facts from its training weights instead of sticking to your source docs.

**Answer Relevance.** Even a faithful answer can be useless if it dodges the user's actual question. Answer Relevance checks whether the reply directly addresses what the user asked.

---

## 6. Evaluating AI Agents: pass@k vs. pass^k

When an AI agent runs a 10-step coding or support workflow, running a test once isn't enough because LLMs are non-deterministic. An agent might pass on Monday and fail the exact same task on Tuesday.

In Anthropic's engineering guide *Demystifying Evals for AI Agents*, two multi-trial metrics separate "cool demo" from "production ready":

- **pass@k (best-case capability):** The odds that an agent succeeds **at least once** in `k` attempts. If you give a coding agent 3 tries and a human picks the working patch, `pass@3` tells you whether the model is capable of solving the problem at all.
- **pass^k (consistency):** The odds that an agent succeeds on **every single one** of `k` consecutive tries. If a single run succeeds 80% of the time, `pass^3` drops to roughly 51% (0.8 cubed). For unattended customer support or billing automation, consistency matters far more than a lucky one-off win.

Alongside `pass@k` and `pass^k`, track **tool-call accuracy** (did the agent pick the right function with valid JSON arguments?), **step count**, and **token cost per resolved task**.

---

## 7. How to actually grade outputs (Code, LLM-as-a-Judge, Humans)

Collecting 30 to 50 real test cases (your **golden dataset**) is step one. Grading them cleanly is step two, and Anthropic's eval guide groups graders into three practical tiers:

**Deterministic code graders.** Use plain code wherever possible: exact JSON schema checks, regex checks, unit tests for generated code, or verifying that a database row actually updated. Code graders are fast, free, and 100% repeatable.

**LLM-as-a-Judge.** When there is no single "exact string" answer (like grading Faithfulness, tone, or summary quality), a separate LLM scores the output against a strict rubric — ideally binary pass/fail or a tight 1-to-3 scale rather than a fuzzy 1-to-10 rating. Watch out for judge bias: LLM judges often favor longer, more polite answers even when they are subtly wrong, so calibrate your judge against 20 human-labeled examples first.

**Human review.** Humans don't scale to 5,000 runs a night, yet they are essential for building your initial golden dataset, auditing judge drift, and inspecting weird edge cases that automated scores miss.

---

## 8. Which metric should you optimize first?

You almost never maximize Precision and Recall equally at the same time — tightening a threshold raises one and lowers the other. Pick the metric that matches the real cost of getting it wrong:

![Decision flowchart routing between optimizing Recall, Precision, F1 plus Faithfulness, and pass^k Agent Reliability](images/fig3_decision_guide.png)
*Match your primary metric to your biggest failure cost: optimize Recall when misses are dangerous, Precision when false alarms hurt, and pass^k when unattended agents must be consistent.*

If you haven't built an eval suite yet, don't wait for a fancy platform. Export 25 real user queries into a CSV or JSON file, write down what a good answer (or right retrieved doc) looks like, and run that check before every prompt change. Even a tiny 25-case eval catches regressions that eyeballs miss every time.

*[Author's note: add 2–3 sentences here about a real prompt or RAG change that looked fine in manual testing until an eval caught a drop in Recall, Precision, or Faithfulness.]*

---

Hey, I'm Niraj Thakare 👋

I've been working in the AI space for about 2 years, mostly figuring out how to make AI systems useful in the real world. I spend a lot of my time with LLMs, RAG and practical AI applications. I'm less into heavy theory and more into building things people can actually use, without breaking everything on day one.

You can connect with me on [LinkedIn](https://www.linkedin.com/in/niraj-thakare-953571222/), and if you have any suggestions, feel free to send them to my [email](mailto:nirajthakare26@gmail.com). Adios, amigo!

---

## Author notes

*(Not for publishing — `tools/md_to_medium_html.py` automatically strips everything from `## Author notes` onward.)*

### Research & verification notes
- **Primary sources referenced:** RAGAS framework documentation (Context Precision, Context Recall, Faithfulness, Answer Relevance) and Anthropic Engineering's *Demystifying Evals for AI Agents* (`pass@k` vs. `pass^k`, code vs. model vs. human graders).
- **Illustrative math & analogies:** The 10-doc / 8-retrieved / 6-relevant worked example (`Precision = 75%`, `Recall = 60%`, `F1 = 66.7%`), the 80% per-run `pass^3 ≈ 51%` (`0.8^3 = 0.512`) calculation, and the airport metal detector analogy are original teaching illustrations.
- **TOC links in Medium:** Validated locally by `tools/md_to_medium_html.py`, but untested inside Medium. Test the first and last TOC entries in a Medium draft; remove hyperlinks if Medium strips heading `id`s.
- **Originality check:** Drafted from research notes in original wording. Run through a plagiarism checker (such as Copyscape or Grammarly) and read aloud once before publishing.

### SEO & Medium Distribution
- **SEO Title (58 chars):** `AI Evaluation Explained: Precision, Recall, F1, and Beyond`
- **SEO Meta Description (151 chars):** `Learn how AI evaluation works — from Precision, Recall, and F1 in RAG pipelines to Faithfulness, LLM-as-a-Judge, and pass@k vs. pass^k for AI agents.`
- **URL Slug:** `ai-evaluation-precision-recall-f1-explained`
- **Suggested 5 Medium Tags (2 Broad + 2 Mid-tier + 1 Niche):**
  1. `Artificial Intelligence`
  2. `Machine Learning`
  3. `LLM`
  4. `RAG`
  5. `AI Agents`

### Image captions & descriptions (ready to paste when uploading to Medium)

1. **`images/cover.png` (Cover, 1600×800, 2× PNG)**
   - **Position:** Top of article (also set as Medium featured/cover image).
   - **Caption:** Modern AI evaluation combines classic retrieval metrics (Precision, Recall, F1) with LLM faithfulness checks and multi-run agent reliability.
   - **Description / Alt text:** Cover illustration showing the three pillars of AI evaluation: Precision and Recall, RAG Faithfulness, and Agent pass@k reliability.
   - **Origin:** Original programmatic SVG rendered via headless Chrome (`make_images.py`, source in `images/src/`).

2. **`images/fig1_precision_recall.png` (1600×900, 2× PNG)**
   - **Position:** Section 3 ("3. Precision, Recall, and F1 in plain English").
   - **Caption:** Worked example (illustrative numbers): Precision measures how clean your returned results are (6/8 = 75%), while Recall measures how much of the true answer set you actually found (6/10 = 60%).
   - **Description / Alt text:** Worked example showing Precision (6/8 = 75%), Recall (6/10 = 60%), and F1 (66.7%) on a RAG retrieval query with 6 hits, 2 false alarms, and 4 missed relevant documents.
   - **Origin:** Original programmatic SVG rendered via headless Chrome (`make_images.py`).

3. **`images/fig2_eval_layers.png` (1600×900, 2× PNG)**
   - **Position:** Section 4 ("4. The three layers of modern AI evaluation").
   - **Caption:** Each layer catches a different failure mode: retrieval metrics catch missing docs, generation metrics catch hallucinations, and agent metrics catch broken tool loops.
   - **Description / Alt text:** Diagram showing the three layers of modern AI evaluation: Retrieval and Classification metrics, Generation Quality checks, and Agent End-to-End Reliability metrics.
   - **Origin:** Original programmatic SVG rendered via headless Chrome (`make_images.py`).

4. **`images/fig3_decision_guide.png` (1600×900, 2× PNG)**
   - **Position:** Section 8 ("8. Which metric should you optimize first?").
   - **Caption:** Match your primary metric to your biggest failure cost: optimize Recall when misses are dangerous, Precision when false alarms hurt, and pass^k when unattended agents must be consistent.
   - **Description / Alt text:** Decision flowchart routing between optimizing Recall, Precision, F1 plus Faithfulness, and pass^k Agent Reliability based on application risk.
   - **Origin:** Original programmatic SVG rendered via headless Chrome (`make_images.py`).
