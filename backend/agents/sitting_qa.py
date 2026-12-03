"""Client sitting rows: short answer + plain why; house lines stay in why."""

from __future__ import annotations

import re

_TECH = re.compile(
    r"(In D\d+,|D\d+\s+H\d+|D\d+ \d|lord [A-Z][a-z]+ in H\d|occupants [A-Z]|H\d+ Cancer|H\d+ Leo)"
)


def is_tech(why: str) -> bool:
    w = why or ""
    if w.startswith("In D"):
        return True
    return bool(_TECH.search(w))


def qa(qid: str, question: str, tone: str, answer: str, *, plain: str, why: str | None = None) -> dict:
    return {
        "id": qid,
        "question": question,
        "tone": tone,
        "answer": answer,
        "plain": plain,
        "why": why if why is not None else plain,
    }


def finish(answers: list[dict], plains: dict[str, str] | None = None) -> list[dict]:
    plains = plains or {}
    out = []
    for row in answers:
        row = dict(row)
        why = row.get("why") or ""
        if row.get("id") in plains:
            row["plain"] = plains[row["id"]]
        elif not row.get("plain"):
            row["plain"] = why if why and not is_tech(why) else row.get("answer") or ""
        if not row.get("why"):
            row["why"] = why or row["plain"]
        out.append(row)
    return out


def when_row(question: str, answer: str, why: str, *, tone: str = "mixed") -> dict:
    return qa(
        "when",
        question,
        tone,
        answer,
        plain="This is the clock. Natal capacity stays. It is not a new promise or a dated event as fact.",
        why=why,
    )


def stamp_when(
    sit: dict,
    current: list,
    upcoming: list,
    *,
    question: str,
    empty: str,
    default_say: str,
    current_tone: str = "mixed",
    upcoming_tone: str = "ordinary",
) -> None:
    if current:
        c = current[0]
        say = c.get("say_en") or default_say
        sit["answers"].append(when_row(
            question,
            f"{c['label']} ({c['start']} to {c['end']}). {say}",
            "Dasha is the clock. Natal capacity stays. Not a dated event as fact.",
            tone=current_tone,
        ))
    elif upcoming:
        u = upcoming[0]
        sit["answers"].append(when_row(
            question,
            f"Next: {u['label']} {u['start']} to {u['end']}. {u.get('say_en') or ''}".strip(),
            "Until then, effort is not the same as fruit.",
            tone=upcoming_tone,
        ))
    else:
        sit["answers"].append(when_row(
            question,
            empty,
            "The clock is quiet in this window. Natal capacity stays.",
            tone="ordinary",
        ))


def _sent(text: str) -> str:
    s = (text or "").strip()
    if not s:
        return ""
    return s if s.endswith((".", "?", "!")) else s + "."


def sitting_tail(answers: list[dict]) -> str:
    first = next((r for r in answers if r.get("id") != "when"), None)
    when = next((r for r in answers if r.get("id") == "when"), None)
    return " ".join(p for p in [
        _sent(first.get("answer") if first else ""),
        _sent(when.get("answer") if when else ""),
        "The list below is the sitting. Dasha is the clock.",
    ] if p)


def brief_meaning(*, chart: str, sign: str, lord: str, answers: list[dict], extra: str = "") -> str:
    return " ".join(p for p in [
        f"Your {chart} rises in {sign}, lord {lord}.",
        _sent(extra),
        sitting_tail(answers),
    ] if p)
