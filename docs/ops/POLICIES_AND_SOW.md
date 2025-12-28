# Policies & SOW-Lite: RefuelEU SAF OS

## 1. Support Policy (Pilot Phase)

To ensure pilot success, we provide technical and operational support under the following framework.

**Support Hours:** 09:00 – 17:00 GMT, Monday to Friday.  
**Primary Channel:** Email ([Your Email Address]).

| Severity | Definition | Response Time |
| :--- | :--- | :--- |
| **S1: Critical** | System unreachable; cannot generate Audit Packs. | 4 Business Hours |
| **S2: Major** | OCR extraction failure on a primary supplier PDF. | 24 Business Hours |
| **S3: Minor** | UI visual bug; minor documentation clarification. | 48 Business Hours |

**Boundaries:**
- We support the *software* and *extraction logic*.
- We do NOT support your internal Docker host, VPC security groups, or networking issues beyond the system’s reachable state.

---

## 2. Pilot SOW-Lite (Operational Framework)

### Identification of Parties
- **Service Provider:** [Your Name/Company]
- **Client:** [Airlines Operator Name]

### Key Clauses
1. **Scope of Work:** Deployment of RefuelEU SAF OS in Client’s private environment. Ingestion and reconciliation of one reporting period's fuel documents.
2. **Environment:** Client-hosted (Docker Desktop or Private Server). Client maintains 100% control and ownership of all data.
3. **Pilot Fee:** £[Total Fee] inclusive of setup and 3 months of technical discovery.
4. **Acceptance Criteria:** Successful generation of one (1) "Audit Pack" PDF that matches the Client's internal ledger.
5. **Termination:** Either party may terminate with 7 days' written notice.

### Disclaimers (NON-NEGOTIABLE)
- **Not Legal Advice:** Service Provider is not a law firm. RefuelEU SAF OS is a technical reconciliation tool. Compliance, regulatory filing, and data accuracy are the sole responsibility of the Client.
- **Warranties:** Software is provided "As Is" for pilot evaluation. Accuracy of OCR extraction relies on document quality provided by Client.

---

## 3. "Demo Data vs. Real Pilot Data" Explanation

*Use this talk-track with operators:*

> "When you first open your instance, you will see a 'Demo Mode' banner with sample data from London Heathrow. This is to show you the 'Golden State' of a reconciled ledger.  
> 
> For your actual Pilot, we will perform a **Clean Wipe**. This involves zeroing out the database and volumes so you start with an empty ingest queue. You will then upload your own supplier PDFs to build your private, verifiable ledger from scratch."

**Verification Checklist (Operational):**
- [ ] Docker image pulled and running.
- [ ] Database volumes mapped correctly.
- [ ] Admin login successful.
- [ ] [Optional] API health check returning 200 at `/health`.
