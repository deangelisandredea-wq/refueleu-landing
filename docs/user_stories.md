# User Stories & Acceptance Criteria

## Epics

### Epic 1: Ingestion & Extraction
**US-1.1**: As an Analyst, I want to upload a batch of PDF documents so that I can begin the compliance process.
- **AC-1**: Drag-and-drop support for multiple files.
- **AC-2**: User must select Period, Airport, and Supplier before confirming upload.
- **AC-3**: Files are successfully stored in object storage.
- **AC-4**: Duplicate files (by hash) are rejected or highlighted.

**US-1.2**: As an Analyst, I want the system to automatically identify document types and extract key fields so that I avoid manual data entry.
- **AC-1**: Classification Agent correctly identifies Invoice, Delivery Note, Cert.
- **AC-2**: Extraction Agent populates Date, Vol, Batch ID.
- **AC-3**: Confidence scores are assigned. High confidence -> Auto-approved (configurable). Low confidence -> Review Queue.

**US-1.3**: As an Analyst, I want to review low-confidence extractions so that the data is accurate.
- **AC-1**: UI shows original doc vs extracted fields.
- **AC-2**: User can correct values and "Approve".

### Epic 2: Reconciliation
**US-2.1**: As an Analyst, I want the system to group related documents into a single "Fuel Delivery" event so that I have a normalized record.
- **AC-1**: Reconciler Agent matches Invoice, Note, and Cert based on Dates/Refs/Volumes.
- **AC-2**: Proposed Delivery created with link to source docs.

**US-2.2**: As an Analyst, I want to be notified of missing certificates or mismatches so I can fix them.
- **AC-1**: Exception Ticket generated for "Delivery missing Cert".
- **AC-2**: Exception Ticket generated for "Volume Mismatch > 1%".

### Epic 3: Compliance & Rules
**US-3.1**: As an Analyst, I want to run a compliance check for a period so that I know if we are meeting the mandate.
- **AC-1**: "Run" button triggers calculation.
- **AC-2**: SAF % and Synthetic % calculated correctly.
- **AC-3**: Checks C1-C7 executed.

**US-3.2**: As an Auditor, I want to verify the lineage of a reported SAF volume.
- **AC-1**: Compliance Report lists specific Delivery IDs for the volume.
- **AC-2**: Clicking Delivery ID shows the source PDF and the specific extracted field.

### Epic 4: Export
**US-4.1**: As an Admin, I want to export an audit-ready pack so that I can submit to the regulator.
- **AC-1**: Export is BLOCKED if C1 (Lineage) fails.
- **AC-2**: Output includes a professional PDF summary.
- **AC-3**: Output includes an Evidence Index CSV linking every number to a document.
- **AC-4**: Run is "Locked" after export to prevent tampering.
