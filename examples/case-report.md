# Carrier exception case report

Shipment KF-AIR-0412, Zurich to Chicago, Kestrel Air Cargo (all MODEL).

## EX-1 · Flight delay or rebooking

| | |
|---|---|
| What happened | KESTREL 210 ZRH-ORD delayed 26 hours; the cargo moves to KESTREL 212 the next day |
| Channel | carrier status feed; customer notice by e-mail once confirmed |
| Owner | air export coordinator (deputy: air export desk lead) |
| Missing document | rebooking confirmation from the carrier |
| Next step | get the rebooking confirmation, update the ETA, then send the customer the new flight |
| Due | 2026-12-02T13:30Z (raised 2026-12-02T09:30:00Z) |
| Status | waiting for evidence |

## EX-2 · Chargeable weight corrected at acceptance

| | |
|---|---|
| What happened | Chargeable weight corrected from 412 kg to 438 kg at acceptance |
| Channel | carrier acceptance message; customer confirmation by e-mail |
| Owner | air export coordinator (deputy: pricing analyst) |
| Missing document | re-weigh certificate from the carrier, customer acknowledgement of the new weight |
| Next step | file the re-weigh certificate, re-rate the shipment and get the customer's acknowledgement before invoicing |
| Due | 2026-12-02T19:05Z (raised 2026-12-02T11:05:00Z) |
| Status | waiting for evidence |

## EX-3 · Carrier invoice contradicts the booking

| | |
|---|---|
| What happened | Invoice INV-MODEL-7781 bills 450 kg and a fuel rate of 0.95 |
| Channel | carrier billing portal, as a dispute; never by phone |
| Owner | cost controller (deputy: accounts payable lead) |
| Missing document | re-weigh certificate from the carrier |
| Next step | dispute the contradicting lines in the billing portal and pay only the undisputed lines |
| Due | 2026-12-06T08:00Z (raised 2026-12-04T08:00:00Z) |
| Status | waiting for evidence |
| Invoice line freight | billed 1395.00, expected 1357.80, difference +37.20: billed 450 kg, corrected weight is 438 kg |
| Invoice line fuel | billed 427.50, expected 372.30, difference +55.20: billed 450 kg, corrected weight is 438 kg; billed rate 0.95, agreed rate 0.85 |
| Invoice line screening | billed 45.00, expected 45.00, difference +0.00: matches the booking |
| Disputed total | 92.40 |
