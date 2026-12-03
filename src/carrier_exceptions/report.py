"""Render the cases for the terminal and as Markdown."""

from __future__ import annotations

from carrier_exceptions.engine import Case


def _detail(case: Case) -> list[tuple[str, str]]:
    rows = [
        ("What happened", case.summary),
        ("Channel", case.channel),
        ("Owner", f"{case.owner} (deputy: {case.deputy})"),
        ("Missing document", ", ".join(case.missing) or "none"),
        ("Next step", case.next_step),
        ("Due", f"{case.due_at} (raised {case.raised_at})"),
        ("Status", case.status),
    ]
    for line in case.lines:
        text = f"billed {line.billed}, expected {line.expected}, difference {line.difference:+}: {line.reason}"
        rows.append((f"Invoice line {line.code}", text))
    if case.lines:
        rows.append(("Disputed total", f"{case.disputed}"))
    return rows


def render_text(cases: list[Case]) -> str:
    out = ["Carrier Exception Demo · shipment KF-AIR-0412, ZRH to ORD (MODEL)", ""]
    for case in cases:
        out.append(f"{case.case_id} · {case.title}")
        out += [f"  {label + ':':<25}{value}" for label, value in _detail(case)]
        out.append("")
    open_cases = sum(1 for case in cases if case.status in {"waiting for evidence", "needs triage"})
    out.append(f"{len(cases)} cases, {open_cases} waiting for a document or a decision")
    return "\n".join(out) + "\n"


def render_markdown(cases: list[Case]) -> str:
    out = ["# Carrier exception case report", "", "Shipment KF-AIR-0412, Zurich to Chicago, Kestrel Air Cargo (all MODEL).", ""]
    for case in cases:
        out += [f"## {case.case_id} · {case.title}", "", "| | |", "|---|---|"]
        out += [f"| {label} | {value.replace('|', '/')} |" for label, value in _detail(case)]
        out.append("")
    return "\n".join(out)
