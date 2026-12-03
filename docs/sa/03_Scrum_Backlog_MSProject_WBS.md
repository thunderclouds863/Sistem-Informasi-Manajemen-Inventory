# System Analyst Artifact 03 — Scrum Backlog & MS Project WBS
**Project:** PT Tarindo Inventory System — Performance & Scalability Audit (Sprint 15)

---

## 1. Agile Scrum — User Stories & Acceptance Criteria

### `INV-101` — Authenticated Dashboard & Order List Performance Audit (5 Story Points)
> **As a** Warehouse Operations Manager,  
> **I want** the Dashboard (`/`) and Order List (`/SI/order-list/`) to load under 600 ms even when historical orders exceed 2,000+ records,  
> **So that** multi-branch staff can monitor stock and deliveries without timeouts during peak hours.

**Acceptance Criteria (DoD):**
- [ ] System documentation (BRD/FSD, ERD, DFD, Sequence Diagram) verified against codebase.
- [ ] JMeter test plan executes full authenticated flow (`Login → Dashboard → Product List → Order List → Delivery List`) with **CSRF Correlation** & **CSV Parameterization**.
- [ ] Peak load test executed with server monitoring (CPU/RAM/TCP connections).
- [ ] All Critical/High performance bottlenecks logged in Jira with root cause & verified via Retest.

---

## 2. Microsoft Project WBS Schedule (Hybrid Enterprise Tracking)

| WBS | Task Name | Duration | Predecessor | Role |
|---|---|---|---|---|
| **1** | **Phase 1: System Analysis & Reverse Engineering** | **2d** | — | System Analyst |
| 1.1 | Audit Models, Views, RBAC & Produce BRD/FSD/NFR | 1d | — | System Analyst |
| 1.2 | Produce ERD, DFD Level 0–1 & Sequence Diagram | 1d | 1.1 | System Analyst |
| **2** | **Phase 2: Perf Test Prep & Scripting** | **2d** | — | Perf Engineer |
| 2.1 | Seed High-Volume Test Data (2,000+ Orders) | 0.5d | 1.2 | Perf Eng / DBA |
| 2.2 | Build JMeter `.jmx` (CSRF Correlation + Cookie Manager + CSV) | 1.5d | 2.1 | Perf Engineer |
| **3** | **Phase 3: Execution, Analysis & Tuning** | **2d** | — | Perf Eng + Dev |
| 3.1 | Run Baseline Load Test + SiteScope Monitoring | 0.5d | 2.2 | Perf Engineer |
| 3.2 | Log Performance Defects (Jira/ALM) & Tune Bottlenecks | 1d | 3.1 | Dev + DBA |
| 3.3 | Retest & Publish Portfolio Case Study Sign-off | 0.5d | 3.2 | SA + Perf Lead |
