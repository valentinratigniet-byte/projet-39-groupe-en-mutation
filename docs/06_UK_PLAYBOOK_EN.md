# 06. UK month-end playbook and executive summary (English)

## Executive summary (for the group CFO)

**Situation.** Démo Freight Ltd (acquired 1 October 2026) reports in GBP on a UK chart of accounts. At the same time,
the three French entities must issue e-invoices through an approved platform and send e-reporting data.

**What November showed.**
- The UK trial balance converts cleanly. Under IAS 21 the translation difference is a **EUR 26,219.87 gain**, booked in
  equity. It is fully explained: EUR 25,968.62 comes from net assets at acquisition and EUR 251.26 from the
  October-November results, all at ECB rates.
- One new UK account (7505, GBP 1,240) has no group mapping yet. It sits in a suspense account until a decision is made.
- Intercompany balances do not match by EUR 12,706.51. The difference is fully explained:
  - one UK invoice dated 30 November reached Démo Logistique after month-end;
  - a EUR-denominated payable in the UK books was kept at the budget rate (0.85) instead of the closing rate.
- In France, 80% of domestic B2B invoices (198 of 248) still left by PDF or paper.
- 18 of 273 invoices miss a mandatory field (customer SIREN, VAT number, operation category, VAT-on-debits option,
  delivery address).

**Decisions requested.**
1. Approve the mapping table owner (group FP&A) and the EUR 1 intercompany tolerance.
2. Approve the three e-invoicing waves (Démo Services in February, then Démo Logistique and Démo Distribution in March).
3. Ask the UK team to revalue foreign-currency balances at the closing rate from the December close.

## UK month-end playbook (for the Démo Freight Ltd finance team)

### 1. Timetable

| Day | Task |
|---|---|
| Last working day | Raise all intercompany invoices. Send copies the same day to the receiving entity. |
| D+1, 10:00 | Revalue every EUR balance at the ECB closing rate (see § 2). Post the FX difference. |
| D+1, 17:00 | Upload the trial balance (CSV: `nominal_code, name, debit_gbp, credit_gbp`) to the closing folder. |
| D+2 | Answer group FP&A questions on mapping or intercompany differences. |

### 2. Foreign-currency balances

- Use the **ECB reference rate** for the last day of the month. If there is no rate that day, use the last rate published.
- Amounts owed to or by French group companies are in EUR. Revalue them at that rate every month.
- Do **not** keep the budget rate. In November, the management fee payable stayed at GBP 4,250.00 instead of
  GBP 4,174.50. That created a EUR 90.43 intercompany difference.

### 3. New nominal codes

Before you post to a new nominal code, email group FP&A with:
- the code;
- its name;
- an example of a transaction.

FP&A adds it to the mapping table within one working day. Until then, the code goes to the group suspense account and
blocks sign-off. In November this happened with 7505 *Software subscriptions*.

### 4. Intercompany cut-off

- An invoice to Démo Logistique dated in month M must reach Démo Logistique by D+1 of month M+1.
- If it arrives later, Démo Logistique accrues it, and you will see it flagged as a cut-off item (control C3) rather
  than an unexplained difference.
- The French entities now report these invoices to the French tax authority (e-reporting). The amounts on your invoice
  must therefore match exactly what you post.

### 5. What you do not need to change

Your accounting software, your UK VAT returns and your payroll stay as they are. The group works from your trial
balance and the mapping table.
