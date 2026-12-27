"""
make_chunks.py - split the Acts in raw/ into one record per section.

Purpose
-------
The agent searches sections, not whole PDFs, so every answer can cite
"Labour Act, s. 17". This script reads each PDF listed in DOCS, removes page
headers, footers and the table of contents, splits the body at section
headings, and writes processed/chunks.jsonl (one JSON record per line).

Run it from inside the PROJECT DOCS folder:
    pip install pdfplumber
    python make_chunks.py

It also checks its own work: the section numbers it finds in the body are
compared with the section numbers in each Act's table of contents, and any
difference is printed, so a missed or doubled section is visible straight away.
"""

import json
import re
from pathlib import Path

import pdfplumber

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "raw"
OUT = ROOT / "processed"

# ---------------------------------------------------------------------------
# 1. Which documents go into the corpus, and how each PDF is laid out.
#    "lawsafrica" = GhaLII / Laws.Africa layout ("17. Notice of termination")
#    "parliament" = Parliament of Ghana layout ("Section 17—Recovery of ...")
# ---------------------------------------------------------------------------
DOCS = [
    {
        "file": "rent_act_1963_as_amended_parliament.pdf",
        "code": "RENT",
        "act": "Rent Act, 1963 (Act 220)",
        "version": "As amended by the Local Government Act, 1993 (Act 462); Parliament of Ghana consolidated copy",
        "as_at": "",  # the Parliament copy gives no 'as at' date
        "licence": "No copyright in enactments (Copyright Act 2005, s. 8)",
        "layout": "parliament",
    },
    {
        "file": "2003-ACT651.pdf",
        "code": "LAB",
        "act": "Labour Act, 2003 (Act 651)",
        "version": "Laws.Africa / GhaLII",
        "as_at": "2003-10-10",
        "licence": "CC BY-NC-SA 4.0 (Laws.Africa and contributors)",
        "layout": "lawsafrica",
    },
    {
        "file": "2007-1833(Labour Law).pdf",
        "code": "LABREG",
        "act": "Labour Regulations, 2007 (L.I. 1833)",
        "version": "Laws.Africa / GhaLII",
        "as_at": "2007-06-08",
        "licence": "No copyright on legislative content; PDF CC BY 4.0 (Laws.Africa and contributors)",
        "layout": "lawsafrica",
    },
]

# Known problems in the source text, attached to the record so nobody trusts
# the section blindly. Remove a flag once it has been checked by hand.
FLAGS = {
    "LAB-s17": "s. 17(1)(b) corrected from the GIPC copy of the Act (evidence/labour_act_2003_gipc_copy.pdf); the Laws.Africa PDF drops words here.",
}

# Corrections to errors in the source PDFs: (record id, wrong text, right text, where the right text comes from).
# Each one is applied once and the script stops if the wrong text is no longer found,
# so a corrected or re-downloaded PDF never gets "fixed" twice by mistake.
CORRECTIONS = [
    ("LAB-s17",
     "notice or tow weeks' pay in lieu of notice",
     "in the case of a contract of less than three years, two weeks' notice or two weeks' pay in lieu of notice",
     "GIPC copy of the Labour Act, 2003 (Act 651), s. 17(1)(b)"),
]

# ---------------------------------------------------------------------------
# 2. Text clean-up helpers
# ---------------------------------------------------------------------------
LIGATURES = {"ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl",
             "’": "'", "‘": "'", "“": '"', "”": '"'}

# Lines that are page furniture, not law text.
JUNK = [
    re.compile(r"^By Laws\.Africa and contributors"),       # Laws.Africa footer
    re.compile(r"\(Act \d+ of \d{4}\) Ghana$"),             # Laws.Africa header, e.g. "Labour Act, 2003 (Act 651 of 2003) Ghana"
    re.compile(r"\(Legislative Instrument \d+ of \d{4}\) Ghana$"),
    re.compile(r"^\d{1,3}$"),                                # bare page numbers
]


def clean(text):
    for bad, good in LIGATURES.items():
        text = text.replace(bad, good)
    return text


def page_lines(pdf_path):
    """All text lines of the PDF, in order, with page furniture removed."""
    lines = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            for line in (page.extract_text() or "").split("\n"):
                line = clean(line).strip()
                if line and not any(p.search(line) for p in JUNK):
                    lines.append(line)
    return lines


# ---------------------------------------------------------------------------
# 3. Layout rules: where the body starts, what a heading looks like
# ---------------------------------------------------------------------------
LAYOUTS = {
    "lawsafrica": {
        "heading": re.compile(r"^(\d+[A-Z]?)\.\s+([A-Z].{0,150})$"),
        "part": re.compile(r"^Part ([IVXLC]+)\s*[–-]\s*(.+)$"),
        "toc_line": re.compile(r"\.{5,}\s*\d+$"),          # dot leaders = table of contents
        "toc_heading": re.compile(r"^(\d+[A-Z]?)\.\s+.+?\.{5,}"),
    },
    "parliament": {
        "heading": re.compile(r"^Section (\d+[A-Z]?)\s*[—-]\s*(.+?)\.?$"),
        "part": re.compile(r"^PART ([IVXLC]+)\s*[—-]\s*(.+?)\.?$"),
        "toc_line": None,
        "toc_heading": re.compile(r"^(\d+[A-Z]?)\.\s+\S"),
    },
}


def split_sections(doc):
    rules = LAYOUTS[doc["layout"]]
    lines = page_lines(RAW / doc["file"])

    # --- find the table of contents numbers and where the body begins
    toc_numbers = []
    if doc["layout"] == "lawsafrica":
        last_toc = max(i for i, l in enumerate(lines) if rules["toc_line"].search(l))
        toc_numbers = [m.group(1) for l in lines[:last_toc + 1] if (m := rules["toc_heading"].match(l))]
        body = lines[last_toc + 1:]
    else:
        start = next(i for i, l in enumerate(lines) if l.startswith("BE IT ENACTED"))
        toc_numbers = [m.group(1) for l in lines[:start] if (m := rules["toc_heading"].match(l))]
        body = lines[start + 1:]

    # --- walk the body, opening a new record at every section heading
    expected = set(toc_numbers)
    records, current, part = [], None, ""
    for line in body:
        pm = rules["part"].match(line)
        if pm:
            part = f"Part {pm.group(1)} - {pm.group(2).strip()}"
            continue
        hm = rules["heading"].match(line)
        # A line only counts as a heading if its number is in the table of
        # contents and has not been used yet; this stops numbered list items
        # inside a section (e.g. "2. ...") from being mistaken for headings.
        if hm and hm.group(1) in expected:
            expected.discard(hm.group(1))
            current = {
                "id": f"{doc['code']}-s{hm.group(1)}",
                "act": doc["act"],
                "part": part,
                "section": hm.group(1),
                "title": hm.group(2).strip(),
                "lines": [],
            }
            records.append(current)
            continue
        if current:
            current["lines"].append(line)

    return records, toc_numbers


def finish(record, doc):
    text = " ".join(record.pop("lines"))
    text = re.sub(r"(\w)- (\w)", r"\1\2", text)   # re-join words hyphenated across lines
    text = re.sub(r"\s+", " ", text).strip()
    # The last section of an instrument can carry the minister's signature block.
    text = re.sub(r"\s*Hon\. [^.]*?, MP\..*$", "", text)
    record.update({
        "text": text,
        "words": len(text.split()),
        "version": doc["version"],
        "as_at": doc["as_at"],
        "licence": doc["licence"],
        "source_file": f"raw/{doc['file']}",
        "flag": FLAGS.get(record["id"], ""),
    })
    return record


# ---------------------------------------------------------------------------
# 4. Run everything, check against the tables of contents, write the output
# ---------------------------------------------------------------------------
def main():
    OUT.mkdir(exist_ok=True)
    all_records = []
    for doc in DOCS:
        records, toc = split_sections(doc)
        records = [finish(r, doc) for r in records]
        found = [r["section"] for r in records]
        missing = [n for n in toc if n not in found]
        empty = [r["id"] for r in records if r["words"] == 0]
        print(f"{doc['act']}: {len(records)} sections found, {len(toc)} in table of contents, "
              f"{sum(r['words'] for r in records):,} words")
        if missing:
            print(f"   MISSING from body: {missing}")
        if empty:
            print(f"   EMPTY sections: {empty}")
        all_records += records

    by_id = {r["id"]: r for r in all_records}
    for rid, wrong, right, source in CORRECTIONS:
        record = by_id[rid]
        if wrong not in record["text"]:
            raise SystemExit(f"Correction for {rid} no longer matches the source text; check it by hand.")
        record["text"] = record["text"].replace(wrong, right, 1)
        record["words"] = len(record["text"].split())
        print(f"Corrected {rid} using: {source}")

    with open(OUT / "chunks.jsonl", "w", encoding="utf-8") as f:
        for r in all_records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"\nWrote {len(all_records)} records to {OUT / 'chunks.jsonl'}")


if __name__ == "__main__":
    main()
