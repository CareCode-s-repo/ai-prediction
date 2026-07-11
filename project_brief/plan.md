1. Arsitektur Komunikasi Grid (Tiga Layer)

Secara garis besar, alurnya mengikuti prinsip microservices terpisah:

[ Frontend Ritel / Koperasi ] 
           │
     (HTTP POST/GET) -> Request dari Browser/App
           ▼
   [ Backend Utama ]  <───> [ Database Utama (PostgreSQL/MySQL) ]
           │
     (Internal REST) -> Mengirim JSON Bersih + Context
           ▼
  [ AI Service Python ] ───> [ Load Model .pkl / Pemrosesan Pandas ]

2. Detail Langkah-Langkah (Step-by-Step Flow)

Mari kita bedah apa yang terjadi di balik layar saat pengurus koperasi mengklik tombol filter atau membuka halaman forecasting:
Langkah 1: Aksi Pengguna di Frontend

    Trigger: User membuka halaman Tahap 2: AI Predictive Dashboard dan memilih opsi filter dropdown 3 Bulan.

    Proses: Frontend mengumpulkan state parameter yang dibutuhkan (misalnya: coop_no dari user session yang aktif dan variabel rentang waktu duration_months: 3).

    Request: Frontend mengirimkan HTTP Request (misal via Axios atau Fetch) ke Backend Utama.

        Endpoint: GET /api/v1/dashboard/forecast?coop_no=COOP-001&range=3

Langkah 2: Validasi & Konsolidasi Data di Backend Utama

    Proteksi & Middleware: Backend Utama menerima request, memverifikasi token JWT/session user untuk memastikan akses sah.

    Data Fetching (Mengumpulkan Dataset): Backend Utama langsung melakukan query cepat ke Database Utama untuk mengambil data mentah yang diperlukan AI:

        Menarik data stok saat ini dari product_base.

        Menarik seluruh histori transaksi masuk dan keluar dari transaction_sales.

    Payload Packaging: Backend menyusun data mentah tersebut ke dalam satu format JSON terpadu agar service AI tidak perlu menembak database secara terpisah lagi.

Langkah 3: Backend Utama Memicu AI Python Service

    REST Call Internal: Backend Utama melakukan HTTP POST request ke service Python (FastAPI/Flask) yang berjalan di server internal terpisah.

        Endpoint Internal: POST http://localhost:8000/api/v1/predict

        Body Payload: Mengirimkan data gabungan (Kondisi Stok Riil + Histori Transaksi Penjualan).

Langkah 4: Pemrosesan Data & Komputasi AI (Python)

    Ingestion: FastAPI menerima JSON data transaksi dan langsung mengubahnya menjadi Pandas DataFrame di memori.

    Data Cleansing & Filtering: Script Python secara instan menyaring data:

        Memisahkan data OUT untuk basis Demand dan Revenue Forecast.

        Menghitung Daily Burn Rate stok.

    Inference (Prediksi): AI me-load model forecasting yang sudah di-train (demand_model.pkl) lalu memproyeksikan koordinat angka untuk 3 bulan ke depan.

    Sintesis Strategi Bisnis (Dinamis Insight): AI mendeteksi jika tren revenue menurun, mencari produk yang lesu, mengecek stok gudang, lalu meracik kalimat solusi orisinal:

        "💡 Rekomendasi Finansial AI: Proyeksi total pendapatan koperasi berpotensi mengalami penurunan..."

Langkah 5: Pengembalian Data (AI menuju Frontend via Backend)

    AI Response: AI Python Service merespons panggilan Backend Utama dengan mengembalikan Structured JSON berisi data koordinat grafik masa depan dan string teks rekomendasi taktis.

    Backend Relay: Backend Utama menerima JSON dari AI, jika perlu menambahkan metadata tambahan, lalu meneruskannya kembali ke Frontend sebagai HTTP Response sukses (Status 200 OK).

Langkah 6: Rendering UI di Frontend

    State Update: Frontend menerima payload JSON akhir.

    Visualisasi: * Array koordinat angka diumpankan ke library grafik (seperti Recharts atau Chart.js) untuk memunculkan Line Chart dengan garis putus-putus proyeksi masa depan.

        Teks saran dinamis dari AI langsung disuntikkan ke dalam komponen Smart Suggestion Box berwarna kontras di bawah grafik.

    Hasil Akhir: Pengurus koperasi kini bisa membaca peramalan bisnis yang matang secara instan.

3. Contoh Format Payload Data Saat Mengalir
A. Yang Dikirim Backend Utama ──> Ke AI Service (Python):
JSON

{
  "coop_no": "COOP-99",
  "forecast_range_days": 90,
  "current_inventory": [
    { "product_id": "P-01", "product_name": "Pupuk NPK", "product_qty": 450, "safety_stock_threshold": 100 }
  ],
  "sales_history": [
    { "trx_date": "2026-05-01", "trx_type": "OUT", "quantity": 12, "total_price": 720000 },
    { "trx_date": "2026-06-01", "trx_type": "OUT", "quantity": 15, "total_price": 900000 }
  ]
}

B. Yang Dikembalikan AI Service ──> Balik Ke Frontend (Via Backend):
JSON

{
  "stock_alerts": [
    { "status": "WARNING", "message": "⚠️ Peringatan: Produk [Pupuk NPK] diprediksi mendekati batas minimum aman dalam 45 hari jika pola penjualan stabil." }
  ],
  "demand_forecast": {
    "timeline": ["2026-08", "2026-09", "2026-10"],
    "predicted_quantities": [18, 22, 14]
  },
  "revenue_forecast": {
    "graph_points": [
      { "month": "2026-08", "predicted_revenue": 1080000 },
      { "month": "2026-09", "predicted_revenue": 1320000 }
    ],
    "ai_strategy_suggestion": "💡 Rekomendasi Finansial AI: Permintaan Pupuk NPK diprediksi memuncak di bulan September karena musim tanam. Naikkan pengadaan pasokan sebesar 20% untuk mengamankan momentum omzet."
  }
}

Alur (flow) ini memastikan performa dashboard aplikasi DesaHub Anda tetap responsif, aman dari celah SQL injection karena AI tidak menyentuh DB langsung, serta memberikan hasil analisis yang murni dinamis berbasis kecerdasan buatan!