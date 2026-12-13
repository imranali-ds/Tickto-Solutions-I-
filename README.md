# Tickto-Solutions-I-
[README.md](https://github.com/user-attachments/files/36292659/README.md)
# Tickto Solutions — Customer Behavior, Product & Price Affinity Portal

Built for the **Tickto Solutions (I) Pvt. Ltd.** problem statement:
> *Create a data ingestion logic that can analyze the set of data as attached (.xls) which contains customer behavior data with their buying history. The result of this exercise is to create a portal that displays the product and price affinity extracted from the data-set.*
>
> **Constraints:** Platform: Python · Database: NoSQL · Portal Display: HTML5

---

## Architecture

1. **Spreadsheet Data Ingestion (`src/xls_reader.py`, `src/ingestion.py`)**
   - Supports **binary `.xls` (OLE2/BIFF8)**, **SpreadsheetML 2003 XML `.xls`**, **HTML-table `.xls`**, **`.xlsx`**, and **`.csv` / `.tsv`** with zero external Excel dependencies.
   - Automatically detects schema columns (`customer_id`, `customer_name`, `order_id`, `product`, `category`, `price`, `mrp`, `quantity`, `timestamp`) and allows custom mapping overrides from the portal UI.
   - Normalizes currency formats (`₹`, `$`, `€`, commas), dates, quantities, and stores unmapped columns inside schema-flexible NoSQL `attributes` subdocuments.

2. **Document-Oriented NoSQL Store (`src/nosql_store.py`)**
   - Persists documents into NoSQL collections (`transactions`, `customers`, `product_affinities`, `price_affinities`, `ingestion_batches`, `analytics_summary`).
   - Uses a zero-setup local JSON-document engine (`data/nosql_db/*.jsonl`) by default, with an optional MongoDB adapter (`NOSQL_BACKEND=mongodb`, `MONGO_URI=...`).

3. **Product & Price Affinity Analytics (`src/analytics.py`)**
   - **Product Affinity**: Market-basket co-occurrence, Support, Confidence ($A \to B$ and $B \to A$), Lift, Jaccard similarity, category-to-category affinity, and an interactive co-purchase network graph.
   - **Price Affinity**: Dynamic quantile price bands (`Budget`, `Value`, `Mid-Range`, `Premium`, `Luxury`), customer price-tier segmentation, **Segment × Price-Band Affinity Heatmap**, per-product sweet-spot pricing, and cross-price pairing patterns (anchor + accessories vs. gateway upsells).
   - **Recommendations**: Product cross-sell simulator with optional price cap, plus personalized price-matched recommendations per customer.

4. **HTML5 Portal & REST API (`src/server.py`, `static/`)**
   - Pure HTML5, CSS3, `<canvas>` visualizations, and drag-and-drop file ingestion modal.

---

## Quick Start

```powershell
# 1. Start the HTML5 portal (auto-seeds from sample_data/tickto_retail_behavior.xls on first run)
python run_portal.py --port 8000
```

Open `http://127.0.0.1:8000` in your browser.

### Ingest Your Own `.xls` File via CLI

```powershell
python ingest.py path\to\your_data.xls
```

Or click **`+ Ingest .XLS / .CSV`** directly inside the HTML5 portal to drag-and-drop your `.xls` file, preview columns, and compute affinities live.

### Run Tests

```powershell
python -m unittest discover -s tests -v
```

---

## Using MongoDB (real NoSQL server)

By default the portal stores documents in local JSON-lines files (`data/nosql_db/`), which needs no setup.
For deployment, use MongoDB (e.g. a free MongoDB Atlas M0 cluster) so data survives restarts:

| Variable | Meaning |
|---|---|
| `NOSQL_BACKEND` | set to `mongodb` |
| `MONGO_URI` | your connection string, e.g. `mongodb+srv://USER:PASSWORD@cluster.mongodb.net/` |
| `MONGO_DB` | optional, defaults to `tickto_affinity` |

```powershell
pip install -r requirements.txt
$env:NOSQL_BACKEND="mongodb"
$env:MONGO_URI="mongodb+srv://USER:PASSWORD@cluster.mongodb.net/"
python ingest.py path\to\your_data.xls     # load the real dataset into MongoDB once
python run_portal.py --port 8000
```

Open `/api/health`: it should report `"nosql_backend": "mongodb"` and the collection counts.
Note: if the `transactions` collection is empty at start-up, the portal seeds itself from
`sample_data/tickto_retail_behavior.xls`. Ingest the real dataset first to avoid that.

## Deploying on Render

1. Push this repository to GitHub (never commit your `MONGO_URI`).
2. In Render choose **New → Blueprint** (uses `render.yaml`) or **New → Web Service**
   (build: `pip install -r requirements.txt`, start: `python run_portal.py`).
3. Set the `MONGO_URI` environment variable to your Atlas connection string
   (Atlas Network Access must allow `0.0.0.0/0`).
4. After the deploy finishes, open `/api/health` on the live URL to verify.

The free tier sleeps when idle; the first request afterwards can take ~30-60 seconds.
