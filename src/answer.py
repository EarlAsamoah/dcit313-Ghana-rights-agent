"""
answer.py - the answer step of the Ghana Rights Agent (owner: Adom).

Purpose
-------
Earl's part searches the law and decides what to do: answer, clarify or
abstain. This file turns that decision into the reply the user reads.

For an ANSWER it is extractive: it quotes the law's own words (it never
rewrites them), picks only the subsection(s) that fit the question, builds the
citation from the record itself, and always adds a referral and the
"legal information, not legal advice" line.

Input  (from Earl):  a dict, see DECISION FORMAT below.
Output (to the UI and to Prince's evaluation):  a dict, see build_reply().
"""

import re

# ---------------------------------------------------------------------------
# DECISION FORMAT agreed with Earl
#
# {
#   "question": "How long is maternity leave?",
#   "action": "answer" | "clarify" | "abstain",
#   "sections": [                      # best first; can be empty for abstain
#       {"id": "LAB-s57", "act": "Labour Act, 2003 (Act 651)", "section": "57",
#        "title": "Maternity, annual and sick leave", "text": "(1) A woman ...",
#        "score": 0.83, "flag": ""},
#       ...
#   ],
#   "clarifying_question": "Do you mean annual, maternity or sick leave?",  # only for clarify
#   "reason": "below threshold"        # optional, for the log
# }
# The section dicts are the records from data/processed/chunks.jsonl plus a score.
# ---------------------------------------------------------------------------

DISCLAIMER = ("This is legal information from the text of the law, not legal advice. "
              "For help with your own situation, contact the office below or a lawyer.")

# Who to refer people to, by the prefix of the section ID.
REFERRALS = {
    "RENT": "the Rent Control Department",
    "LAB": "the Labour Department or the National Labour Commission",
    "LABREG": "the Labour Department or the National Labour Commission",
}
GENERAL_REFERRAL = "the Rent Control Department (housing) or the Labour Department (work)"

# Amounts in these Acts are in pre-2007 cedis or in pounds, so they are historical.
OLD_MONEY = re.compile(r"\b(cedis|pounds|£)\b", re.IGNORECASE)

STOPWORDS = set("""a an the of to in on at by for from with and or but if is are was were be been
being am do does did can could may might must shall should will would i me my mine you your he
him his she her it its we our they them their this that these those what which who whom when
where why how there here not no yes so than then just also any all some such as about into over
under up down out off again dey e na wetin fit dem don abeg""".split())


# ---------------------------------------------------------------------------
# 1. Small text helpers
# ---------------------------------------------------------------------------
def stem(word):
    """Very light stemming so 'entitled' and 'entitlement' match ('entitl')."""
    for suffix in ("ments", "ment", "ings", "ing", "ies", "ied", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            return word[: -len(suffix)]
    return word


def keywords(text):
    return {stem(w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS}


def overlap(question_words, text):
    """How many of the question's important words appear in this piece of law."""
    return len(question_words & keywords(text))


def weighted_scores(question_words, pieces):
    """Score each piece by the question words it contains, where a word that
    appears in only one piece counts more than a word found in many pieces.
    Example: in s. 25, 'fine' appears in several subsections but 'advance' only
    in (5), so a question about advance rent is sent to (5)."""
    piece_words = [keywords(text) for _, text in pieces]
    spread = {w: sum(w in pw for pw in piece_words) for w in question_words}
    return [sum(1 / spread[w] for w in question_words & pw) for pw in piece_words]


# ---------------------------------------------------------------------------
# 2. Split a section into subsections (1), (2) ... and paragraphs (a), (b) ...
#    Only numbers in sequence count, and a "(2)" straight after the word
#    "subsection" is a cross-reference, not a new subsection.
# ---------------------------------------------------------------------------
REFERENCE_WORDS = ("subsection", "subsections", "section", "paragraph", "paragraphs", "regulation", "and", "or", "to")


def _split_sequence(text, labels):
    """Split text at the markers (labels[0]), (labels[1]) ... found in order.
    Returns [(label, piece_text)], or [] if the first marker is not found."""
    pieces, positions, start = [], [], 0
    for label in labels:
        pattern = re.compile(r"\(" + re.escape(label) + r"\)\s")
        found = None
        for m in pattern.finditer(text, start):
            before = text[max(0, m.start() - 15):m.start()].strip().lower()
            if not before.endswith(REFERENCE_WORDS):
                found = m
                break
        if not found:
            break
        positions.append((label, found.start()))
        start = found.end()
    for i, (label, pos) in enumerate(positions):
        end = positions[i + 1][1] if i + 1 < len(positions) else len(text)
        pieces.append((label, text[pos:end].strip()))
    return pieces


def subsections(text):
    parts = _split_sequence(text, [str(n) for n in range(1, 40)])
    return parts if parts else [("", text.strip())]


def paragraphs(sub_text):
    """Return (lead_in, [(letter, text)], tail) for a subsection with (a), (b) ..."""
    parts = _split_sequence(sub_text, list("abcdefghijklmnopqrstuvwxyz"))
    if len(parts) < 2:
        return sub_text, [], ""
    lead_in = sub_text[: sub_text.find(parts[0][1])].strip()
    tail = ""
    # The words after the last paragraph ("..., shall be guilty of an offence")
    # often carry the actual rule, so keep them when quoting one paragraph.
    last_label, last_text = parts[-1]
    m = re.search(r",\s+(shall|is|commits)\b", last_text)
    if m and " shall " not in lead_in:
        tail = last_text[m.start() + 1:].strip()
        parts[-1] = (last_label, last_text[: m.start()].strip())
    return lead_in, parts, tail


# ---------------------------------------------------------------------------
# 3. Pick the best piece of the top section and build its citation
# ---------------------------------------------------------------------------
def cite(section, sub_label="", para_label=""):
    ref = f"s. {section['section']}"
    if sub_label:
        ref += f"({sub_label})"
    if para_label:
        ref += f"({para_label})"
    return f"{section['act']}, {ref}"


def best_extract(question, section, long_subsection_words=80):
    """Return (quoted_text, citation) for the part of the section that best fits."""
    q = keywords(question)
    subs = subsections(section["text"])
    # score each subsection; ties go to the earlier one (usually the main rule)
    scores = weighted_scores(q, subs)
    best = max(range(len(subs)), key=lambda i: (scores[i], -i))
    label, text = subs[best]

    lead_in, paras, tail = paragraphs(text)
    if paras and len(text.split()) > long_subsection_words:
        p_scores = weighted_scores(q, paras)
        p_best = max(range(len(paras)), key=lambda i: (p_scores[i], -i))
        p_label, p_text = paras[p_best]
        if p_scores[p_best] > 0:
            quote = " ".join(x for x in (lead_in, "...", p_text, tail) if x)
            return quote, cite(section, label, p_label)
    return text, cite(section, label)


# ---------------------------------------------------------------------------
# 4. Build the reply for each action
# ---------------------------------------------------------------------------
def referral_for(section_ids):
    prefixes = [sid.split("-s")[0] for sid in section_ids]
    for prefix in prefixes:
        if prefix in REFERRALS:
            return REFERRALS[prefix]
    return GENERAL_REFERRAL


def build_reply(decision):
    """Turn Earl's decision into the reply dict:
    {"action", "message", "citations", "sections_used", "warnings"}"""
    action = decision.get("action")
    question = decision.get("question", "")
    sections = decision.get("sections") or []

    if action == "clarify":
        ask = decision.get("clarifying_question") or "Could you tell me a bit more about your situation?"
        return {"action": "clarify",
                "message": f"Before I answer, I need one detail: {ask}",
                "citations": [], "sections_used": [], "warnings": []}

    if action == "abstain" or not sections:
        office = referral_for([s["id"] for s in sections])
        return {"action": "abstain",
                "message": ("I can't answer that reliably from the Rent Act, the Labour Act or the "
                            f"Labour Regulations. Please contact {office}, or a lawyer, for help."),
                "citations": [], "sections_used": [], "warnings": []}

    if action != "answer":
        raise ValueError(f"Unknown action: {action!r}")

    top = sections[0]
    quote, citation = best_extract(question, top)
    warnings = []
    if top.get("flag"):
        warnings.append(f"Note on the source text: {top['flag']}")
    if OLD_MONEY.search(quote):
        warnings.append("Any money amount quoted here is from the original law (old cedis or pounds) "
                        "and is not today's value.")

    office = referral_for([top["id"]])
    message = "\n\n".join(
        [f"Under the {top['act']}:", f"\"{quote}\"", f"Source: {citation}"]
        + warnings
        + [f"{DISCLAIMER} Office: {office}."]
    )
    return {"action": "answer", "message": message, "citations": [citation],
            "sections_used": [top["id"]], "warnings": warnings}
