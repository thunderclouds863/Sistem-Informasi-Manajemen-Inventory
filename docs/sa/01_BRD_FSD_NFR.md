# System Analyst Artifact 01 — BRD, FSD, RBAC & NFR
**Project:** Sistem Informasi Manajemen Inventory Terpusat — PT Tarindo  
**Repository:** `thunderclouds863/Sistem-Informasi-Manajemen-Inventory`  
**Prepared by:** Desi Armanda Sari (System Analyst & QA Performance Engineer)

---

## 1. Business Requirements Document (BRD)

### 1.1 Business Problem Statement
Sebelum sistem terpusat ini dibangun, operasional beberapa cabang produksi PT Tarindo menghadapi 3 masalah kritis:
1. **Ketidaksesuaian Stok (Stock Discrepancy):** Pencatatan manual per cabang tidak sinkron antara gudang, supplier, dan buyer.
2. **Keterlambatan Pelaporan (Reporting Delay):** Manajemen kesulitan memantau status order (`Pending`, `Approved`, `Processing`, `Complete`, `Decline`, `Bulk`) secara real-time.
3. **Kurangnya Kontrol Akses & Approval:** Tidak ada pemisahan hak akses jelas antara Admin, Supplier, dan Buyer, serta tidak ada alur persetujuan akun baru.

### 1.2 Business Objectives & Success Metrics
- Menyediakan 1 sistem web terpusat untuk manajemen master data (`Product`, `Supplier`, `Buyer`, `Season`, `Drop`) dan transaksi (`Order`, `Delivery`).
- Menyediakan **Executive Dashboard** real-time dengan ringkasan stok, distribusi status order, dan histori pengiriman terakhir.
- Menjamin stabilitas sistem saat puncak transaksi akhir bulan / *peak season* melalui pengujian performa terukur (NFR).

---

## 2. Functional Specification Document (FSD) & RBAC Matrix

### 2.1 Role-Based Access Control (RBAC)
Berdasarkan `users/models.py` (`AbstractUser`) dan `SI/permissions.py`:

| Modul / Fitur | Endpoint Utama | Admin (`is_admin`) | Supplier (`is_supplier`) | Buyer (`is_buyer`) |
|---|---|---|---|---|
| **Auth & Session** | `/users/login/`, `/users/register/`, `/users/logout/`, `/users/password-reset/` | Full | Full | Full |
| **Account Approval** | `/users/approvals/`, `/users/approvals/<id>/approve/`, `/reject/` | Approve / Reject | — | — |
| **Dashboard KPI** | `/` | Semua data | Hanya order & delivery miliknya | Hanya order & delivery miliknya |
| **Master Supplier & Buyer** | `/SI/supplier-list/`, `/SI/create-supplier/`, `/SI/buyer-list/`, `/SI/create-buyer/` | CRUD | Read | Read |
| **Master Season, Drop, Product** | `/SI/season-list/`, `/SI/drop-list/`, `/SI/product-list/` (+ create/edit/delete) | CRUD | Read | Read |
| **Order Management** | `/SI/order-list/`, `/SI/create-order/`, `/SI/order/<pk>/status/` | CRUD + Update Status | Read (filtered) | Read (filtered) |
| **Delivery Tracking** | `/SI/delivery-list/`, `/SI/create-delivery/`, `/edit/`, `/delete/` | CRUD | Read (filtered) | Read (filtered) |
| **Demo Reset API (JSON)** | `POST /_demo/reset/` (Bearer Token protected) | Automated / Admin | — | — |

### 2.2 Order Lifecycle State Machine
```mermaid
stateDiagram-v2
    [*] --> pending : Admin creates Order
    pending --> approved : Admin approves
    pending --> decline : Admin declines
    approved --> processing : Production starts
    processing --> complete : Delivered / Finished
    approved --> bulk : Bulk batch order
    bulk --> complete : Bulk finished
```

---

## 3. Non-Functional Requirements (NFR) — Performance & Security SLA

| Kategori | Parameter | Target SLA (Pass Criteria) |
|---|---|---|
| **Performance** | `GET /users/login/` (p95) | `<= 300 ms` |
| **Performance** | `GET /` Dashboard KPI (p95) | `<= 600 ms` |
| **Performance** | `GET /SI/order-list/` & `/SI/product-list/` (p95) | `<= 500 ms` |
| **Performance** | `POST /SI/create-order/` (p95) | `<= 600 ms` |
| **Reliability** | Error Rate (HTTP 4xx/5xx tak terduga) | `<= 1.0%` |
| **Resource (SiteScope)** | App/DB Server CPU Utilization | `< 80%` sustained |
| **Security** | CSRF Protection & Role Authorization | 100% POST forms wajib valid `csrfmiddlewaretoken` |
| **Scalability** | Volume data uji | Mampu menangani ribuan record `Order` tanpa degradasi ekstrem |
