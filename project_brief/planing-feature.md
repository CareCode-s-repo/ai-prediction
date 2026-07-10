# Hubungan Antara Stock Forecast vs Demand Forecast

Keduanya ibarat dua sisi dari satu koin logam. Stock Forecast (bagian 1) sebenarnya adalah hasil turunan dari Demand Forecast (bagian 2).

## Di mana letak kemiripannya?
- Sumber Data Sama: Keduanya sama-sama bergantung pada data transaction_sales dengan filter trx_type = 'OUT'. AI tidak bisa memprediksi kapan stok habis (Stock) atau berapa banyak yang akan dibeli orang (Demand) tanpa melihat histori seberapa cepat barang itu terjual ke konsumen di masa lalu.
- Proses Time-Series: Kedua fitur ini sama-sama menggunakan algoritma yang memproyeksikan sumbu waktu (trx_date) dan volume kuantitas (quantity) ke masa depan (1, 2, atau 3 bulan ke depan).

## Di mana letak perbedaannya?
Perbedaan terbesarnya ada pada variabel pembanding dan cara menampilkan informasi ke user:
Aspek | Tahap 2 - Bagian 1: Stock Alert Forecast | Tahap 2 - Bagian 2: Demand Forecast | 
Tujuan Fitur | Mencegah koperasi kehabisan barang (Out of Stock). | Mengoptimalkan momentum pasar untuk cari cuan (Maximize Revenue).
Logika AI | Hasil prediksi demand masa depan dikurangi dengan stok riil saat ini (product_qty). Jika hasilnya menembus batas safety_stock_threshold, picu alert. | Murni memprediksi grafik volume permintaan pasar ke depan, tanpa peduli stok di gudang saat ini ada berapa.
Bentuk Output | Teks Kondisional (Alert): Hanya muncul jika barang kritis. "Stok Beras diprediksi habis dalam 14 hari. | "Line Chart (Selalu Muncul): Grafik tren naik/turun kuantitas permintaan untuk 1-3 bulan ke depan.

## apa yang aka kita buat
1. TAHAP 1: Comparison Dashboard (Bulan Ini vs Bulan Kemarin)
Bagian ini belum membutuhkan model forecasting AI, melainkan murni kalkulasi agregasi data (Historical Analytics).
- Chart 1 (Stock Comparison): Backend menarik data mutasi dari transaction_stok atau mengomparasi total IN vs OUT dari transaction_sales bulan ini vs bulan lalu.
- Chart 2 (Demand Comparison): Menghitung total quantity dari transaction_sales dengan filter trx_type = 'OUT' yang dikelompokkan per bulan.
- Insight Teks Dinamis (Rule-Based Analytics): Anda bisa membuat fungsi sederhana di backend untuk menghasilkan teks otomatis bagi orang yang sulit baca chart:"Bulan ini penjualan Sembako naik 15% dibanding bulan lalu, didorong oleh tingginya pembelian Beras Premium.

2. TAHAP 2: Forecasting Dashboard (Filter 1, 2, 3 Bulan ke Depan)
Di sinilah Engine AI Python Anda bekerja penuh menggunakan data tabular yang Anda petakan di atas:
- Chart 1 Stock Forecast (Berdasarkan Poin 1 Anda): AI memprediksi laju OUT $\rightarrow$ dicocokkan dengan product_qty & safety_stock_threshold dari product_base $\rightarrow$ memicu teks alert tanggal kritis stok habis.
- Chart 2 Demand Forecast (Berdasarkan Poin 2 Anda): AI memproyeksikan tren kuantitas ke depan $\rightarrow$ dikirim dalam bentuk koordinat chart untuk digambar jadi grafik garis di frontend.
- Chart 3 Revenue Forecast (Berdasarkan Poin 3 Anda): AI memproyeksikan total nominal rupiah (total_price) $\rightarrow$ digambar jadi grafik finansial + teks saran dinamis jika trennya dideteksi menurun.