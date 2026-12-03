"""Route each carrier exception by the playbook and check the carrier invoice against the booking."""

from __future__ import annotations

import json
import tomllib
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from importlib import resources
from pathlib import Path
from typing import Any

CENT = Decimal("0.01")


@dataclass(frozen=True)
class InvoiceLine:
    code: str
    billed: Decimal
    expected: Decimal
    reason: str

    @property
    def difference(self) -> Decimal:
        return self.billed - self.expected


@dataclass(frozen=True)
class Case:
    case_id: str
    kind: str
    title: str
    summary: str
    channel: str
    owner: str
    deputy: str
    required: tuple[str, ...]
    on_file: tuple[str, ...]
    missing: tuple[str, ...]
    next_step: str
    raised_at: str
    due_at: str
    status: str
    lines: tuple[InvoiceLine, ...] = ()

    @property
    def disputed(self) -> Decimal:
        return sum((line.difference for line in self.lines if line.difference), Decimal("0.00"))


def data_dir() -> Path:
    return Path(str(resources.files("carrier_exceptions").joinpath("data")))


def _money(value: Decimal) -> Decimal:
    return value.quantize(CENT)


def check_invoice(invoice: dict[str, Any], shipment: dict[str, Any], kg: Decimal) -> tuple[InvoiceLine, ...]:
    """Expected amounts come from the booked rates and the corrected chargeable weight."""
    agreed = {"freight": Decimal(shipment["rate_per_kg"]), "fuel": Decimal(shipment["fuel_per_kg"])}
    lines = []
    for line in invoice["lines"]:
        billed = Decimal(line["amount"])
        if line["code"] in agreed:
            expected = _money(kg * agreed[line["code"]])
            notes = []
            if Decimal(line["kg"]) != kg:
                notes.append(f"billed {line['kg']} kg, corrected weight is {kg} kg")
            if Decimal(line["rate"]) != agreed[line["code"]]:
                notes.append(f"billed rate {line['rate']}, agreed rate {agreed[line['code']]}")
            reason = "; ".join(notes) or "matches the booking"
        else:
            expected = Decimal(shipment["screening_flat"])
            reason = "matches the booking" if billed == expected else "flat fee differs from the booking"
        lines.append(InvoiceLine(line["code"], billed, expected, reason))
    return tuple(lines)


def evaluate(folder: Path | None = None, documents: str = "documents.json") -> list[Case]:
    folder = folder or data_dir()
    playbook = tomllib.loads((folder / "playbook.toml").read_text(encoding="utf-8"))
    shipment = json.loads((folder / "shipment.json").read_text(encoding="utf-8"))
    on_file = json.loads((folder / documents).read_text(encoding="utf-8"))
    events = [json.loads(line) for line in (folder / "events.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    weight = Decimal(shipment["declared_kg"])
    for event in events:
        if event["type"] == "weight_correction":
            weight = Decimal(event["corrected_kg"])
    cases = []
    for event in events:
        known = event["type"] in playbook and event["type"] != "default"
        rule = playbook[event["type"]] if known else playbook["default"]
        filed = tuple(doc for doc in rule["required"] if doc in on_file.get(event["id"], []))
        missing = tuple(doc for doc in rule["required"] if doc not in filed)
        raised = datetime.fromisoformat(event["at"])
        due = (raised + timedelta(hours=rule["respond_within_hours"])).strftime("%Y-%m-%dT%H:%MZ")
        lines: tuple[InvoiceLine, ...] = ()
        if event["type"] == "invoice_mismatch":
            invoice = json.loads((folder / event["invoice"]).read_text(encoding="utf-8"))
            lines = check_invoice(invoice, shipment, weight)
        if not known:
            status = "needs triage"
        elif missing:
            status = "waiting for evidence"
        elif any(line.difference for line in lines):
            status = "ready to dispute"
        else:
            status = "ready to close"
        cases.append(Case(event["id"], event["type"], rule["title"], event["summary"], rule["channel"],
                          rule["owner"], rule["deputy"], tuple(rule["required"]), filed, missing,
                          rule["next_step"], event["at"], due, status, lines))
    return cases
