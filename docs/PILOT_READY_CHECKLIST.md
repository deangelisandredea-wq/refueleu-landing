# Pilot-Ready Checklist

Use this checklist to verify that the RefuelEU SAF OS is fully prepared for a pilot engagement.

## 1. Local Verification (Docker Compose)
- [ ] **Stack Up**: `docker compose up --build` runs without errors.
- [ ] **Persistence**: Database state survives a `docker compose stop && docker compose start`.
- [ ] **Volumes**: `uploads/` and `audit_packs/` are correctly mapped to the host.
- [ ] **Happy Path**: Scenario A passes when run within the Docker environment.

## 2. Staging Verification (Fly.io + Vercel)
- [ ] **Backend Healthy**: `https://api.staging.yourdomain.com/health` returns `status: ok`.
- [ ] **Frontend Live**: `https://refueleu-saf.vercel.app/app` shows a green "Live Mode" dot.
- [ ] **Security**: API endpoints return `403 Forbidden` if `X-API-Key` is missing or invalid.
- [ ] **Persistence**: Database data persists after a Fly.io machine restart (Volume check).

## 3. Product Features
- [ ] **Document Upload**: Multi-file upload (PDF/CSV) works.
- [ ] **Validation**: Extraction status updates to `VALIDATED` on click.
- [ ] **QA Guardrails**: Export is correctly blocked if a SAF certificate is missing/unvalidated.
- [ ] **Audit Pack**: Generated PDF contains the serialized evidence index.

## 4. Sales & Onboarding Assets
- [ ] **One-Pager**: Done and tailored to the target segment.
- [ ] **Statement of Work (SOW)**: Template ready with clear timeline and deliverables.
- [ ] **Security Pack**: Overview, Privacy Notice, and DPA template complete.
- [ ] **Onboarding Steps**: Step-by-step guide for the customer IT/Ops teams.

## 5. Definition of Done (DoD)
- [ ] All code changes merged to `main`.
- [ ] Staging URL is shared with the customer.
- [ ] No critical "High" priority bugs remain in the active task list.
