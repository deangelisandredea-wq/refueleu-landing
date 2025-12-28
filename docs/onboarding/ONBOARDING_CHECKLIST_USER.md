# Pilot Onboarding Checklist (For the Client)

*Send this to the Client's Compliance Lead and IT Lead once the SOW is signed.*

## Phase 1: Preparation (Day 1-2)
- [ ] **Data Access**: Secure a 'Test Batch' of sample PDFs (min 5 Invoices, 5 Delivery Notes, 2 SAF Certificates).
- [ ] **Infrastructure**: Confirm Docker availability (Server or Managed VPC instance).
- [ ] **Point of Contact**: Assign a Technical Lead for environment setup and a Compliance Lead for verification.

## Phase 2: Deployment (Day 3-5)
- [ ] **Docker Pull**: `docker pull [Image-URL]` (We provide credentials).
- [ ] **Volume Mapping**: Ensure the `uploads/` and `audit_packs/` directories are mapped to persistent storage.
- [ ] **Health Check**: Verify access to `http://[host]:3000/app` and `http://[host]:8000/health`.

## Phase 3: Initial Verification (Day 6-10)
- [ ] **Clean Wipe**: Run the `reset_db` script to clear any demo data.
- [ ] **First Ingest**: Upload the sample 'Test Batch' documents.
- [ ] **Extraction Audit**: Review the extracted fields in `/app/documents` for accuracy against the physical PDF.
- [ ] **The "Golden Logic" Check**: Run a compliance check on the test data and verify the ledger reconciliation in `/app/deliveries`.

## Phase 4: Final Acceptance (Day 11-14)
- [ ] **Audit Pack Export**: Generate the final PDF Audit Pack for the test period.
- [ ] **Compliance Sign-off**: Compliance Lead verifies that the Audit Pack contains the required document lineage.
- [ ] **Pilot Start**: Begin real-time document ingestion for the current reporting quarter.

---

## 🛠 Required Environment Specs
- **OS**: Linux (Ubuntu 22.04 recommended) or Windows/Mac with Docker Desktop.
- **Resources**: Min 4GB RAM, 2 CPUs.
- **Port Access**: 3000 (Internal UI), 8000 (Internal API). *External access via VPN or Proxy highly recommended.*
