# RefuelEU SAF Compliance OS - Golden Demo Guide

## Overview

This guide provides instructions for running a **repeatable golden demo** showcasing the full compliance workflow:

**Upload → Extract → Validate → Reconcile → Compliance Run → Export**

Two scenarios are included:
- **Scenario A (Happy Path)**: Clean documents → Successful export
- **Scenario B (Blockers)**: Invalid certificate → Export blocked → Fix applied → Successful export

---

## Prerequisites

1. **Python 3.10+** with venv
2. **Backend running** on `http://127.0.0.1:8000`
3. **Frontend running** on `http://localhost:3000` (optional for visual demo)

### Setup Commands

```bash
# Terminal 1 - Backend
cd refueleu_saf_os/backend
source ../.venv/bin/activate
MOCK_AI=1 uvicorn app.main:app --reload --port 8000

# Terminal 2 - Frontend (optional)
cd web
npm run dev

# Terminal 3 - Demo Runner
cd refueleu_saf_os
source .venv/bin/activate
```

---

## Running the Demos

### Scenario A: Happy Path

```bash
python scripts/demo_run.py --scenario a --mock-ai
```

**Expected Output:**
- ✓ Backend healthy
- ✓ Files uploaded (invoice, uplift CSV, SAF certificate)
- ✓ Extractions validated
- ✓ Compliance run completed
- ✓ Export succeeded
- Output saved to `audit_packs/demo_outputs/a_<timestamp>/`

### Scenario B: Blockers → Fix → Success

```bash
python scripts/demo_run.py --scenario b --mock-ai
```

**Expected Output:**
- ✓ Backend healthy
- ✓ Files uploaded (invoice, uplift CSV, INVALID certificate)
- ✓ Extractions validated
- ✓ Compliance run completed
- ⚠ Export BLOCKED (batch ID mismatch)
- ✓ Fix applied (corrected certificate uploaded)
- ✓ Compliance re-run
- ✓ Export succeeded

---

## 5-Minute Talk Track

### 1. The Problem (30 sec)
> "Airlines and fuel suppliers face a compliance nightmare: dozens of PDFs, CSVs, and certificates that must match perfectly for RefuelEU/UK SAF audits. Today, this is manual Excel work taking weeks."

### 2. Document Ingestion (60 sec)
> "Watch me upload three documents: an invoice, a delivery record, and a sustainability certificate."
- Go to `/app/documents`
- Upload files (or reference demo runner output)
- Show extracted fields with confidence scores

### 3. Proof Graph / Evidence Links (60 sec)
> "Every number links back to its source. The batch ID from the certificate matches the delivery record. This is your audit trail."
- Show document detail view
- Highlight evidence spans

### 4. Compliance Run (60 sec)
> "One click runs all checks: SAF volumes, GHG thresholds, certificate validity."
- Go to `/app/runs`
- Show checks with Pass/Warn/Fail indicators

### 5. Blockers & Export (60 sec)
> "If something's wrong, export is blocked with clear instructions."
- Demonstrate Scenario B blockers
> "Fix the issue, re-run, and export a complete audit pack PDF with evidence index."
- Show successful export

### 6. Close (30 sec)
> "From weeks of manual work to minutes. Would you like to pilot this for your next reporting period?"

---

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `MOCK_AI` | Use deterministic mock extraction | `0` |
| `CORS_ORIGINS` | Additional allowed CORS origins (comma-sep) | localhost only |
| `DATABASE_URL` | Production database | SQLite for dev |

---

## API Endpoints Used

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/health` | Connection check |
| POST | `/api/v1/docs/upload` | Upload document |
| GET | `/api/v1/docs/` | List documents |
| POST | `/api/v1/docs/{id}/validate` | Validate extraction |
| POST | `/api/v1/compliance/runs` | Trigger compliance run |
| GET | `/api/v1/compliance/runs/{period_id}` | Get run result |
| POST | `/api/v1/export/audit-pack` | Generate audit pack |

---

## Troubleshooting

**"Failed to fetch" in frontend**
- Ensure backend is running on 8000
- Check CORS is enabled

**"No API Key" warnings**
- Normal in MOCK_AI mode
- Set `OPENAI_API_KEY` for real extraction

**Export always blocked**
- Check compliance run status
- Ensure all documents are validated
