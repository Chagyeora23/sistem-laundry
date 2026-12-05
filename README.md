# Sistem Laundry (Django)

Aplikasi web responsif untuk Android: pemesanan online, pencatatan pesanan toko, data pelanggan, status cucian, hitung biaya, pembayaran tunai/QRIS, kode promo, dan laporan.

## Fitur
- Pesan online (pelanggan) & catat pesanan toko (pemilik)
- Data pelanggan otomatis berdasarkan No. HP
- Status cucian & pelacakan dengan kode pesanan
- Hitung biaya otomatis + kode promo (persen, masa berlaku, kuota)
- Pembayaran tunai & QRIS (konfirmasi lunas oleh pemilik)
- Laporan pendapatan harian/bulanan
- Dokumen agile: `docs/backlog.md`; desain UI: `docs/figma-guide.md`

## Jalankan Lokal
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
python manage.py makemigrations core
python manage.py migrate
python manage.py createsuperuser  # akun pemilik
python manage.py runserver
```
Buka `http://127.0.0.1:8000`. Login pemilik di `/accounts/login/`.

Untuk menambah layanan & kode promo, gunakan `/admin/` (Service, Promo).

## Push ke GitHub
```bash
git init
git add .
git commit -m "Initial commit: sistem laundry"
git branch -M main
git remote add origin https://github.com/USERNAME/sistem-laundry.git
git push -u origin main
```

## Deploy Gratis (contoh: Render)
1. Buat **PostgreSQL** gratis di Render → salin *Internal Database URL*.
2. Buat **Web Service** dari repo GitHub.
   - Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
   - Start command: `gunicorn laundry.wsgi`
3. Environment variables:
   - `DJANGO_SECRET_KEY` = kunci acak panjang
   - `DJANGO_DEBUG` = `0`
   - `DJANGO_ALLOWED_HOSTS` = `namaapp.onrender.com`
   - `DJANGO_CSRF_ORIGINS` = `https://namaapp.onrender.com`
   - `DATABASE_URL` = URL PostgreSQL dari langkah 1
   - `QRIS_IMAGE_URL` = link gambar QRIS toko (opsional)
4. Setelah deploy, jalankan `createsuperuser` lewat Shell Render.

> Catatan: untuk MySQL gratis, pakai `DATABASE_URL=mysql://user:pass@host:port/db` dan install `mysqlclient` (ubah `requirements.txt`).

## Catatan Pengembangan
- Pembayaran QRIS saat ini **manual**: pemilik cek mutasi lalu klik "Konfirmasi Lunas". Verifikasi otomatis ada di backlog (US-12).
- Ganti `SECRET_KEY` dan jangan commit `.env`.
- Tambahkan unit test di `core/tests.py` untuk perhitungan biaya dan promo sebagai bagian Definition of Done.
