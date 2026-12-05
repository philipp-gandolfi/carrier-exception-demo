# Carrier Exception Demo

[![tests](https://github.com/philipp-gandolfi/carrier-exception-demo/actions/workflows/tests.yml/badge.svg)](https://github.com/philipp-gandolfi/carrier-exception-demo/actions/workflows/tests.yml)

**Shows, for three everyday air-freight exceptions, which channel to use, who owns the case, which document is missing and what happens next.**

Status: `alpha` · Apache 2.0 · Python 3.11 or later · standard library only

## Try it in five minutes

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/philipp-gandolfi/carrier-exception-demo?quickstart=1)

**No install:** open a codespace, wait until the terminal is ready (about two minutes), then run `carrier-exceptions`. A codespace runs on the free monthly hours of your own GitHub account.

```sh
git clone https://github.com/philipp-gandolfi/carrier-exception-demo
cd carrier-exception-demo
uv run carrier-exceptions                  # the cases as they stand
uv run carrier-exceptions --all-evidence   # every document on file
```

With pip: `python3 -m venv .venv && . .venv/bin/activate`, then `pip install .` and `carrier-exceptions`. If you only want to look: [case report](examples/case-report.md) · [with every document on file](examples/case-report-all-evidence.md).

## What you will see

One of the three cases:

```
EX-3 · Carrier invoice contradicts the booking
  What happened:           Invoice INV-MODEL-7781 bills 450 kg and a fuel rate of 0.95
  Channel:                 carrier billing portal, as a dispute; never by phone
  Owner:                   cost controller (deputy: accounts payable lead)
  Missing document:        re-weigh certificate from the carrier
  Next step:               dispute the contradicting lines in the billing portal and pay only the undisputed lines
  Due:                     2026-12-06T08:00Z (raised 2026-12-04T08:00:00Z)
  Status:                  waiting for evidence
  Invoice line freight:    billed 1395.00, expected 1357.80, difference +37.20: billed 450 kg, corrected weight is 438 kg
  Invoice line fuel:       billed 427.50, expected 372.30, difference +55.20: billed 450 kg, corrected weight is 438 kg; billed rate 0.95, agreed rate 0.85
  Invoice line screening:  billed 45.00, expected 45.00, difference +0.00: matches the booking
  Disputed total:          92.40
```

## The problem

Air freight changes after booking. Flights slip, the airline re-weighs the cargo at acceptance, and the invoice arrives with numbers nobody booked. Each of these lands in a different inbox. Without a playbook, the case waits until someone notices, the customer hears about it last, and the invoice gets paid as billed.

## The playbook

[`playbook.toml`](src/carrier_exceptions/data/playbook.toml) gives every exception type one channel, an owner with a deputy, the documents that must be on file, the next step and a time to respond:

| Exception | Channel | Owner (deputy) | Documents before the case closes | Respond within |
|---|---|---|---|---|
| Flight delay or rebooking | Carrier status feed; customer notice by e-mail once confirmed | Air export coordinator (desk lead) | Rebooking confirmation, updated ETA | 4 hours |
| Weight corrected at acceptance | Carrier acceptance message; customer confirmation by e-mail | Air export coordinator (pricing analyst) | Re-weigh certificate, customer acknowledgement | 8 hours |
| Invoice contradicts the booking | Carrier billing portal, as a dispute; never by phone | Cost controller (accounts payable lead) | Rate agreement, re-weigh certificate, invoice copy | 48 hours |
| Anything else | Operations desk inbox | Desk lead (coordinator) | Classification by the desk | 2 hours |

The invoice check compares every line with the booked rates and the corrected chargeable weight, so the dispute names exact amounts. A case closes only when its documents are on file; an unknown exception goes to the desk for triage instead of disappearing.

## Run the tests

```sh
uv run python -m unittest -v
```

Eight tests: each exception gets its channel, owner, missing document and deadline; the invoice check finds the two contradicting lines to the cent; cases move on once their documents are on file; an unknown exception goes to triage; the run is repeatable; and the command line writes the report. GitHub Actions runs them on Python 3.11, 3.12 and 3.13.

## Status: alpha

Tested end to end on model data. Limits: one shipment, three exception types, model amounts in USD, no connection to a carrier or forwarding system. The playbook is an example to adapt, not a recommendation for any company.

## How this was built

Philipp Gandolfi wrote the playbook from more than ten years in international freight forwarding, where a slipped flight, a re-weighed pallet and a wrong invoice are ordinary days. The code was implemented with Claude and accepted against its eight tests.

## License

Apache 2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE). Kinward Freight and Kestrel Air Cargo are fictional; Zurich and Chicago are real airports used for a fictional route.

## Contact

Philipp Gandolfi · [philipp.gandolfi@gmail.com](mailto:philipp.gandolfi@gmail.com) · [LinkedIn](https://www.linkedin.com/in/grinderxxi)
