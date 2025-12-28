# Support & Boundaries: RefuelEU SAF OS

This document defines the service framework, support levels, and operational boundaries for RefuelEU SAF OS Pilots.

## 1. Support SLA (Pilot Phase)
We provide technical assistance for the OS and its core reconciliation logic.

**Hours**: 09:00 – 17:00 GMT, Monday to Friday.  
**Response Tiers**:

| Severity | Definition | Response Time |
| :--- | :--- | :--- |
| **S1: Critical** | System unreachable; cannot generate Audit Packs. | 4 Business Hours |
| **S2: Major** | Extraction failure on a primary supplier document format. | 24 Business Hours |
| **S3: Minor** | UI visual issues or documentation clarifications. | 48 Business Hours |

---

## 2. Operational Exclusions
The following areas are strictly outside the scope of RefuelEU SAF OS support:
- **Client Infrastructure**: We do not support your internal Docker host, VPC security, or networking configuration.
- **Data Accuracy**: The Client is responsible for the integrity of the source documents uploaded to the system.
- **Regulatory Filing**: We provide the *evidence* required for compliance; we do not perform the *filing* with regulators on behalf of the client.
- **Legal Advice**: RefuelEU SAF OS is a technical tool. It does not constituent legal, tax, or regulatory advice.

---

## 3. Risk & Privacy Policy
- **Data Sovereignty**: The system is designed for private deployment. At no point does the Service Provider have access to your uploaded fuel documents or operational data.
- **Hardware Keys**: You maintain 100% control of the environment and database volumes.
- **Liability**: The system is provided for technical reconciliation. Final responsibility for mandate compliance rests solely with the aircraft operator.

---

## 4. 30-Day Launch Budget (Fixed-Fee Awareness)
*For internal use during the 30-day sprint:*
- **Infrastructure**: Low-cost Docker hosting or local server.
- **Compliance Tooling**: Limited to RefuelEU SAF OS core dependencies.
- **Outreach**: Minimal spend on LinkedIn/Email tools to maintain focus on high-intent lead research.

---
**Golden Rule**: If an auditor flags a discrepancy, our support focuses on the *traceability* of the record in the OS, not the *validity* of the physical fuel delivery.
