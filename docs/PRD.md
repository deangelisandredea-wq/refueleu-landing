# Product Requirements Document (PRD)
## RefuelEU SAF Compliance OS

### 1. Overview
The RefuelEU SAF Compliance OS is a system designed to streamline the compliance reporting process for aviation fuel suppliers under the ReFuelEU Aviation initiative. It automates the ingestion, extraction, reconciliation, and validation of fuel delivery evidence, culminating in an audit-ready compliance pack.

### 2. User Roles
- **Admin**: Configuration (org settings, thresholds), User management.
- **Analyst**: Core operator. Uploads docs, reviews extractions, resolves exceptions, runs compliance checks.
- **Auditor**: Read-only access to verify compliance runs and evidence lineage.
- **Viewer**: Dashboard access only.

### 3. Functional Requirements

#### 3.1 Document Ingestion
- **FR-1.1**: Users can upload PDF and CSV files via the UI.
- **FR-1.2**: System must deduplicate files based on SHA-256 hash.
- **FR-1.3**: Files are stored in object storage; metadata is stored in Postgres.
- **FR-1.4**: Users must associate uploads with an Airport, Supplier, and Reporting Period.

#### 3.2 Extraction & Validation (AI)
- **FR-2.1**: System attempts to classify document type (Invoice, Delivery Note, Cert, Statement).
- **FR-2.2**: System extracts key fields (Dates, Volumes, Parties, Batch IDs) with evidence spans (page coordinates).
- **FR-2.3**: Low confidence extractions are flagged for human review.
- **FR-2.4**: Built-in validation rules checks for internal inconsistencies (e.g., date formats, total mismatch).

#### 3.3 Reconciliation
- **FR-3.1**: System matches related documents (Invoice + Delivery Note + Cert) to form a normalized "Fuel Delivery" record.
- **FR-3.2**: Ambiguous matches or missing supporting docs genearte "Exception Tickets".
- **FR-3.3**: Users can manually resolve exceptions (link docs, confirm matches).

#### 3.4 Compliance Engine
- **FR-4.1**: Users can trigger a "Compliance Run" for a Reporting Period.
- **FR-4.2**: Engine calculates total Fuel, SAF, and Synthetic volumes and shares.
- **FR-4.3**: Engine executes mandatory checks (C1-C7):
    - **C1 Lineage**: All metrics must have evidence.
    - **C2 Missing Certs**: SAF claimed without cert.
    - **C3 Expiry**: Cert expired relative to delivery.
    - **C4 Mismatch**: Volume inconsistencies.
    - **C5 Unknown Data**: Missing counterparties.
    - **C6 Mandate**: Check against minimum share targets (e.g. 2% SAF in 2025).
    - **C7 Anti-Tankering**: Uplift anomaly flags.

#### 3.5 Export & Audit
- **FR-5.1**: Generate "Audit Pack": PDF Report + CSV Tables + Evidence Index.
- **FR-5.2**: **Export Block**: Export is disabled if C1 (Lineage) fails or QAAgent rejects.
- **FR-5.3**: Immutable Audit Log for all state changes (approvals, edits, exports).

### 4. User Interface (Screens)

#### S1 - Upload & Setup
- **Elements**: File dropzone, Selectors for Airport/Supplier/Period, Progress bar.
- **Status List**: Showing "Ingesting...", "Duplicate detected", "Ready".

#### S2 - Documents
- **Table**: Filename, Type, Date, Parties, Status (Proposed/Val/Rejected), Confidence Score.
- **Detail View**: Split screen. Original PDF on left; Extracted fields form on right. "Approve" / "Reject" buttons. Evidence highlights on PDF.

#### S3 - Deliveries
- **Table**: Delivery ID, Date, Fuel Type, Vol Total, Vol SAF, Status.
- **Row Expansion**: Shows linked Source Docs (Invoice ID, Note ID, Cert ID).

#### S4 - Exceptions
- **Kanban/List**: "Missing Cert", "Volume Mismatch", "Ambiguous Match".
- **Actions**: "Assign", "Resolve" (with comment/action), "Dismiss".

#### S5 - Compliance Dashboard
- **Header**: Reporting Period Status (Pass/At-Risk/Fail).
- **Metrics**: Total Vol, SAF Vol (%), Synthetic Vol (%).
- **Checks List**: Rows for C1-C7 with status icons and links to violating Deliveries.
- **Action**: "Run Compliance Check".

#### S6 - Export
- **View**: Run Summary.
- **Action**: "Generate Audit Pack".
- **Result**: Download links for PDF bundle, Evidence CSV.
- **State**: "Locked" after final export.

### 5. Technical Constraints
- **Source of Truth**: Postgres Database.
- **AI Role**: Proposal only. Humans must approve or implicit high-confidence thresholds apply.
- **Lineage**: Every reported number must point to a specific row/field in a specific document.
