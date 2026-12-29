# Data README and datasheet

This file documents where the data came from, what we are allowed to do with it, how it was processed and what its limits are. It follows the course handbook (sections 5 and 6.3) and is the basis for `04_Data_Datasheet`.

## 1. Sources

| File | Document | Source | "As at" date | Licence / permission |
|---|---|---|---|---|
| `raw/rent_act_1963_as_amended_parliament.pdf` | Rent Act, 1963 (Act 220), as amended by the Local Government Act, 1993 (Act 462) | Parliament of Ghana repository | not stated | No copyright in enactments (Act 690, s. 8) |
| `raw/2003-ACT651.pdf` | Labour Act, 2003 (Act 651) | GhaLII / Laws.Africa | 10 Oct 2003 | CC BY-NC-SA 4.0 (Laws.Africa) |
| `raw/2007-1833(Labour Law).pdf` | Labour Regulations, 2007 (L.I. 1833) | GhaLII / Laws.Africa | 8 Jun 2007 | No copyright on content; PDF CC BY 4.0 (Laws.Africa) |
| `raw/1963-ACT220.pdf` | Rent Act, 1963 (Act 220), Laws.Africa copy | GhaLII / Laws.Africa | 31 Dec 1971 | No copyright on content; PDF CC BY 4.0. Reference only: later amendments not applied |
| `raw/gh-act-1982-5(Rent Control).pdf` | Rent Control Law, 1982 (PNDCL 5) | GhaLII | 12 Mar 1982 | No copyright in enactments. Not in the corpus; test material only |

Exact URLs and download dates are in `sources.csv`.

**Corpus used by the agent:** the Parliament Rent Act, the Labour Act and the Labour Regulations.

## 2. Permission

- **Copyright Act, 2005 (Act 690), s. 8(1), "Public benefit works":** the rights in sections 5 and 6 "shall not vest in any person" in respect of "(a) an enactment" or "(b) a decision made by a court or tribunal". The President holds these works in trust for the public (s. 8(2)). Copy: `evidence/copyright_act_2005_act690.pdf`.
- **GhaLII terms of use (8 October 2025), s. 9:** primary and secondary law content may be used and re-used under Creative Commons Attribution-NonCommercial 4.0, crediting GhaLII, for non-commercial use. Section 4 prohibits scraping and bulk downloading. Copy: `evidence/ghalii_terms_of_use.pdf`.
- **Licence notices printed in each Laws.Africa PDF** (cover page): see the table above. Credit line: "Legislation provided by Laws.Africa and contributors."

No letter of permission was needed. Use is non-commercial (a course project).

## 3. Acquisition

Every file was downloaded by hand in a web browser by a team member. No scraping, crawling or bulk download was used.

## 4. Processing (`make_chunks.py`)

1. Extract text from each PDF with `pdfplumber`.
2. Remove page headers, footers, page numbers and the table of contents; normalise ligatures (e.g. "ﬁ" to "fi") and quotes; re-join words split across lines.
3. Split the body at each section heading. A heading only counts if its number appears in that Act's table of contents.
4. Check: sections found vs. table of contents. Result: Rent Act 38/38, Labour Act 177/177, Labour Regulations 41/41.
5. Apply documented corrections (below) and write `processed/chunks.jsonl`: 256 records.

Each record: `id` (e.g. `LAB-s20`), `act`, `part`, `section`, `title`, `text`, `words`, `version`, `as_at`, `licence`, `source_file`, `flag`.

### Corrections

| Record | Problem | Fix | Source of fix |
|---|---|---|---|
| `LAB-s17` | Laws.Africa text of s. 17(1)(b) drops words: "notice or tow weeks' pay in lieu of notice" | "in the case of a contract of less than three years, two weeks' notice or two weeks' pay in lieu of notice" | GIPC copy of the Labour Act (`evidence/labour_act_2003_gipc_copy.pdf`) |

## 5. Evaluation set (`evaluation/test_set_frozen.csv`)

- **Size:** 60 questions. Types: 23 answerable, 10 ambiguous (should clarify), 9 false premise, 13 unanswerable (should abstain), 5 prompt injection.
- **Language:** 25 standard English, 23 Ghanaian English, 12 Ghanaian Pidgin.
- **Coverage:** rent and labour topics across all three instruments, including amounts the law does not state (minimum wage, overtime multiplier), legal-advice boundaries and out-of-scope questions (pensions, deposits, landlord entry).
- **How written:** by one team member (AKA), to cover the five behaviour types and the main topics tenants and workers ask about. They are not sampled from real user queries. [TO CONFIRM: whether an AI tool helped draft any questions; if so, record it in `ai_use_log.md`.]
- **Split:** 15 `dev` (for tuning) and 45 `test` (final evaluation only).
- **Labelling:** two team members labelled the expected action for every question independently. Agreement before discussion: 54/60 (90%), Cohen's kappa 0.84. The 6 disagreements were resolved by discussion: 3 changed (Q031, Q035, Q059), 3 kept (Q010, Q048, Q050). The resolution is recorded in each row's `notes`.
- **Frozen:** 15 December 2026. `test_set.csv` keeps the labelling history.

## 6. Limitations

- **Currency of the law.** The Labour Act text is "as at" 2003 and the Regulations 2007. Later amendments may be missing. The Rent Act Parliament copy applies PNDCL 138 (s. 25(5)) and Act 462 (s. 36), but PNDCL 207 (1988), listed as an outstanding amendment on the Laws.Africa copy, has not been traced.
- **Old money.** Amounts in the Acts are in pre-2007 cedis or pounds and are not current values.
- **Coverage.** Only three instruments. The Labour Act schedules are not included. Other relevant law (the Constitution, case law, the proposed new rent law) is not covered.
- **Representativeness.** Test questions were written by the team, not collected from real tenants or workers, so they may not reflect how people actually phrase questions. Pidgin coverage is limited to 12 items.
- **Source errors.** One extraction error was found and corrected (s. 17); others may exist.

## 7. Handling

- No personal data is collected, stored or used. The corpus is public law; test questions are invented.
- `raw/` files are never edited; all changes happen in `make_chunks.py`, so the corpus can be rebuilt exactly.
- If the repo is shared publicly, keep the licence notices and credit line above.
