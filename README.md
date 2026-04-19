# Mini SQL Playground

A Docker-powered sandbox for generating and analyzing rich, synthetic datasets using ClickHouse and Metabase. Perfect for testing high-performance analytical queries, practicing SQL, and building BI dashboards.

## Overview

This repository leverages **ClickHouse** as an analytical powerhouse and **Metabase** for visualization. It includes a custom Python-based Data Synthesizer that seamlessly bootraps realistic databases for e-commerce, gaming/streaming platforms, and more.

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) & [Docker Compose](https://docs.docker.com/compose/install/)
- Optionally, [uv](https://github.com/astral-sh/uv) or `pip` if you wish to run generating scripts directly outside of containers.

## 🚀 Quickstart

Bring up the entire platform (Database, BI tool, and Data Initializer) with a single command:

```bash
docker compose up --build -d
```

**Services Launched:**
- `clickhouse`: Accessible on native port `9000` or HTTP `8123`.
- `metabase`: Accessible via your browser at `http://localhost:3000`. The ClickHouse driver plugin is automatically installed!
- `clickhouse-init`: A script runner that waits for ClickHouse to boot, procedurally generates realistic datasets, and spins down successfully.

---

## 📊 Included Data Schemas (ER Diagrams)

Our procedural generators automatically populate the following schemas into ClickHouse.

### 1. D2Win Dataset (Streaming / Donation Platform)
Simulates a Twitch/YouTube style donation ecosystem heavily weighted toward super-users (whales) and top-tier streamers. Includes mock anomaly events like bot-traffic spikes.

```mermaid
erDiagram
    STREAMERS ||--o{ DONATIONS : "Receives"
    USERS ||--o{ DONATIONS : "Sends"

    STREAMERS {
        UUID id PK
        String username
        String category
        UInt8 is_top
    }
    
    USERS {
        UUID id PK
        String username
        String acquisition_source
        String profile_type "whale, active, one_time"
    }
    
    DONATIONS {
        UUID id PK
        UUID streamer_id FK
        UUID user_id FK
        Float32 amount
        String currency
        String message
        DateTime created_at
    }
```

### 2. Anime E-Commerce Dataset
A robust transaction simulation featuring Anime merch, manga, and figurines. Simulates localized customers generating burst traffic scaling across weeks.

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : "Places"
    ORDERS ||--|{ ORDER_ITEMS : "Contains"
    PRODUCTS ||--o{ ORDER_ITEMS : "Is Sold In"

    CUSTOMERS {
        UUID id PK
        String username
        String country
    }
    
    PRODUCTS {
        UUID id PK
        String title
        String category
        Float32 price
    }
    
    ORDERS {
        UUID id PK
        UUID customer_id FK
        Float32 total_amount
        DateTime created_at
    }
    
    ORDER_ITEMS {
        UUID id PK
        UUID order_id FK
        UUID product_id FK
        UInt8 quantity
        Float32 price_at_purchase
    }
```

---

## 💡 Future Generator Ideas

Looking to expand your playground? Here are 2 high-impact datasets you can implement next by extending `BaseDatasetGenerator`:

### Idea 1: SaaS Analytics & Billing Platform
A multi-tenant SaaS schema allowing you to write complex window functions for churn rate, MRR (Monthly Recurring Revenue), and event usage.
* **Proposed Tables:** `organizations` (id, mrr_tier), `users` (id, org_id, role), `billing_events` (id, org_id, cycle, status), and `audit_logs` (id, user_id, action, timestamp).
* **Focus:** Deep analytical timeseries window queries.

### Idea 2: IoT Smart Home Telemetry
A heavy insert-focused time-series simulation tracking millions of pings from sensors around a smart house network.
* **Proposed Tables:** `devices` (id, type, firmware_version), `sensor_readings` (device_id, metric_name, value, reading_time), `device_faults` (device_id, error_code, resolved, created_at).
* **Focus:** Aggregating metrics via materialized views and processing anomalies over high-volume data streams.

---

## Developing Custom Synthesizers

1. Create a class inside `generator/datasets/` that inherits from `BaseDatasetGenerator`.
2. Map your DDLs in `get_tables_schema`.
3. Create your `faker` generation rules in `generate_insert_data(force=False)`.
4. Register it within `generator/main.py`.

*Happy Querying!*
