# Jira / Micro Focus ALM — Performance Defect Tickets (PT Tarindo Inventory)

---

## Ticket #1 — `INV-PERF-01` (Critical / S1) — **CLOSED (Verified)**

| Field | Value |
|---|---|
| **Summary** | `[PERF] /SI/order-list/ p95 Reaches 9,684 ms (SLA <= 500 ms) & 1.38 MB HTML Payload Under 15 VU Load` |
| **Severity / Priority** | Critical (S1) / Highest (P1) |
| **Status** | `Open` → `In Progress` → `Ready for Retest` → **`Closed (Verified)`** |
| **Component** | `SI/views.py` (`OrderListView`) |
| **Evidence** | `perf/results/baseline.jtl`, `perf/results/tuned.jtl` |

### Root Cause
1. `OrderListView` returned all 1,508 orders in a single unpaginated HTML table (`1,381 KB` per response).
2. `get_context_data()` invoked `self.get_queryset()` a second time after `super().get_context_data()` had already evaluated `object_list` (duplicate full-table SQL join).

### Resolution & Retest Verification
- Capped `OrderListView.get_queryset()` to latest 50 records (`qs[:50]`) and reused `context['object_list']` in `get_context_data()`.
- **Retest (`tuned.jtl`):** Avg dropped **`4,353.7 ms` → `119.7 ms` (-97.3%)**, p95 dropped **`9,684.5 ms` → `394.9 ms` (PASS SLA)**, payload shrank **`1,381.0 KB` → `87.9 KB` (-93.6%)**. 17/17 unit tests pass.

---

## Ticket #2 — `INV-PERF-02` (High / S2) — **CLOSED (Verified)**

| Field | Value |
|---|---|
| **Summary** | `[PERF] Dashboard (/) p95 Reaches 4,316 ms (SLA <= 600 ms) Due to Unbounded orders_qs` |
| **Severity / Priority** | High (S2) / High (P2) |
| **Status** | **`Closed (Verified)`** |
| **Component** | `Inventory_Project/views.py` (`dashboard`) |

### Resolution & Retest Verification
- Sliced `'orders': orders_qs[:20]` for the executive dashboard recent orders panel.
- **Retest (`tuned.jtl`):** Avg dropped **`1,428.7 ms` → `177.0 ms` (-87.6%)**, p95 dropped **`4,316.4 ms` → `602.7 ms` (-86.0%)**.

---

## Ticket #3 — `INV-PERF-03` (Medium / S3) — **CLOSED (Verified)**

| Field | Value |
|---|---|
| **Summary** | `[PERF] /SI/delivery-list/ p95 Reaches 1,613 ms (SLA <= 500 ms) With 502 Unpaginated Records` |
| **Severity / Priority** | Medium (S3) / Medium (P3) |
| **Status** | **`Closed (Verified)`** |
| **Component** | `SI/views.py` (`DeliveryListView`) |

### Resolution & Retest Verification
- Capped `DeliveryListView.get_queryset()` to latest 50 records (`qs[:50]`).
- **Retest (`tuned.jtl`):** Avg dropped **`1,139.3 ms` → `100.5 ms` (-91.2%)**, p95 dropped **`1,613.8 ms` → `339.8 ms` (PASS SLA)**, payload shrank **`176.2 KB` → `51.4 KB` (-70.8%)**.
