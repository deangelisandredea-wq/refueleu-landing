# Day-1 Runbook: RefuelEU SAF OS

This is your exact daily operations guide. Follow the quotas and use the scripts below to secure your first discovery pilots.

## 1. Daily Quotas
| Activity | Daily Target | Why? |
| :--- | :--- | :--- |
| **New Research** | 10 Leads | Prioritize EU/UK cargo operators with 5–50 aircraft. |
| **LinkedIn Connections** | 10 Requests | Use the "Lineage Hook" connect note. |
| **Email Outreach** | 10 Initial Emails | Focus on the "Admin Burden" hook. |
| **Follow-ups** | 10+ | Reach out to Day 3 / Day 7 leads in the sequence. |
| **Discovery Calls** | Goal: 2/Week | Aim for 15-minute qualification chats. |

---

## 2. Day-1 Setup Checklist
- [ ] **Stack Live**: Verify `localhost:3000/app` is running and Scenario A loads.
- [ ] **Demo Mode**: Ensure "Demo Mode" banner is visible when sample data is loaded.
- [ ] **Domain**: Professional email (e.g., [yourname]@[domain].com) and simple landing page live.
- [ ] **Lead List**: Top 20 targets identified with researched "hooks" (e.g., recent hub expansion).

---

## 3. Targeted Outreach Scripts

### LinkedIn Connect Note
"Hi [Name], I’m working with cargo operators on automating the SAF compliance document trail. Noticed [Company] is scaling hub operations—would love to connect."

### Initial Email: The Admin Burden
**Subject**: [Company] SAF audit prep: Physical document trails
"Hi [Name], 

Looking at [Company]’s 2024 operations—are you still using spreadsheets to reconcile physical delivery notes for your SAF reporting? 

We built RefuelEU SAF OS, a Docker-deployable system that automates the link from Ingest (Documents) to Reconcile (Deliveries). It identifies potential volume mismatches and generates an audit-ready Export.

Any interest in a 90-second speed demo this week?"

---

## 4. Reply Handling (Decision Tree)

| If Lead Says... | You Say... | Goal |
| :--- | :--- | :--- |
| **"How does it work?"** | "It automates the Ingest -> Reconcile -> Export flow locally in your VPC. Open to a 90-sec demo?" | Book Demo |
| **"Is it secure?"** | "Yes. It's a Docker OS. Your documents never leave your firewall. We have zero host access." | Build Trust |
| **"We use SAP/ERP"** | "ERPs handle finances; we handle physical physical document lineage (Delivery Notes) which ERPs lack." | Handle Objection |
| **"Send more info"** | Send the [Pilot Offer One-Pager](../pilot/PILOT_OFFER_ONE_PAGER.md) and ask for a 5-min chat. | Progress Lead |

---

## 5. The 90-Second Speed Demo
1. **Ingest (Documents)**: "Here is the inbox. Our OS has already mapped these PDFs to physical volumes."
2. **Reconcile (Deliveries)**: "The system matches physical volume to your financial ledger. Mismatches are flagged instantly."
3. **Run (Runs)**: "We trigger a compliance check. The logic verifies SAF share and certification validity."
4. **Export (Export)**: "One click to generate the Audit Pack. This is the single PDF your auditor needs."

---
**Disclaimer**: Conservative claims are core to our brand. Avoid "Guaranteed compliance" or "100% savings." Use "Audit-ready trails" and "Significant reduction in manual reconciliation time."
