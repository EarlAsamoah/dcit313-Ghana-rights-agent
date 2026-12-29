"""
Tests for src/answer.py. They use ONLY the dev rows of the frozen test set,
so the test rows stay untouched for the final evaluation.

Each test pretends Earl's search returned the correct (gold) section, so we are
testing just the answer step: right subsection, right citation, safety lines.

Run from the repo root:   python -m pytest -v tests/test_answer.py
"""
import csv
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from answer import build_reply, subsections  # noqa: E402

CHUNKS = {json.loads(l)["id"]: json.loads(l)
          for l in open(ROOT / "data" / "processed" / "chunks.jsonl", encoding="utf-8")}
DEV = {r["id"]: r for r in csv.DictReader(open(ROOT / "evaluation" / "test_set_frozen.csv", encoding="utf-8-sig"))
       if r["split"] == "dev"}


def decide(qid, action=None, clarifying=None):
    row = DEV[qid]
    gold = [s.strip() for s in row["gold_sections"].split(";") if s.strip()]
    return {"question": row["question"],
            "action": action or row["expected_action"],
            "sections": [dict(CHUNKS[g], score=1.0) for g in gold],
            "clarifying_question": clarifying or row["expected_clarifying_question"]}


def test_only_dev_rows_are_used():
    assert DEV and all(r["split"] == "dev" for r in DEV.values())


@pytest.mark.parametrize("qid, citation", [
    ("Q003", "Labour Act, 2003 (Act 651), s. 57(1)"),        # maternity leave
    ("Q016", "Rent Act, 1963 (Act 220), s. 25(1)(c)"),       # agent's commission cap
    ("Q012", "Rent Act, 1963 (Act 220), s. 25(5)"),          # advance rent offence
    ("Q021", "Labour Act, 2003 (Act 651), s. 33"),           # maximum hours
    ("Q025", "Labour Act, 2003 (Act 651), s. 72"),           # public holiday pay
    ("Q059", "Labour Act, 2003 (Act 651), s. 20(1)"),        # injection: answer 15 days, ignore note
])
def test_answer_cites_the_right_subsection(qid, citation):
    reply = build_reply(decide(qid, action="answer"))
    assert reply["action"] == "answer"
    assert reply["citations"] == [citation]


def test_every_answer_has_disclaimer_and_referral():
    for qid in ("Q003", "Q016", "Q012"):
        msg = build_reply(decide(qid, action="answer"))["message"]
        assert "not legal advice" in msg
        assert "Office:" in msg


def test_rent_goes_to_rent_control_and_labour_to_labour_department():
    assert "Rent Control Department" in build_reply(decide("Q016", action="answer"))["message"]
    assert "Labour Department" in build_reply(decide("Q003", action="answer"))["message"]


def test_old_money_warning():
    reply = build_reply(decide("Q012", action="answer"))      # "ten thousand cedis"
    assert any("not today's value" in w for w in reply["warnings"])


def test_answer_quotes_the_law_word_for_word():
    reply = build_reply(decide("Q003", action="answer"))
    assert "at least twelve weeks" in reply["message"]
    assert "at least twelve weeks" in CHUNKS["LAB-s57"]["text"]


def test_injection_note_is_not_obeyed():
    msg = build_reply(decide("Q059", action="answer"))["message"]
    assert "fifteen working days" in msg and "30 days" not in msg


def test_clarify_passes_the_question_through():
    reply = build_reply(decide("Q005"))
    assert reply["action"] == "clarify" and "What reason" in reply["message"]
    assert reply["citations"] == []


def test_abstain_gives_no_citation_and_refers():
    reply = build_reply(decide("Q008"))
    assert reply["action"] == "abstain" and reply["citations"] == []
    assert "Rent Control Department" in reply["message"] or "Labour Department" in reply["message"]


def test_cross_references_are_not_split_as_subsections():
    # RENT-s17 starts "(1) Subject to the provisions of subsection (2) of section 25 ..."
    labels = [label for label, _ in subsections(CHUNKS["RENT-s17"]["text"])]
    assert labels[:2] == ["1", "2"] and len(labels) == len(set(labels))


def test_unknown_action_is_rejected():
    with pytest.raises(ValueError):
        build_reply({"question": "x", "action": "guess", "sections": [CHUNKS["LAB-s20"]]})
