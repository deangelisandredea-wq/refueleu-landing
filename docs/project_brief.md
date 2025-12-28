# RefuelEU SAF Compliance OS - Project Brief

## Project Brief
**Product:** RefuelEU SAF Compliance OS (EU-first)
**Goal:** An evidence vault + reconciliation + rules engine that converts SAF-related documents into audit-ready ReFuelEU compliance packs.
**Primary Buyer:** Aviation fuel suppliers / fuel service providers.

## Core Outcomes
1. Reduce time to produce audit-ready compliance evidence.
2. Eliminate "missing evidence" failures (lineage enforcement).
3. Continuous monitoring (exceptions, expiring certs).

**Non-negotiable:** Database is source of truth. AI agents only propose structured facts; system validates.

## MVP Scope
- **Ingestion:** Upload PDFs/CSVs, Dedup, Object Storage + Metadata.
- **Extraction:** AI extraction (Intake, FieldExtractor, Validator), Confidence scoring, Review Queue.
- **Reconciliation:** Match Invoice/Note/Cert -> Normalized "Fuel Delivery".
- **Compliance:** Compute shares, Run rules (C1-C7), Generate checks.
- **Export:** Audit pack (PDF + CSV + Evidence Index), Immutable logs.

## Tech Stack
- **Web:** Next.js
- **API:** FastAPI (Python)
- **Worker:** Python (Celery/Temporal-style)
- **DB:** Postgres
- **Storage:** S3-compatible
- **Auth:** Clerk/Auth0
- **PDF:** Server-side renderer

## Screens
1. **S1 Upload & Setup:** Upload, assign metadata.
2. **S2 Documents:** List, Status, Extraction Review.
3. **S3 Deliveries:** Normalized table, lineage links.
4. **S4 Exceptions:** Ticket management.
5. **S5 Compliance Dashboard:** Summary, Checks.
6. **S6 Export:** Generate/Download Audit Pack.

## Data Model (Entities)
- Org, AppUser
- UnionAirport
- Counterparty
- Doc, DocExtraction
- FuelDelivery
- SafCertificate
- ReportingPeriod, ComplianceRun, ComplianceCheck
- ExceptionTicket, AuditLog

## Rules & Checks
- **C1 Lineage Completeness (Blocker)**
- **C2 Missing Certificate (Fail)**
- **C3 Expired Certificate (Fail/Warn)**
- **C4 Volume Mismatches (Warn/Fail)**
- **C5 Unknown Counterparty/Airport (Warn)**
- **C6 Share Thresholds (Pass/Warn/Fail)**
- **C7 Anti-tankering (Warn)**

## Agents
- **A) IntakeClassifier:** Type detection.
- **B) FieldExtractor:** Field parsing + evidence spans.
- **C) Validator:** Consistency checks.
- **D) Reconciler:** Cross-doc matching.
- **E) ComplianceCalculator:** Totals & Checks.
- **F) ReportWriter:** Audit pack generation.
- **G) QAAgent:** Export gatekeeper.
