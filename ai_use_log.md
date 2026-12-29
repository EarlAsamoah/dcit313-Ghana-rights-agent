# AI use log

The course handbook (section 11) allows GenAI tools for ideation, debugging and drafting **with transparent disclosure and independent verification**. Every AI-assisted item is listed here with how the team checked it. Nothing here was submitted without a team member checking it and being able to explain it.

**Tool:** Claude (Anthropic), used through the claude.ai app on a personal subscription. Models used during the project: Claude Sonnet 5.5 and Claude Opus 5.5. No paid API is used by the agent itself.

| Date | Member | Task | What the AI produced | How we verified it |
|---|---|---|---|---|
| 2026-11-14 | Adom | Original project (Public Service Agent) | Pitch drafts; draft notes from public agency pages; reading of agencies' terms of use | Project shelved after the terms showed permission problems; notes not used |
| 2026-11-24 | Adom | M1 pitch (UG handbook scope) | Rewrite of the one-page pitch | Superseded by the later scope change |
| 2026-12-01 | Adom | Review of the team plan | Comments on Earl's architecture (abstain step, extractive answers, fine-tuning risk); message drafts | Discussed with Earl |
| 2026-12-08 | Adom | Finding a corpus with no permission letter | Search for openly licensed sources; found GhaLII and the Copyright Act s. 8 | Read GhaLII's terms and s. 8 of Act 690 ourselves; copies saved in `data/evidence/` |
| 2026-12-12 to 15 | Adom, Lawrence | Data sources | Download list; `sources.csv` draft; check of each PDF's licence notice; found that the Rent Act copy lacked amendments | Lawrence downloaded every file by hand; licence lines checked on the PDFs |
| 2026-12-15 | Adom | M1 pitch v5 (rights agent) | Rewritten pitch text; BM25 feasibility test on the Acts | Pitch reviewed and approved by Adom before it was built |
| 2026-12-15 | Adom | `data/make_chunks.py` | The script that splits the Acts into sections | Section counts checked against each Act's table of contents (38/38, 177/177, 41/41); sample sections read against the PDFs |
| 2026-12-15 | Adom | Labour Act s. 17(1)(b) | Found the missing words and the GIPC copy with the full text | GIPC copy downloaded and saved; correction recorded in the script and `data/README.md` |
| 2026-12-15 | Adom | Test set | Template with 10 example rows; check of all 60 rows against the corpus; agreement calculation (kappa) | Every example's key facts checked against the section text; labels made by two members independently |
| 2026-12-15 | Adom | `src/answer.py`, `tests/test_answer.py` | The answer step and 16 tests | Tests run (16 pass) on dev rows only; Adom reviewed the plan and the code |
| 2026-12-15 | Adom | Repo setup | Folder structure (from handbook 6.3), README, requirements, .gitignore, this log, `data/README.md`, decision and weekly log templates | Reviewed by Adom |
| 2026-12-17 to 19 | Adom | UI mockups | Clickable dark-theme mockup of the chat screen (home, answer, clarify and abstain cards, citation sheet, light mode, v2 variant) | Reviewed by Adom; to be agreed with Daniel before he builds the UI |

## To complete

- [ ] Each member adds their own AI use below (tool, date, task, how checked). If you used none, write "none".
- [ ] Confirm whether an AI tool helped draft any of the 60 test questions.

| Date | Member | Task | What the AI produced | How we verified it |
|---|---|---|---|---|
| | Earl | | | |
| | Prince | | | |
| | Daniel | | | |
| | Lawrence | | | |
