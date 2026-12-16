# Standar Struktur Folder Kerja (`Project_AI`)

Dokumen ini menetapkan standar struktur folder kerja produksi konten & validasi UAT untuk proyek akun pribadi (`@aa.rheev`) sebelum pembangunan aplikasi **PADE**.

> **Alur Baku Produksi:**  
> `01_references` (Inspirasi) → `02_assets` (Bahan Mentah) → `03_process` (Brief, Skrip, Render Sementara) → `04_output` (Hasil Final Siap Tayang) → `05_integrations` (Upload/MCP) → `06_analytics` (Evaluasi UAT)

---

## 1. Peta Folder Standar

```text
Project_AI/
├── README.md                              # Panduan standar folder & penamaan file
│
├── 01_references/                         # 1. REFERENSI & BENCHMARK
│   ├── videos/                            # Kumpulan video referensi (hook, transisi, pacing)
│   ├── visuals/                           # Referensi layout carousel, thumbnail, color palette
│   └── audio/                             # Referensi mood/tempo musik & audio
│
├── 02_assets/                             # 2. BAHAN MENTAH (RAW ASSETS — JANGAN SIMPAN OUTPUT DI SINI)
│   ├── photos/                            # Foto mentah (IMG_*, potret, perangkat keras, ruang kerja)
│   ├── videos/                            # Rekaman klip video mentah (VID_*)
│   ├── audio/                             # Voiceover mentah, SFX, atau backsound sumber
│   └── brand/                             # Logo, font kustom, panduan warna/watermark
│
├── 03_process/                            # 3. PROSES PRODUKSI (WORK IN PROGRESS)
│   ├── agents/                            # Spesifikasi & prompt lengkap AI Agent kurator/produksi
│   ├── briefs/                            # Ide konten, skrip detik-per-detik, draft caption & hashtag
│   ├── scripts/                           # Script otomasi render (Python / PowerShell)
│   └── staging/                           # Folder sementara render (scene clip, overlay PNG, preview JPG, wav)
│       ├── reel_motivasi_raw/
│       ├── reel_motivasi_60s/
│       └── reel_shortcut_35s/
│
├── 04_output/                             # 4. OUTPUT (DIPISAH ANTARA REVIEW vs SUDAH TAYANG)
│   ├── 01_for_review/                     # Output baru siap dievaluasi / QC sebelum publish
│   │   ├── reels/                         # Video vertikal 9:16 menunggu review (.mp4)
│   │   ├── carousels/                     # Carousel 4:5 menunggu review
│   │   └── images/                        # Single image menunggu review
│   └── 02_published/                      # Arsip final konten yang SUDAH TAYANG / PUBLISH
│       ├── reels/                         # Penanda bahwa Reels sudah terbit di platform
│       ├── carousels/                     # Penanda bahwa Carousel sudah terbit di platform
│       └── images/                        # Penanda bahwa Image sudah terbit di platform
│
├── 05_integrations/                       # 5. INTEGRASI & OTOMASI PLATFORM
│   └── mcp_instagram/                     # Server MCP lokal Meta Instagram Graph API (server.py)
│
└── 06_analytics/                          # 6. ANALITIK & LOG UAT
    └── uat_instagram_log.md               # Catatan metrik (+24j, +7h, +30h) & keputusan Go/No-Go PADE
```

---

## 2. Aturan Penamaan & Penempatan File

1. **Jangan mencampur tahap:**
   - Video referensi eksternal masuk ke `01_references/videos/` — bukan ke `02_assets/`.
   - Bahan mentah (`IMG_*`, `VID_*`) tetap di `02_assets/` tanpa ditimpa.
   - File sementara hasil proses render (`overlay_*.png`, `scene_*.mp4`, `preview_*.jpg`, `concat.txt`) selalu masuk `03_process/staging/<nama_proyek>/` — **dilarang menaruh cache atau script di `04_output/`**.
   - Semua hasil render baru **wajib masuk ke `04_output/01_for_review/`** untuk dievaluasi terlebih dahulu — **dilarang masuk langsung ke `04_output/02_published/`**.
   - File baru dipindahkan dari `01_for_review/` ke `04_output/02_published/` **setelah benar-benar tayang/publish** di platform, lalu dicatat link dan tanggal tayangnya di `06_analytics/uat_instagram_log.md`.
2. **Konvensi Nama Folder & File:**
   - Gunakan huruf kecil dan garis bawah (`snake_case`), tanpa spasi dan tanpa typo (contoh: `01_references`, bukan `Refferen`).
   - Gunakan prefiks urutan alur (`01_` s.d. `06_`) agar urutan kerja selalu tampil sistematis.
   - Penamaan output disarankan mengikuti pola: `<format>_<topik>_<versi/durasi>.<ext>` (contoh: `reel_it_shortcut_windows_35s.mp4`).
3. **Keamanan:**
   - Jangan pernah menyimpan password, OTP, atau token API (`INSTAGRAM_ACCESS_TOKEN`) di dalam folder `Project_AI/` maupun file Markdown/script mana pun. Simpan hanya di konfigurasi lokal mesin di luar repository.
