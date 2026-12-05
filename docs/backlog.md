# Product Backlog – Sistem Laundry (Agile / Scrum)

Format user story: *Sebagai [peran], saya ingin [fitur], agar [manfaat].*
Prioritas: MoSCoW. Estimasi: story points (1, 2, 3, 5, 8).

| ID | User Story | Prioritas | SP | Sprint | Status |
|----|-----------|-----------|----|--------|--------|
| US-01 | Pelanggan memesan laundry online (nama, HP, layanan, berat) | Must | 5 | 1 | Selesai (kerangka) |
| US-02 | Pemilik mencatat pesanan offline di toko | Must | 3 | 1 | Selesai (kerangka) |
| US-03 | Pelanggan melacak status cucian via kode pesanan | Must | 3 | 1 | Selesai (kerangka) |
| US-04 | Pemilik mengubah status cucian (diterima→selesai→diambil) | Must | 3 | 1 | Selesai (kerangka) |
| US-05 | Data pelanggan tersimpan & dikenali berdasarkan No. HP | Must | 3 | 1 | Selesai (kerangka) |
| US-06 | Hitung biaya otomatis (berat × harga/kg) | Must | 2 | 1 | Selesai (kerangka) |
| US-07 | Kode promo: persen, masa berlaku, kuota | Should | 5 | 2 | Selesai (kerangka) |
| US-08 | Pembayaran QRIS statis + konfirmasi lunas oleh pemilik | Must | 5 | 2 | Sebagian (konfirmasi manual) |
| US-09 | Pembayaran tunai dan konfirmasi lunas | Must | 2 | 2 | Selesai (kerangka) |
| US-10 | Laporan pendapatan harian & bulanan, per metode & sumber | Should | 5 | 2 | Selesai (kerangka) |
| US-11 | Notifikasi WhatsApp saat cucian selesai | Could | 5 | 3 | Belum |
| US-12 | Verifikasi QRIS otomatis (API payment gateway) | Could | 8 | 3 | Belum |
| US-13 | Export laporan ke Excel/PDF | Could | 3 | 3 | Belum |
| US-14 | Login aman & manajemen akun karyawan | Should | 3 | 3 | Dasar (login pemilik) |
| US-15 | Tampilan responsif Android (desain Figma) | Must | 5 | 2 | Dalam proses |

## Rencana Sprint (contoh 2 minggu per sprint)
- **Sprint 1** – Setup Django, model, pemesanan online/offline, status, biaya.
- **Sprint 2** – Promo, pembayaran (QRIS/tunai), laporan, desain UI di Figma, uji Android.
- **Sprint 3** – Notifikasi, fitur tambahan, deploy final, dokumentasi, presentasi.

## Ceremony
- Daily stand-up (15 menit), Sprint planning, Sprint review (demo ke dosen/pemilik), Retrospective.
- Papan Kanban: *To Do → In Progress → Review → Done* (bisa di GitHub Projects).

## Definition of Done
- Kode di-merge ke branch `main` lewat pull request.
- Berjalan tanpa error (`python manage.py check`), tampilan diuji di lebar layar HP (≈360–414px).
- Dokumentasi diperbarui.
