"""Each exception gets its channel, owner, missing document and next step; the invoice check is exact."""

from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from carrier_exceptions.cli import main
from carrier_exceptions.engine import data_dir, evaluate
from carrier_exceptions.report import render_text


class OpenCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cases = {case.case_id: case for case in evaluate()}

    def test_the_flight_change_waits_for_the_rebooking_confirmation(self) -> None:
        case = self.cases["EX-1"]
        self.assertEqual(case.owner, "air export coordinator")
        self.assertIn("carrier status feed", case.channel)
        self.assertEqual(case.missing, ("rebooking confirmation from the carrier",))
        self.assertEqual(case.status, "waiting for evidence")
        self.assertEqual(case.due_at, "2026-12-02T13:30Z")

    def test_the_weight_correction_waits_for_the_certificate_and_the_customer(self) -> None:
        case = self.cases["EX-2"]
        self.assertEqual(case.deputy, "pricing analyst")
        self.assertEqual(case.missing, ("re-weigh certificate from the carrier", "customer acknowledgement of the new weight"))
        self.assertIn("before invoicing", case.next_step)

    def test_the_invoice_check_finds_the_two_contradicting_lines(self) -> None:
        case = self.cases["EX-3"]
        lines = {line.code: line for line in case.lines}
        self.assertEqual(lines["freight"].difference, Decimal("37.20"))
        self.assertEqual(lines["fuel"].difference, Decimal("55.20"))
        self.assertEqual(lines["screening"].difference, Decimal("0.00"))
        self.assertEqual(case.disputed, Decimal("92.40"))
        self.assertIn("never by phone", case.channel)
        self.assertEqual(case.missing, ("re-weigh certificate from the carrier",))

    def test_every_case_has_an_owner_a_deputy_and_a_deadline(self) -> None:
        for case in self.cases.values():
            with self.subTest(case=case.case_id):
                self.assertTrue(case.owner and case.deputy and case.next_step)
                self.assertGreater(case.due_at, case.raised_at[:16])


class EvidenceOnFile(unittest.TestCase):
    def test_cases_move_on_once_every_document_is_on_file(self) -> None:
        cases = {case.case_id: case for case in evaluate(documents="documents-complete.json")}
        self.assertEqual({c.case_id: c.missing for c in cases.values()}, {"EX-1": (), "EX-2": (), "EX-3": ()})
        self.assertEqual(cases["EX-1"].status, "ready to close")
        self.assertEqual(cases["EX-2"].status, "ready to close")
        self.assertEqual(cases["EX-3"].status, "ready to dispute")


class Robustness(unittest.TestCase):
    def test_the_run_is_repeatable(self) -> None:
        self.assertEqual(render_text(evaluate()), render_text(evaluate()))

    def test_an_unknown_exception_goes_to_the_desk_for_triage(self) -> None:
        folder = Path(tempfile.mkdtemp()) / "data"
        shutil.copytree(data_dir(), folder)
        with (folder / "events.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(json.dumps({"id": "EX-4", "type": "uld_damaged", "at": "2026-12-02T12:00:00Z",
                                     "summary": "Pallet damaged at the hub"}) + "\n")
        case = {c.case_id: c for c in evaluate(folder)}["EX-4"]
        self.assertEqual((case.status, case.owner), ("needs triage", "air export desk lead"))

    def test_the_command_line_writes_the_markdown_report(self) -> None:
        out = Path(tempfile.mkdtemp()) / "report.md"
        self.assertEqual(main(["--markdown", str(out)]), 0)
        self.assertIn("## EX-3 · Carrier invoice contradicts the booking", out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
