# Architecture (MVP)

Flow: **Upload → Extract → Review → Calculate → Gap check → Passport**

1. Factory manager uploads documents (bill, receipt, invoice, certificate).
2. File is hashed (SHA-256) and stored; a background job extracts structured fields with confidence scores.
3. Manager confirms/edits low-confidence values.
4. Carbon engine computes CO2e (activity × emission factor) per GHG Protocol scope.
5. Gap engine evaluates rules in `/rules` and produces a readiness score.
6. Passport service emits a DPP (JSON-LD) + QR linking to a public passport page.
7. Every verified record is appended to a hash-chained audit ledger.

## MVP demo scenario
A German buyer gives a Sri Lankan Tier-1 supplier 48 hours to provide Scope 2 emissions and
recycled-fabric certificates. The manager uploads CEB bills + fabric invoices + GRS cert and
exports a DPP before end of shift.
