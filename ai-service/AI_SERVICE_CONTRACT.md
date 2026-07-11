# AI Service - API Contract

Dokumen ini menjelaskan format request yang dikirim backend ke AI Service dan format response yang diterima backend dari AI Service.

---

## Base URL

```
http://localhost:8001
```

---

## Endpoint 1: Demand Forecast

### Backend → AI Service

```
POST /predict/demand
Content-Type: application/json
```

**Request Body:**

| Field | Type | Required | Keterangan |
|-------|------|----------|-----------|
| `historical_data` | array | ✅ Ya | Data penjualan mingguan historis |
| `historical_data[].date` | string | ✅ Ya | Tanggal awal minggu `YYYY-MM-DD` |
| `historical_data[].quantity` | float | ✅ Ya | Total unit terjual minggu tersebut |
| `forecast_months` | int | ❌ Opsional | Default: `1`. Range: 1-12 |
| `product_name` | string | ❌ Opsional | Nama produk untuk konteks log |

**Sumber Data dari DB:**
```sql
SELECT
    DATE_SUB(trx_date, INTERVAL WEEKDAY(trx_date) DAY) AS date,
    SUM(quantity) AS quantity
FROM transaction_sales
WHERE coop_no    = :coop_no
  AND product_id = :product_id
  AND trx_type   = 'OUT'
  AND trx_date  >= DATE_SUB(NOW(), INTERVAL 12 WEEK)
GROUP BY date
ORDER BY date ASC
```

**Contoh Request:**
```json
{
  "historical_data": [
    { "date": "2026-04-17", "quantity": 320.0 },
    { "date": "2026-04-24", "quantity": 285.0 },
    { "date": "2026-05-01", "quantity": 310.0 },
    { "date": "2026-05-08", "quantity": 298.0 },
    { "date": "2026-05-15", "quantity": 330.0 },
    { "date": "2026-05-22", "quantity": 305.0 },
    { "date": "2026-05-29", "quantity": 315.0 },
    { "date": "2026-06-05", "quantity": 290.0 },
    { "date": "2026-06-12", "quantity": 325.0 },
    { "date": "2026-06-19", "quantity": 340.0 },
    { "date": "2026-06-26", "quantity": 318.0 },
    { "date": "2026-07-03", "quantity": 352.0 }
  ],
  "forecast_months": 1
}
```

### AI Service → Backend

**Response Body:**

| Field | Type | Keterangan |
|-------|------|-----------|
| `historical` | array | 4 minggu terakhir sebelum hari ini |
| `historical[].week` | string | Tanggal awal minggu `YYYY-MM-DD` |
| `historical[].value` | float | Total unit aktual minggu tersebut |
| `historical[].lower_bound` | float | Batas bawah confidence interval |
| `historical[].upper_bound` | float | Batas atas confidence interval |
| `forecast` | array | 4 minggu prediksi ke depan |
| `forecast[].week` | string | Tanggal awal minggu prediksi |
| `forecast[].value` | float | Prediksi total unit minggu tersebut |
| `forecast[].lower_bound` | float | Batas bawah confidence interval |
| `forecast[].upper_bound` | float | Batas atas confidence interval |
| `confidence` | float | Skor kepercayaan model (0.0 - 1.0) |
| `trend` | string | `increasing` / `decreasing` / `stable` |
| `average_value` | float | Rata-rata prediksi 4 minggu ke depan |

**Contoh Response:**
```json
{
  "historical": [
    { "week": "2026-06-12", "value": 325.0, "lower_bound": 289.7, "upper_bound": 360.3 },
    { "week": "2026-06-19", "value": 340.0, "lower_bound": 303.0, "upper_bound": 377.0 },
    { "week": "2026-06-26", "value": 318.0, "lower_bound": 283.5, "upper_bound": 352.5 },
    { "week": "2026-07-03", "value": 352.0, "lower_bound": 313.8, "upper_bound": 390.2 }
  ],
  "forecast": [
    { "week": "2026-07-10", "value": 358.5, "lower_bound": 319.7, "upper_bound": 397.3 },
    { "week": "2026-07-17", "value": 365.2, "lower_bound": 325.8, "upper_bound": 404.6 },
    { "week": "2026-07-24", "value": 361.8, "lower_bound": 322.5, "upper_bound": 401.1 },
    { "week": "2026-07-31", "value": 370.4, "lower_bound": 330.2, "upper_bound": 410.6 }
  ],
  "confidence": 0.85,
  "trend": "increasing",
  "average_value": 363.9
}
```

---

## Endpoint 2: Revenue Forecast

### Backend → AI Service

```
POST /predict/revenue
Content-Type: application/json
```

**Request Body:**

> Struktur identik dengan demand, perbedaan ada pada **nilai `quantity`** yang diisi dengan **total rupiah** bukan jumlah unit.

| Field | Type | Required | Keterangan |
|-------|------|----------|-----------|
| `historical_data` | array | ✅ Ya | Data pendapatan mingguan historis |
| `historical_data[].date` | string | ✅ Ya | Tanggal awal minggu `YYYY-MM-DD` |
| `historical_data[].quantity` | float | ✅ Ya | Total rupiah penjualan minggu tersebut |
| `forecast_months` | int | ❌ Opsional | Default: `1` |

**Sumber Data dari DB:**
```sql
SELECT
    DATE_SUB(trx_date, INTERVAL WEEKDAY(trx_date) DAY) AS date,
    SUM(total_price) AS quantity        -- ← total_price, bukan quantity
FROM transaction_sales
WHERE coop_no    = :coop_no
  AND product_id = :product_id
  AND trx_type   = 'OUT'
  AND trx_date  >= DATE_SUB(NOW(), INTERVAL 12 WEEK)
GROUP BY date
ORDER BY date ASC
```

**Contoh Request:**
```json
{
  "historical_data": [
    { "date": "2026-06-12", "quantity": 24375000.0 },
    { "date": "2026-06-19", "quantity": 25500000.0 },
    { "date": "2026-06-26", "quantity": 23850000.0 },
    { "date": "2026-07-03", "quantity": 26400000.0 }
  ],
  "forecast_months": 1
}
```

### AI Service → Backend

**Response Body:**

> Struktur identik dengan demand, perbedaan pada **satuan nilai** - semua `value` dalam **rupiah (IDR)**.

```json
{
  "historical": [
    { "week": "2026-06-12", "value": 24375000.0, "lower_bound": 21750000.0, "upper_bound": 27000000.0 },
    { "week": "2026-06-19", "value": 25500000.0, "lower_bound": 22750000.0, "upper_bound": 28250000.0 },
    { "week": "2026-06-26", "value": 23850000.0, "lower_bound": 21275000.0, "upper_bound": 26425000.0 },
    { "week": "2026-07-03", "value": 26400000.0, "lower_bound": 23550000.0, "upper_bound": 29250000.0 }
  ],
  "forecast": [
    { "week": "2026-07-10", "value": 27125000.0, "lower_bound": 24200000.0, "upper_bound": 30050000.0 },
    { "week": "2026-07-17", "value": 27650000.0, "lower_bound": 24680000.0, "upper_bound": 30620000.0 },
    { "week": "2026-07-24", "value": 26900000.0, "lower_bound": 24000000.0, "upper_bound": 29800000.0 },
    { "week": "2026-07-31", "value": 28200000.0, "lower_bound": 25150000.0, "upper_bound": 31250000.0 }
  ],
  "confidence": 0.82,
  "trend": "increasing",
  "average_value": 27468750.0
}
```

---

## Endpoint 3: Stock Depletion Alert

### Backend → AI Service

```
POST /predict/stock-depletion
Content-Type: application/json
```

**Request Body:**

| Field | Type | Required | Keterangan |
|-------|------|----------|-----------|
| `historical_data` | array | ✅ Ya | Data penjualan mingguan (sama dengan demand) |
| `historical_data[].date` | string | ✅ Ya | Tanggal awal minggu `YYYY-MM-DD` |
| `historical_data[].quantity` | float | ✅ Ya | Total unit terjual minggu tersebut |
| `current_stock` | float | ✅ Ya | Stok saat ini dari `product_base.product_qty` |
| `safety_threshold` | float | ✅ Ya | Batas aman dari `product_base.safety_stock_threshold` |
| `forecast_months` | int | ❌ Opsional | Default: `1` |

**Sumber Data dari DB:**
```sql
-- Historical sales (sama dengan demand)
SELECT
    DATE_SUB(trx_date, INTERVAL WEEKDAY(trx_date) DAY) AS date,
    SUM(quantity) AS quantity
FROM transaction_sales
WHERE coop_no    = :coop_no
  AND product_id = :product_id
  AND trx_type   = 'OUT'
  AND trx_date  >= DATE_SUB(NOW(), INTERVAL 12 WEEK)
GROUP BY date
ORDER BY date ASC;

-- Current stock info
SELECT product_qty, safety_stock_threshold
FROM product_base
WHERE product_id = :product_id;
```

**Contoh Request:**
```json
{
  "historical_data": [
    { "date": "2026-06-12", "quantity": 325.0 },
    { "date": "2026-06-19", "quantity": 340.0 },
    { "date": "2026-06-26", "quantity": 318.0 },
    { "date": "2026-07-03", "quantity": 352.0 }
  ],
  "current_stock": 95.0,
  "safety_threshold": 120.0,
  "forecast_months": 1
}
```

### AI Service → Backend

**Response Body:**

| Field | Type | Keterangan |
|-------|------|-----------|
| `alert` | object atau null | Informasi alert stok (Hanya ada jika `WARNING` atau `CRITICAL`, bernilai `null` jika `SAFE`) |
| `alert.level` | string | `WARNING` / `CRITICAL` |
| `alert.days_until_critical` | int | Sisa hari hingga stok di bawah threshold |
| `alert.depletion_date` | string | Tanggal prediksi stok kritis `YYYY-MM-DD` |
| `alert.recommendation` | string | Teks rekomendasi tindakan |
| `current_stock` | float | Stok saat ini (echo dari request) |
| `safety_threshold` | float | Batas aman (echo dari request) |
| `average_daily_consumption` | float | Rata-rata konsumsi harian hasil prediksi |

**Definisi Alert Level:**

| Level | Kondisi | Aksi |
|-------|---------|------|
| `SAFE` | > 30 hari hingga threshold | API mengembalikan `alert: null` |
| `WARNING` | 7 - 30 hari hingga threshold | Rencanakan restock |
| `CRITICAL` | < 7 hari atau sudah di bawah threshold | Restock segera |

**Contoh Response (WARNING):**
```json
{
  "alert": {
    "level": "WARNING",
    "days_until_critical": 20,
    "depletion_date": "2026-07-30",
    "recommendation": "WARNING: Stok mencapai batas aman dalam 20 hari (2026-07-30). Rencanakan restock 330 unit dalam 13 hari."
  },
  "current_stock": 95.0,
  "safety_threshold": 120.0,
  "average_daily_consumption": 49.85
}
```

**Contoh Response (CRITICAL - stok sudah di bawah threshold):**
```json
{
  "alert": {
    "level": "CRITICAL",
    "days_until_critical": 0,
    "depletion_date": "2026-07-10",
    "recommendation": "URGENT: Stok sudah di bawah batas aman! Restock segera minimal 2990 unit."
  },
  "current_stock": 80.0,
  "safety_threshold": 120.0,
  "average_daily_consumption": 49.85
}
```

**Contoh Response (SAFE):**
```json
{
  "alert": null,
  "current_stock": 500.0,
  "safety_threshold": 120.0,
  "average_daily_consumption": 8.44
}
```

---

## Validation Rules

| Rule | Detail |
|------|--------|
| Minimal data points | 7 data points dalam `historical_data` |
| `current_stock` | Tidak boleh negatif |
| `safety_threshold` | Tidak boleh negatif |
| `forecast_months` | Range 1 - 12 |

**Error Response (jika validasi gagal):**
```json
{
  "detail": "Minimal 7 data points dibutuhkan untuk prediksi. Sediakan lebih banyak historical data."
}
```
HTTP Status: `400 Bad Request`

**Error Response (jika AI service error):**
```json
{
  "detail": "Prediction failed: <pesan error>"
}
```
HTTP Status: `500 Internal Server Error`

---

## Perbedaan Demand vs Revenue

| | Demand | Revenue |
|--|--------|---------|
| Endpoint | `POST /predict/demand` | `POST /predict/revenue` |
| Input `quantity` | `SUM(quantity)` - jumlah unit | `SUM(total_price)` - nilai rupiah |
| Output `value` | Jumlah unit (contoh: `363.9`) | Nilai rupiah (contoh: `27468750.0`) |
| Response structure | Identik | Identik |

> **Catatan**: Response structure sama karena keduanya menggunakan algoritma time-series forecasting yang sama. Perbedaan hanya pada unit/satuan nilai.

---

## Timeout Recommendation

Set HTTP timeout minimal **30 detik** karena Prophet model training bisa memakan waktu 2-3 detik tergantung jumlah data.

**Python (httpx) Example:**
```python
async with httpx.AsyncClient(timeout=30.0) as client:
    response = await client.post(...)
```

**Node.js (axios) Example:**
```javascript
const response = await axios.post(url, data, {
  timeout: 30000  // 30 seconds
});
```

---

## Health Check

```
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-07-10T17:08:00",
  "version": "1.0.0"
}
```

---

## Cache Strategy Recommendation

Backend disarankan untuk cache hasil forecast per produk dengan TTL 24 jam:

```python
cache_key = f"forecast:demand:{coop_no}:{product_id}"
# Jika cache hit → return dari cache (skip AI service)
# Jika cache miss → call AI service → save ke cache
```

**Keuntungan**:
- Request pertama: ~2-3 detik (training)
- Request berikutnya: < 10ms (dari cache)

---

## Testing AI Service

**Start service:**
```bash
cd ai-service
./run.sh
```

**Access Swagger UI:**
```
http://localhost:8001/docs
```

**Test with script:**
```bash
python3 test_weekly.py
```

---

**Generated:** 2026-07-10  
**Version:** 1.0.0  
**Contact:** AI Service Team
