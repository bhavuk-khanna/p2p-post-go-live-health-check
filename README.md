



# Post-Go-Live P2P Health-Check & Pre-Upload Invoice Validator

### 📌 Executive Overview
Sixty days after deploying cloud Purchase-to-Pay (P2P) automation integrated with Oracle NetSuite, an illustrative mid-market SaaS company processing 1,500 monthly invoices faced a 16.7% exception rate (250 stalled bills/month) consuming 109.2 hours of manual AP rework. Diagnostic analysis revealed that this backlog was driven not by optical character recognition (OCR) capture failures, but by upstream receiving delays, vendor master sync collisions (`BDC_4000`), closed-period posting traps, and CSV/cXML formatting rejections. By deploying a zero-dependency pre-upload Python validation gate paired with a 90-day phased stabilization roadmap and named ownership SLAs, this project eliminates 172 monthly exceptions (-68.8%), elevates the First-Pass Match proxy from 83.3% to 94.8%, and reclaims 74.0 staff hours per month ($35,520 annually in redeployed AP capacity).

---

### 🎥 Executive Walkthrough
▶️ **[Watch the 4-minute executive QBR & live validator demo](https://www.loom.com/share/your-video-id)**  
*(A 4-minute client-style briefing for a VP of Finance and ERP Administrator covering root-cause diagnosis, live terminal validation across 15 synthetic invoices, and the 90-day stabilization roadmap.)*

---

### 📊 90-Day KPI Optimization Scorecard

| Performance Metric | Day-60 Baseline | 90-Day Target | Net Impact | Industry Benchmark / Governance Target |
| :--- | :---: | :---: | :---: | :--- |
| **Monthly Exception Tickets** | 250 tickets | **78 tickets** | **-68.8% (-172)** | Sits below Ardent 2025 avg (14.0%) |
| **Exception Rate** | 16.7% | **5.2%** | **-11.5 pts** | Outperforms Best-in-Class (9.0%) |
| **First-Pass Match (FPM) Proxy** | 83.3% | **94.8%** | **+11.5 pts** | Exceeds SoftCo/QX target of 90%+ |
| **Monthly AP Rework Time** | 109.2 hrs/mo | **35.2 hrs/mo** | **-74.0 hrs/mo** | 888 productive staff hours saved annually |
| **Reclaimed Labor Value** | \$0 / yr | **\$35,520 / yr** | **+\$2,960 / mo** | Valued at \$40/hr fully loaded AP rate |
| **PO Invoice Cycle Time** | >10 days | **<5 days** | **>50% faster** | Captures 2/10 Net 30 early discounts |
| **Unrecorded Cutoff Risk (GRNI)** | \$127.5k–\$212.5k | **Pre-close tie-out** | **Audit-proofed** | Clears aged Goods Received Not Invoiced |

---

### ⚡ Quick-Run Validation Command

Run the standalone, zero-dependency Python linter against the 15-row synthetic test batch in under one second:

```bash
python validator/validate_invoices.py validator/sample_invoices_15rows.csv
```

> **Expected Execution Output:** Scans 15 lines, passes 6 clean rows (including multi-line invoice `INV-2026-1001`), and quarantines 9 invalid rows across 13 rule hits—blocking Coupa UOM decimal errors, 40-character string limits, duplicate invoices, currency mismatches, NetSuite closed-period dates, and BILL `BDC_4000` duplicate vendor IDs.

---

### 🛡️ Synthetic Data & Portfolio Disclosure
*All company names, vendor records, invoice numbers, amounts, and ticket metrics in this repository are entirely synthetic and created for illustrative consulting demonstration.*
```
