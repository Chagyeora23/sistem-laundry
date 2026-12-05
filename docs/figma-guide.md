# Panduan UI/UX di Figma

## 1. Setup file
- Buat file Figma: `Sistem Laundry`.
- Frame: **Android (360 × 800)** atau Pixel 7 (412 × 915). Gunakan auto layout.
- Grid: 4 kolom, margin 16 px, gutter 12 px.

## 2. Design tokens
| Token | Nilai |
|-------|-------|
| Primary | #1E88E5 |
| Background | #F4F7FB |
| Teks | #1F2937 (muted #6B7280) |
| Sukses | #2E7D32 |
| Peringatan | #F9A825 |
| Font | Roboto / system (Sans) – 15 px body, 18 px judul |
| Radius | 12 px kartu, 10 px tombol |

## 3. Daftar layar (sesuai backlog)
1. **Beranda Pelanggan** – form pesan online (nama, HP, alamat, layanan, berat, kode promo, pembayaran).
2. **Pembayaran QRIS** – tampilkan QR statis + tombol "Kirim bukti".
3. **Lacak Pesanan** – timeline status: Diterima → Dicuci → Dikeringkan → Disetrika → Selesai → Diambil.
4. **Login Pemilik**.
5. **Dashboard Pemilik** – ringkasan pemasukan, filter chip status, daftar pesanan.
6. **Catat Pesanan Toko** – form sama dengan online, tanpa QRIS box.
7. **Detail Pesanan** – rincian biaya, ubah status, konfirmasi lunas.
8. **Laporan** – kartu pendapatan harian/bulanan, pie/bar per metode.

## 4. Komponen
- Button primary / ghost / success, Input, Chip filter, Card pesanan, Badge status (biru = proses, hijau = lunas, kuning = belum lunas), Bottom navigation (4 item).

## 5. Alur kerja
1. Desain low-fidelity per layar (1–2 hari).
2. Prototype interaktif (Figma Prototype) untuk alur pesan online dan pemilik.
3. Uji usability ringan dengan 3–5 orang (catat kesulitan).
4. Serahkan ke developer: gunakan Dev Mode; nilai CSS ada di `templates/base.html` (variabel `:root`).
5. Iterasi di Sprint 2 sesuai hasil uji.

## 6. Ekspor
- Simpan link Figma di README agar dosen/penguji bisa melihat.
