# AktivU — Sistem Informasi Kegiatan TAK & Simulasi IKK

Proyek Tugas-11 Mata Kuliah **Komputasi Awan dan Terdistribusi**  
**Kelompok:** SOKIN | **Kelas:** IF-48-10 | **Program Studi:** S1 Informatika, Universitas Telkom

---

## Arsitektur & Teknologi
Sesuai rancangan pada Tugas 9, Tugas 10, dan Tugas 11:
- **Front-End (`frontend/`):** HTML, CSS, dan Vanilla JavaScript (menggunakan tema `#D91E2A`, `#14171c`, `#2b2b2b` dan font `Segoe UI`) berkomunikasi ke Back-End menggunakan **HTTP Protocol (`fetch` REST API)**.
- **Back-End (`backend/`):** Python **Flask** REST API tanpa database (seluruh persistensi data sementara menggunakan **in-memory Python Dictionary / JSON**).
- **3 Entitas Utama (Full CRUD + Multi-Entity):**
  1. `mahasiswa` — Data akun dan profil mahasiswa/admin.
  2. `kegiatan` — Katalog kegiatan beserta bobot poin TAK.
  3. `kegiatan_tersimpan` — Relasi antara `mahasiswa` dan `kegiatan` beserta perhitungan akumulasi poin TAK & simulasi IKK.

---

## Struktur Direktori
```text
AktivU-Tugas11/
├── backend/
│   ├── app.py               # Server Flask REST API + In-Memory Dict Storage
│   └── requirements.txt     # Dependency Python (Flask)
├── frontend/
│   ├── index.html           # Antarmuka Beranda, Kegiatan Saya, Admin, Login & Register
│   ├── styles.css           # Styling (Main Color #D91E2A, Dark #14171c / #2b2b2b)
│   └── app.js               # Komunikasi HTTP (GET, POST, PUT, DELETE) ke Flask
└── README.md
```

---

## Cara Menjalankan Secara Lokal

### 1. Jalankan Back-End (Flask)
```bash
cd backend
pip install -r requirements.txt
python app.py
```
Server Back-End akan berjalan di `http://127.0.0.1:5000`.

### 2. Jalankan Front-End (Static Web)
Buka terminal baru:
```bash
cd frontend
python -m http.server 8000
```
Lalu buka browser dan kunjungi `http://127.0.0.1:8000`.

### Akun Demo
- **Mahasiswa:** NIM `1030126001` | Sandi `password123`
- **Admin:** NIM `admin001` | Sandi `admin123`

---

## Daftar Endpoint HTTP API

| Method | Endpoint | Keterangan |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Cek status server & jumlah data in-memory |
| `POST` | `/api/auth/register` | Pendaftaran akun mahasiswa baru |
| `POST` | `/api/auth/login` | Login menggunakan NIM atau email |
| `GET` | `/api/mahasiswa` | Membaca seluruh data mahasiswa |
| `PUT` / `DELETE` | `/api/mahasiswa/<nim>` | Memperbarui / menghapus profil mahasiswa |
| `GET` | `/api/kegiatan` | Membaca katalog kegiatan (mendukung query `q`, `jenis`, `kategori`, `sumber`, `kampus`) |
| `POST` | `/api/kegiatan` | Menambahkan kegiatan baru |
| `PUT` / `DELETE` | `/api/kegiatan/<id>` | Mengubah / menghapus kegiatan |
| `GET` | `/api/saved?nim=<nim>` | Membaca kegiatan tersimpan (join 3 entitas) + simulasi poin TAK & IKK |
| `POST` | `/api/saved` | Menyimpan kegiatan ke daftar mahasiswa |
| `PUT` | `/api/saved/<saved_id>` | Verifikasi status klaim (`Baru` / `Disetujui` / `Ditolak`) |
| `DELETE` | `/api/saved/<saved_id>` | Menghapus kegiatan dari daftar tersimpan |
