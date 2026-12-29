# Ghana Rights Agent

**DCIT 313 (Introduction to AI), University of Ghana, 2026/2027. Route C: grounded document agent (RAG with an abstention policy).**

A question-answering agent for tenants and workers in Ghana. It answers from the text of the **Rent Act, 1963 (Act 220)**, the **Labour Act, 2003 (Act 651)** and the **Labour Regulations, 2007 (L.I. 1833)**, cites the section it used, asks a clarifying question when a question is too vague, and abstains (with a referral) when the law does not clearly support an answer.

> **Legal information, not legal advice.** This is a student research prototype. It quotes the law; it does not advise on anyone's situation. Users are referred to the Rent Control Department, the Labour Department or the National Labour Commission.

## Research question

Does a minimum-support threshold reduce unsupported answers on 40+ reviewed tenant and worker questions?

| Variant | What it does |
|---|---|
| Baseline | Top-1 retrieval, always answers |
| Proposed | Retrieval + threshold + clarify / abstain + section citation |
| Ablation | Proposed system without the threshold |

Primary metric: unsupported-answer rate. Also: answer correctness, citation support, abstention quality, latency.

## Team

| Member | Role |
|---|---|
| Adom Kwaku Asare | Group leader; problem / ethics lead |
| Earl Yaw Asamoah | Agent / system lead |
| Prince Akurugu Akulga | Research / reporting lead |
| Daniel Ladzekpo | Software / testing lead |
| Lawrence Edudzi K. Dartey | Data / evaluation lead |

## Repository structure

```
data/          sources, licences and the processed corpus (see data/README.md)
  raw/           the Acts as downloaded (never edited)
  evidence/      proof of permission (GhaLII terms, Copyright Act, GIPC copy)
  processed/     chunks.jsonl: one record per section (256 sections)
  make_chunks.py rebuilds chunks.jsonl from raw/
  sources.csv    every file, URL, date and licence
src/           agent code (answer.py; retrieve, decide, pipeline and baseline to come)
tests/         automated tests
evaluation/    the frozen test set and the evaluation scripts
results/       result tables, failure log, traced cases, figures
logs/          agent run logs
docs/          pitch, logs, architecture, system card, submission documents
ai_use_log.md  record of AI tool use and how outputs were checked
```

## Setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate     macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
# 1. Rebuild the corpus from the PDFs (prints a check against each table of contents)
cd data
python make_chunks.py
cd ..

# 2. Run the automated tests
python -m pytest -v tests/
```

Pipeline, baseline and evaluation commands will be added here as `src/pipeline.py`, `src/baseline.py` and `evaluation/run_eval.py` are written.

## Evaluation rules

- `evaluation/test_set_frozen.csv` is frozen. Do not edit it.
- Tune anything (e.g. the threshold) on `split = dev` rows only.
- Run baseline, proposed and ablation once on `split = test` rows at the end, on the same cases.

## Data, licences and credit

**Legislation:** provided by Laws.Africa and contributors, via GhaLII (ghalii.org), plus copies from the Parliament of Ghana and the Ghana Investment Promotion Centre (GIPC). Copyright does not vest in Ghanaian enactments (Copyright Act, 2005, Act 690, s. 8). We downloaded every file by hand; no scraping or bulk downloading was used.

| File | Licence |
|---|---|
| `data/raw/2003-ACT651.pdf` (Labour Act) | CC BY-NC-SA 4.0, Laws.Africa |
| `data/raw/1963-ACT220.pdf`, `data/raw/2007-1833(Labour Law).pdf` | No copyright on the legislative content; PDF CC BY 4.0, Laws.Africa |
| `data/raw/rent_act_1963_as_amended_parliament.pdf`, `data/raw/gh-act-1982-5(Rent Control).pdf` | No copyright in enactments (Act 690, s. 8) |
| `data/evidence/` | Kept as evidence of permission; each document belongs to its publisher |

**Processed data:** `data/processed/chunks.jsonl` contains text derived from the Labour Act PDF, so it is shared under the same licence, **CC BY-NC-SA 4.0** (https://creativecommons.org/licenses/by-nc-sa/4.0/). You may reuse it for non-commercial purposes if you credit "Laws.Africa and contributors" and this project, and share any adaptation under the same licence.

**Test set:** `evaluation/` was written by the project team and is shared under CC BY-NC-SA 4.0 as well.

This is a student research prototype. It gives legal information, not legal advice, and is not for commercial use. No personal data is collected or stored.
