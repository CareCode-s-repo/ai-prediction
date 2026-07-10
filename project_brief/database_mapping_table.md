# Database Mapping Table - Digital Cooperatives App (Updated for AI Forecasting)

## 1. Tabel Koperasi
- **Table Name** : cooperative_base
- **Description** : Data Seluruh Koperasi

| Column Name | Data Type | Key | Not Null | Comment / Description |
| ------ | ------ | ------ | ------ | ------ |
| coop_no | VARCHAR (50) | PK | Not Null | ID Koperasi |
| name | VARCHAR (100) | | Not Null | Nama Koperasi |
| address | VARCHAR (100) | | Not Null | Alamat Koperasi |
| contact | VARCHAR (20) | | | No Whatsapp / No Handphone Koperasi |
| email | VARCHAR (50) | | | Email Koperasi |
| latitude | NUMBER (10,8) | | | Koordinat Garis Lintang (Latitude) untuk Peta |
| longitude | NUMBER (11,8) | | | Koordinat Garis Bujur (Longitude) untuk Peta |

---

## 2. Tabel Akun Pengguna
- **Table Name** : user_base
- **Description** : Data Seluruh User Akun Koperasi

| Column Name | Data Type | Key | Not Null | Comment / Description |
| ------ | ------ | ------ | ------ | ------ |
| user_no | VARCHAR (50) | PK | Not Null | ID User |
| coop_no | VARCHAR (50) | | Not Null | ID Koperasi |
| status | VARCHAR (3) | | Not Null | Status User (1 - Active, 2 - Non Active) |
| name | VARCHAR (50) | | Not Null | Nama Lengkap |
| contact | VARCHAR (20) | | | No Whatsapp / No Handphone Pribadi |
| email | VARCHAR (50) | | | Email Pribadi |
| password | VARCHAR (250) | | | Password Hash |

---

## 3. Tabel Data Produk
- **Table Name** : product_base
- **Description** : Data Persediaan Produk di Koperasi (Diperbarui untuk Fitur AI Commodity Stock Alert)

| Column Name | Data Type | Key | Not Null | Comment / Description |
| ------ | ------ | ------ | ------ | ------ |
| product_id | VARCHAR (50) | PK | Not Null | ID Product |
| product_name | VARCHAR (100) | | Not Null | Nama Produk |
| coop_no | VARCHAR (50) | | Not Null | ID Koperasi |
| product_cat | VARCHAR (50) | | | Kategori Produk |
| product_qty | NUMBER (15,2) | | | Jumlah Stock Saat Ini |
| product_unit | VARCHAR (20) | | | Satuan Ukuran (pcs, kg, dll) |
| product_price | NUMBER (15,2) | | | Harga Jual Per Unit |
| safety_stock_threshold | NUMBER (15,2) | | Not Null | Batas minimum aman stok. Jika `product_qty` di bawah nilai ini, AI memicu teks rekomendasi tanggal habis |
| update_at | TIMESTAMP | | | Tanggal Update Terakhir |

---

## 4. Tabel Request Kerjasama
- **Table Name** : request_base
- **Description** : Data Request Produk Antar Koperasi

| Column Name | Data Type | Key | Not Null | Comment / Description |
| ------ | ------ | ------ | ------ | ------ |
| request_id | VARCHAR (50) | PK | Not Null | Request ID |
| from_coop | VARCHAR (50) | | Not Null | Koperasi Peminta (Requester) |
| to_coop | VARCHAR (50) | | Not Null | Koperasi Penyedia (Provider) |
| product_id | VARCHAR (50) | | Not Null | Produk yang di-request |
| quantity | NUMBER (15,2) | | | Jumlah yang di-request |
| reason | VARCHAR (250) | | | Alasan Kebutuhan |
| status | VARCHAR (50) | | | Status: NEW, APPROVED, REJECTED, SHIPPING, COMPLETED |
| qr_code | VARCHAR (50) | | | Nama File / Token QR Code (Setelah Approved) |
| approved_at | TIMESTAMP | | | Waktu disetujui penyedia |
| rejected_at | TIMESTAMP | | | Waktu ditolak penyedia |
| created_at | TIMESTAMP | | | Waktu pengajuan request |
| updated_at | TIMESTAMP | | | Waktu update terakhir |

---

## 5. Tabel Pelacakan Pengiriman
- **Table Name** : shipment_base
- **Description** : Data Shipment Pelacakan Produk

| Column Name | Data Type | Key | Not Null | Comment / Description |
| ------ | ------ | ------ | ------ | ------ |
| shipment_id | VARCHAR (50) | PK | Not Null | Shipment ID |
| request_id | VARCHAR (50) | | Not Null | Request ID |
| qr_code | VARCHAR (50) | | Not Null | Kode/Nama QR Code |
| status | VARCHAR (50) | | | Status: SHIPPED, DELIVERED |
| shipped_at | TIMESTAMP | | | Waktu Koperasi A scan QR sebelum dikirim |
| shipped_user_no | VARCHAR (50) | | | User Koperasi A yang melakukan scan kirim |
| received_at | TIMESTAMP | | | Waktu Koperasi B scan QR setelah sampai |
| received_user_no | VARCHAR (50) | | | User Koperasi B yang melakukan scan terima |
| created_at | TIMESTAMP | | | Waktu Pembuatan Record |
| updated_at | TIMESTAMP | | | Waktu Update Terakhir |

---

## 6. Tabel Log Mutasi Stok
- **Table Name** : transaction_stok
- **Description** : Riwayat Perubahan Mutasi Stok Koperasi

| Column Name | Data Type | Key | Not Null | Comment / Description |
| ------ | ------ | ------ | ------ | ------ |
| trx_id | VARCHAR (50) | PK | Not Null | Transaction ID |
| coop_no | VARCHAR (50) | | | Koperasi ID |
| product_id | VARCHAR (50) | | | Produk ID |
| request_id | VARCHAR (50) | | | Request ID Terkait |
| trx_type | VARCHAR (10) | | | Tipe Mutasi: IN (Masuk) / OUT (Keluar) |
| quantity | NUMBER (15,2) | | | Jumlah Kuantitas Mutasi |

---

## 7. Tabel Transaksi Penjualan & Pembelian (Untuk Demand & Revenue Chart Forecast)
- **Table Name** : transaction_sales
- **Description** : Histori Penjualan ke Konsumen (OUT untuk basis Demand/Revenue) dan Belanja Pasokan (IN)

| Column Name | Data Type | Key | Not Null | Comment / Description |
| ------ | ------ | ------ | ------ | ------ |
| sales_id | VARCHAR (50) | PK | Not Null | Sales Transaction ID |
| coop_no | VARCHAR (50) | | Not Null | ID Koperasi |
| product_id | VARCHAR (50) | | Not Null | ID Produk |
| trx_type | VARCHAR (10) | | Not Null | Tipe Transaksi: IN (Beli/Restock) / OUT (Jual ke Konsumen) |
| quantity | NUMBER (15,2) | | Not Null | Jumlah Produk Terjual/Beli (Digunakan AI untuk Demand Line Chart) |
| price | NUMBER (15,2) | | Not Null | Harga Satuan (Beli jika IN, Jual jika OUT) |
| total_price | NUMBER (15,2) | | Not Null | Total Nilai Transaksi (quantity * price. Digunakan AI untuk Revenue Line Chart) |
| trx_date | TIMESTAMP | | Not Null | Waktu & Tanggal Transaksi (Sumbu X pada Chart Forecast) |

---

## 8. Tabel Notifikasi
- **Table Name** : notifikasi_base
- **Description** : Data Notifikasi Dashboard Koperasi

| Column Name | Data Type | Key | Not Null | Comment / Description |
| ------ | ------ | ------ | ------ | ------ |
| notif_id | VARCHAR (50) | PK | Not Null | Notification ID |
| coop_no | VARCHAR (50) | | | Koperasi ID Penerima |
| title | VARCHAR (150) | | | Judul Notifikasi |
| message | VARCHAR (255) | | | Pesan Notifikasi |
| reference_type | VARCHAR (50) | | | Type : Request / Shipment |
| reference_id | VARCHAR (50) | | | ID Request atau Shipment terkait |

---

## 9. Tabel Aturan Rekomendasi AI (Baru)
- **Table Name** : ai_revenue_rules
- **Description** : Basis data referensi saran teks untuk perbaikan performa finansial jika grafik revenue dideteksi menurun oleh model AI.

| Column Name | Data Type | Key | Not Null | Comment / Description |
| ------ | ------ | ------ | ------ | ------ |
| rule_id | VARCHAR (50) | PK | Not Null | Rule ID |
| product_cat | VARCHAR (50) | | Not Null | Kategori Produk target (misal: Sembako, Pupuk) |
| condition_type | VARCHAR (50) | | Not Null | Indikator pemicu (Contoh: 'REVENUE_DROP', 'LOW_DEMAND') |
| suggest_template | VARCHAR (255) | | Not Null | Teks rekomendasi solusi bisnis yang dikirimkan ke frontend |