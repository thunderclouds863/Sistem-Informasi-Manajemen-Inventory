# Portfolio Case Study — System Analysis & Performance Engineering
## Centralized Multi-Branch Inventory Management System (PT Tarindo)

> **Role:** System Analyst & QA Performance Test Engineer  
> **Tech Stack & Tools:** Django (Python), SQLite/PostgreSQL, Apache JMeter (`.jmx`), Multi-Role Auth & CSRF Correlation, CSV Parameterization, GitHub Actions CI/CD, Mermaid (ERD/DFD/Sequence), Jira/ALM Defect Management, Scrum & MS Project WBS.

---

## 1. Executive Summary (Recruiter Highlights)
Conducted an end-to-end **System Analysis** and **Performance Testing Audit** on a full-stack multi-branch inventory management system (`8 database tables`, `3 RBAC roles: Admin, Supplier, Buyer`, `CSRF-protected workflows`).

Under realistic production-like volume (**1,508 Orders & 502 Deliveries**, **15 concurrent multi-role Virtual Users**), baseline testing uncovered severe query & rendering bottlenecks (**p95 up to `9.68 seconds`**, **`1.38 MB` HTML payloads**, **`4.4 TPS`**). After root-cause analysis and targeted query/pagination tuning (with **17/17 unit tests passing**), system throughput increased by **+470% (`4.4 → 25.1 TPS`)** and Order List latency dropped by **97.3% (`4,353 ms → 119 ms`)**.

---

## 2. System Analyst Deliverables
All artifacts reverse-engineered and verified directly against the live Django codebase:
- **BRD, FSD, RBAC Matrix, Order State Machine & NFR SLA:** [`docs/sa/01_BRD_FSD_NFR.md`](sa/01_BRD_FSD_NFR.md)
- **ERD (8 Tables), DFD Level 0 & 1, and Auth Sequence Diagram:** [`docs/sa/02_Architecture_ERD_DFD_Sequence.md`](sa/02_Architecture_ERD_DFD_Sequence.md)
- **Agile Scrum User Stories & MS Project WBS Schedule:** [`docs/sa/03_Scrum_Backlog_MSProject_WBS.md`](sa/03_Scrum_Backlog_MSProject_WBS.md)

---

## 3. Performance Testing & Tuning Results (Before vs After)

**Test Profile:** 15 Concurrent Multi-Role VUs (`demo_admin`, `supplier1–3`, `buyer1–2`) | 5s Ramp-up | 20s Duration | Full CSRF Token Correlation + Cookie Session Management | 1,508 Orders & 502 Deliveries.

| Endpoint / Transaction | Baseline Avg (ms) | Tuned Avg (ms) | Baseline p95 (ms) | Tuned p95 (ms) | Payload Saved | Improvement |
|---|---:|---:|---:|---:|---|---|
| **`GET /SI/order-list/`** | 4,353.7 ms | **119.7 ms** | 9,684.5 ms | **394.9 ms** *(PASS)* | `1,381 KB → 87.9 KB` (-93.6%) | **-97.3% avg (36x faster)** |
| **`GET /` (Dashboard)** | 1,428.7 ms | **177.0 ms** | 4,316.4 ms | **602.7 ms** | 30.7 KB | **-87.6% avg (8x faster)** |
| **`GET /SI/delivery-list/`** | 1,139.3 ms | **100.5 ms** | 1,613.8 ms | **339.8 ms** *(PASS)* | `176.2 KB → 51.4 KB` (-70.8%) | **-91.2% avg (11x faster)** |
| **`GET /SI/product-list/`** | 341.4 ms | **69.8 ms** | 420.7 ms | **357.4 ms** *(PASS)* | 13.5 KB | **-79.6% avg** |
| **Overall Throughput** | **4.4 TPS** | **25.1 TPS** | — | — | `0.00% Error` | **+470% capacity (5.7x)** |

> **Architectural Observation (`POST /users/login/`):** Simultaneous logins remained CPU-bound (`~3s` p95 on single-process `runserver`) due to Django's intentional `PBKDF2-SHA256` (600k iterations) password hashing. Production deployment mitigates this via multi-worker **Gunicorn** (`--workers 4`).

---

## 4. QA & DevOps Artifacts
- **JMeter Test Plan (`.jmx`) & CSV Data Set:** [`perf/tarindo_inventory_loadtest.jmx`](../perf/tarindo_inventory_loadtest.jmx), [`perf/accounts.csv`](../perf/accounts.csv)
- **Jira / ALM Defect Tickets (`INV-PERF-01` to `03`):** [`docs/qa/01_Jira_Performance_Defects.md`](qa/01_Jira_Performance_Defects.md)
- **CI/CD Automated Performance Workflow:** [`.github/workflows/perf-ci.yml`](../.github/workflows/perf-ci.yml)
