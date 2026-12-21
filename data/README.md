# Data Documentation

## 1. Overview

This directory contains the legal documents used for the Ghana Rights Agent project. It includes original PDF documents, evidence supporting their use, source records and processed data.

## 2. Directory Structure

- `raw/`: Original downloaded legal documents. These files must remain unmodified.
- `evidence/`: Documents supporting the project's data-use and copyright decisions.
- `processed/`: Extracted and processed legal sections.
- `sources.csv`: Register of the documents, URLs, dates, licences and relevant notes.

## 3. Data Sources

The documents include:

| Document | Description | Usage |
|---|---|---|
| Rent Act, 1963 (Act 220) as amended | Consolidated copy from Parliament | Main corpus |
| Rent Act, 1963 (Act 220) | Laws.Africa reference copy | Reference |
| Labour Act, 2003 (Act 651) | Ghanaian labour legislation | Legal reference |
| Labour Regulations, 2007 (L.I. 1833) | Labour regulations | Legal reference |
| Rent Control Law, 1982 (PNDCL 5) | Historical rent legislation | Test material only |

Full source information is available in `sources.csv`.

## 4. Licences and Permissions

The source register records the applicable licence or copyright information for each document.

Supporting evidence is stored in the `evidence/` directory:

- `ghalii_terms_of_use.pdf`
- `copyright_act_2005_act690.pdf`

The project distinguishes legislative content from the licensing terms applicable to particular PDF copies.

## 5. Data Processing

The original documents are retained in `raw/`.

The planned processing script is `make_chunks.py`. It will extract and divide relevant legal documents into sections for retrieval by the agent.

Processed sections will be stored in JSON Lines format in `processed/chunks.jsonl`.

## 6. Dataset Splits

Training, development and evaluation splits must be documented separately when established.

The evaluation dataset is maintained in `evaluation/`. The frozen evaluation file must not be modified during development or threshold tuning.

## 7. Data Limitations

- Some source documents may contain incomplete text.
- The Labour Act (Act 651) source register identifies an incomplete section 17(1)(b).
- The 1971 Rent Act reference copy does not incorporate later amendments.
- The consolidated Rent Act copy should be checked against the relevant legislation.
- The 1982 Rent Control Law is test material and is not part of the main corpus.
- The legal documents should not be treated as a substitute for professional legal advice.

## 8. Data Integrity

Original PDFs in `raw/` must not be edited.

Changes to extraction or processing should be made through scripts, preserving the original source documents.

