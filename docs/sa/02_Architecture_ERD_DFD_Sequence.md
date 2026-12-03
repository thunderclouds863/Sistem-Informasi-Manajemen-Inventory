# System Analyst Artifact 02 — ERD, DFD & Sequence Diagrams
**Project:** Sistem Informasi Manajemen Inventory — PT Tarindo

---

## 1. Entity Relationship Diagram (ERD — Skema Database Asli)
Dipetakan langsung dari `users/models.py` dan `SI/models.py`:

```mermaid
erDiagram
    USER ||--o| SUPPLIER : "OneToOne (is_supplier)"
    USER ||--o| BUYER : "OneToOne (is_buyer)"
    SUPPLIER ||--o{ ORDER : "supplies"
    PRODUCT ||--o{ ORDER : "ordered_in"
    BUYER ||--o{ ORDER : "places"
    SEASON ||--o{ ORDER : "categorizes"
    DROP ||--o{ ORDER : "groups"
    ORDER ||--o{ DELIVERY : "shipped_via"

    USER {
        int id PK
        string username UK
        string email
        string password
        bool is_admin
        bool is_supplier
        bool is_buyer
        bool is_active
    }
    SUPPLIER {
        int id PK
        int user_id FK
        string name UK
        string address
        date created_date
    }
    BUYER {
        int id PK
        int user_id FK
        string name UK
        string address
        date created_date
    }
    PRODUCT {
        int id PK
        string name UK
        int sortno
        date created_date
    }
    SEASON {
        int id PK
        string name UK
        string description
        date created_date
    }
    DROP {
        int id PK
        string name UK
        date created_date
    }
    ORDER {
        int id PK
        int supplier_id FK
        int product_id FK
        int buyer_id FK
        int season_id FK
        int drop_id FK
        string design
        string color
        string status
        date created_date
    }
    DELIVERY {
        int id PK
        int order_id FK
        string courier_name
        date created_date
    }
```

---

## 2. DFD Level 0 (Context Diagram)

```mermaid
flowchart LR
    ADMIN["Admin Gudang / Pusat"]
    SUP["Supplier"]
    BUY["Buyer / Cabang"]
    SYS(("Sistem Informasi\nManajemen Inventory\nPT Tarindo"))

    ADMIN -- "Master Data, Approval Akun,\nCreate/Update Order & Delivery" --> SYS
    SYS -- "Dashboard KPI Real-time,\nLaporan Stok & Status Order" --> ADMIN

    SUP -- "Login & Pantau Order Masuk" --> SYS
    SYS -- "Daftar Order & Pengiriman\n(Filtered by Supplier)" --> SUP

    BUY -- "Login & Pantau Status Pesanan" --> SYS
    SYS -- "Daftar Order & Delivery\n(Filtered by Buyer)" --> BUY
```

---

## 3. DFD Level 1 (Aliran Proses & Data Store)

```mermaid
flowchart TD
    U["User (Admin / Supplier / Buyer)"]
    P1(("1.0\nAuth & RBAC\nApproval"))
    P2(("2.0\nMaster Data\nManagement"))
    P3(("3.0\nOrder &\nDelivery Ops"))
    P4(("4.0\nDashboard KPI\n& Reporting"))

    D1[("D1: users_user")]
    D2[("D2: Product / Supplier /\nBuyer / Season / Drop")]
    D3[("D3: SI_order &\nSI_delivery")]

    U -- "Credentials + CSRF" --> P1
    P1 <--> D1
    U -- "CRUD Master" --> P2
    P2 <--> D2
    U -- "Create Order / Update Status / Log Delivery" --> P3
    P3 --> D3
    D2 --> P3
    D2 --> P4
    D3 --> P4
    P4 -- "Aggregated KPI & Stock Bars" --> U
```

---

## 4. Sequence Diagram — End-to-End Authenticated Order Flow (Dasar Correlation JMeter!)

```mermaid
sequenceDiagram
    actor User as Admin / Virtual User (JMeter)
    participant App as Django App Server (SUT)
    participant DB as Relational DB (SQLite / PostgreSQL)

    User->>App: 1. GET /users/login/
    App-->>User: 200 OK + Set-Cookie: csrftoken & HTML csrfmiddlewaretoken
    Note over User: Correlation #1: Extract csrfmiddlewaretoken

    User->>App: 2. POST /users/login/ (username, password, csrfmiddlewaretoken)
    App->>DB: Verify User credentials & is_active
    DB-->>App: Valid User (Admin)
    App-->>User: 302 Redirect -> / + Set-Cookie: sessionid

    User->>App: 3. GET / (Dashboard KPI)
    App->>DB: Run KPI counts, status GROUP BY, orders_qs, deliveries_qs
    DB-->>App: Result sets
    App-->>User: 200 OK (Dashboard HTML)

    User->>App: 4. GET /SI/order-list/
    App->>DB: SELECT Order JOIN Supplier, Product, Buyer, Season, Drop
    DB-->>App: Order list
    App-->>User: 200 OK (Order List HTML)
```
