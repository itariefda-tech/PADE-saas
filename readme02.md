# PERSONAL AI DIGITAL EMPIRE (PADE) — PRE-BUILD UAT & VALIDATION PLAN

| Atribut | Keterangan |
| :--- | :--- |
| **Dokumen** | `readme02.md` |
| **Versi** | `1.0.0` |
| **Status** | Active UAT Gate (Pra-Implementasi Aplikasi PADE) |
| **Referensi Arsitektur** | [README.md](README.md), [BLUEPRINT.md](BLUEPRINT.md), [ROADMAP.md](ROADMAP.md) |
| **Referensi Operasional IG** | [roadmap_instagram_master-configuration.md](roadmap_instagram_master-configuration.md) |
| **Objek Uji Utama (Pilot Account)** | Akun Pribadi Pemilik — Instagram `@aa.rheev` (*Arief Dharmaa*) |
| **Prinsip Pengujian** | **Prove Value on Personal Account First — No Proven Growth, No PADE Build** |

---

## 1. Tujuan Dokumen & Aturan Gerbang Keputusan (Go / No-Go Gate)

Repository **PADE (Personal AI Digital Empire)** dirancang untuk dibangun sebagai ekosistem aplikasi multi-agent, multi-identitas, dan multi-platform yang siap berkembang menuju SaaS sebagaimana dijelaskan dalam [README.md](README.md), [BLUEPRINT.md](BLUEPRINT.md), dan [ROADMAP.md](ROADMAP.md).

**Namun, sebelum memulai pembangunan aplikasi PADE (Phase 0 s.d. Phase 12 di `ROADMAP.md`), sistem, agent, dan alur kerja AI wajib melalui UJI KEMAMPUAN NYATA (User Acceptance Test / UAT) terlebih dahulu.**

### Aturan Mutlak Sebelum Melanjutkan Pembangunan PADE

1. **Uji pada Kasus Nyata (Real Account Proof):** Kemampuan AI dalam meriset, memproduksi konten, mengelola akun, menerbitkan postingan/video, membaca analitik, dan mengoptimalkan performa **media sosial serta streaming** harus dibuktikan langsung pada **proyek akun pribadi pemilik**, bukan sekadar simulasi atau *dummy data*.
2. **Urutan Pembuktian:** Uji UAT dimulai dari **Instagram pribadi (`@aa.rheev`) terlebih dahulu** (pembuatan konten, posting Feed/Carousel, dan Reels), lalu setelah terbukti berhasil baru diperluas ke **kanal streaming & video** (YouTube Shorts, YouTube Channel/Live, dan platform terkait lainnya).
3. **Keputusan Keras (`GO` vs `NO-GO`):**
   - **PASS (`GO`):** Jika pendekatan AI-assisted content production, publishing, manajemen interaksi, dan optimasi berbasis data terbukti menghasilkan peningkatan terukur pada akun pribadi, maka pembangunan aplikasi **PADE** dilanjutkan sesuai [BLUEPRINT.md](BLUEPRINT.md) dan [ROADMAP.md](ROADMAP.md).
   - **FAIL (`NO-GO`):** **Jika uji kemampuan ini tidak berhasil mengoptimalkan akun pribadi secara nyata, maka proyek TIDAK AKAN BERLANJUT membuat aplikasi PADE.**

> **Inti Prinsip:** Jangan membangun platform SaaS untuk membantu orang lain mengembangkan aset digital sebelum metode dan mesin produksinya terbukti berhasil pada satu akun nyata milik sendiri.

---

## 2. Hubungan `readme02.md` dengan Dokumentasi PADE Lainnya

```text
README.md (Visi & Ruang Lingkup PADE)
   │
   ├── BLUEPRINT.md (Arsitektur Teknis Modular Monolith & Multi-Agent)
   │
   ├── ROADMAP.md (Phase 0 – Phase 12 Pembangunan Aplikasi PADE)
   │
   └── readme02.md  ◀── [GERBANG UAT WAJIB SEBELUM PHASE 0]
          │
          ├── Tahap 1: UAT Instagram Akun Pribadi (@aa.rheev)
          │      └─ Referensi SOP: roadmap_instagram_master-configuration.md
          │      └─ Proof of Work: Project_AI/ (01_references, 02_assets, 03_process, 04_output, 05_integrations, 06_analytics)
          │
          ├── Tahap 2: UAT Ekspansi Streaming & Video (YouTube / Live / Shorts)
          │
          └── Gate Review: PASS ──▶ Lanjut Build Aplikasi PADE (ROADMAP Phase 0+)
                           FAIL ──▶ Hentikan Pembangunan Aplikasi PADE
```

Dengan skema ini, seluruh eksperimen pada `Project_AI/` dan akun pribadi bukan pekerjaan terpisah, melainkan **validasi lapangan langsung** terhadap modul inti PADE (*Content Intelligence*, *Content Production*, *Media Management*, *Publishing*, *Engagement*, dan *Analytics*).

---

## 3. Baseline Awal Proyek Akun Pribadi (Pilot Instagram: `@aa.rheev`)

Sebelum pengoptimalan UAT dijalankan, kondisi awal akun dicatat sebagai titik pembanding objektif:

| Parameter | Nilai Baseline (15 Desember 2026) | Catatan Evaluasi Awal |
| :--- | :--- | :--- |
| **Platform & Handle** | Instagram `@aa.rheev` (*Arief Dharmaa*) | Status akun sudah *Professional (Creator/Business)* dengan *Professional dashboard* aktif |
| **Positioning Bio** | `IT Consultant & HRIS Builder` · `Tips teknologi, kerja sehat & produktivitas` · `feira.my.id` | Positioning sudah jelas, link aktif tersedia |
| **Jumlah Post / Followers / Following** | `10` posts · `100` followers · `246` following | Akun sempat jeda panjang (Mei 2025 → Desember 2026) sebelum aktif kembali |
| **Views (30 Hari Terakhir)** | `105` total views (`61%` Followers, `39%` Non-followers) · `65` viewers | `65.6%` berasal dari Reels, `34.4%` dari Posts |
| **Interactions (30 Hari Terakhir)** | `2` total interactions (`2` accounts engaged, `0` komentar) | Rasio interaksi dan komentar masih sangat rendah |
| **Profile Visits (30 Hari)** | `3` kunjungan profil | Perlu penguatan *hook*, *value*, dan CTA |
| **Temuan Kualitas Konten** | 4 post Des 2026 sudah fokus IT/Wellbeing; 2 reel Mei 2025 masih motivasi umum (`#shortsfeed`) | Hook baris pertama masih terlalu umum; frekuensi upload awal terlalu rapat (4 post dalam 3 hari); pilar teknis IT praktis/HRIS belum optimal |

---

## 4. Rancangan UAT Step-by-Step (Fokus Instagram Terlebih Dulu)

Pengujian dibagi ke dalam **7 tahapan berurutan (UAT-0 s.d. UAT-6)**. Setiap tahap memiliki langkah operasional, keluaran nyata (*deliverable*), dan kriteria lulus (*acceptance criteria*).

### UAT-0 — Audit Baseline, Keamanan, & Fondasi Integrasi Akun
**Tujuan:** Memastikan akun aman, terkonfigurasi standar profesional, dan siap dioperasikan oleh AI secara terkontrol (*Human-in-the-Loop*).

**Langkah Kerja:**
1. Terapkan checklist keamanan dan profil dari [roadmap_instagram_master-configuration.md](roadmap_instagram_master-configuration.md) (Phase 0, 1, 2, 7, 9): pastikan 2FA aktif, kontak pemulihan valid, privasi terbuka (*Public*), dan **tidak ada password/token disimpan di repository Git**.
2. Rapikan visual & relevansi profil: evaluasi apakah konten lama di luar positioning baru (seperti reel Mei 2025 bertopik umum dengan hashtag lintas platform `#shortsfeed`) perlu diarsipkan agar feed konsisten.
3. Siapkan jalur eksekusi agent:
   - **Jalur Interaktif (Browser Subagent / HITL):** Digunakan untuk audit visual langsung, penyiapan draf unggahan, dan pemeriksaan tampilan akhir sebelum tombol **Share** ditekan oleh pemilik.
   - **Jalur Otomasi Resmi (MCP Server `instagram-graph`):** Berkas [Project_AI/05_integrations/mcp_instagram/server.py](Project_AI/05_integrations/mcp_instagram/server.py) disambungkan melalui kredensial Meta Instagram Graph API (`INSTAGRAM_USER_ID` & `INSTAGRAM_ACCESS_TOKEN` di konfigurasi lokal mesin) untuk membaca profil, daftar postingan, *insights*, komentar, dan publikasi via URL.

**Acceptance Criteria UAT-0:**
- Baseline tercatat rapi dan dapat diaudit ulang.
- Akses agent berjalan aman tanpa menyimpan rahasia di source code.

---

### UAT-1 — Penetapan Pilar Konten, Strategi Hook, & Kalender Uji
**Tujuan:** Mengubah keahlian pemilik menjadi rencana konten yang tajam, konsisten, dan relevan dengan audiens target.

**Langkah Kerja:**
1. Tetapkan fokus pilar konten bertahap:
   - **Tahap Uji Awal (Murni IT & Produktivitas Teknis):** Tips IT praktis harian, efisiensi kerja di laptop/Windows, keamanan siber dasar, dan kerja sehat pekerja IT.
   - **Tahap Uji Lanjutan (Setelah pilar IT stabil):** Studi kasus & edukasi *IT Consulting* serta *HRIS Builder* yang terhubung ke portofolio (`feira.my.id`).
2. Standarisasi format konten untuk pengujian algoritma:
   - **Reels Informatif (20–35 detik):** Untuk *Non-follower Reach*, *Views*, dan *Shares*.
   - **Reels Panduan / Tutorial (30–50 detik):** Untuk *Watch Time*, *Saves*, dan pembuktian keahlian praktis.
   - **Carousel Edukasi 4:5 (6–8 slide):** Untuk *Saves*, kedalaman materi, dan *Trust*.
3. Terapkan formula **Hook-First**:
   - Baris/detik pembuka memicu rasa ingin tahu atau menyentuh masalah spesifik (contoh pola uji: *"Tahukah kamu...?"* seperti pada paket konten IT #1–#9).
   - Gunakan struktur caption ringkas: **Hook (1–2 baris) → Poin Nilai Inti → CTA spesifik (simpan / komentar / bagikan) → 5–7 hashtag niche relevan** (tanpa hashtag platform lain).
4. Atur ritme publikasi agar tidak saling kanibal: **3 kali per minggu** (jeda 48–72 jam antar unggahan) selama minimal **2–4 minggu siklus uji** (6–12 konten terbit).

**Acceptance Criteria UAT-1:**
- Tersedia minimal 6–12 antrean brief konten terstruktur (gabungan Carousel + Reels Informatif + Reels Panduan).
- Setiap konten memiliki target metrik utama sebelum diproduksi.

---

### UAT-2 — Pipeline Produksi Konten & Standar Visual (`Project_AI/`)
**Tujuan:** Membuktikan AI + skrip lokal mampu memproduksi aset konten yang layak tayang dengan cepat, konsisten, dan beridentitas visual khas `@aa.rheev`.

**Langkah Kerja:**
1. Manfaatkan bahan mentah dari `Project_AI/02_assets/` (`photos/`, `videos/`, `audio/`, `brand/`), video referensi di `Project_AI/01_references/`, dan agent/skrip/brief proses di `Project_AI/03_process/` (`agents/`, `briefs/`, `scripts/`, `staging/`). Setiap hasil render baru masuk terlebih dahulu ke `Project_AI/04_output/01_for_review/` untuk dievaluasi, dan baru dipindahkan ke `Project_AI/04_output/02_published/` setelah resmi tayang. Standar lengkap folder kerja terdokumentasi di [Project_AI/README.md](Project_AI/README.md).
2. Terapkan standar kualitas visual & audio UAT:
   - **Rasio & Resolusi:** `1080×1350` (4:5) untuk Carousel/Feed dan `1080×1920` (9:16, 30 fps, H.264 + AAC) untuk Reels.
   - **Identitas & Estetika Visual:** Palet konsisten (*Navy*, *Amber*, *White*), tipografi terbaca di zona aman (*safe zone*), overlay/filter warna yang seragam (misal overlay biru opacity 40% atau efek siluet pada foto pemilik agar tidak monoton/terlalu polos), serta animasi gerak halus (*Ken Burns* / *keycap* / indikator progres).
   - **Audio & Backsound:** Sesuai jenis video — *ambient tech/lo-fi* untuk video informatif dan *upbeat tech groove* (95–115 BPM) untuk video panduan; bila memakai *voiceover*, jaga keseimbangan level suara agar narasi tetap dominan.
3. Lakukan **Pre-Publish Quality Check** sebelum jadwal tayang:
   - Cek ejaan teks di layar, keterbacaan di layar HP, dan kesesuaian hook 3 detik pertama.
   - Pastikan tidak ada klaim teknis/kesehatan yang menyesatkan.

**Acceptance Criteria UAT-2:**
- Minimal 1 paket Carousel dan 2 paket Reels (Informatif & Panduan) berhasil dirender bersih dengan preview terverifikasi sebelum unggah.
- Waktu produksi per konten jauh lebih efisien dibanding pengerjaan manual penuh.

---

### UAT-3 — Eksekusi Posting Feed/Carousel & Reels di Instagram
**Tujuan:** Menguji proses publikasi nyata (draf hingga terbit) pada akun `@aa.rheev` secara disiplin sesuai jadwal.

**Langkah Kerja:**
1. **Batch Uji Awal (Minggu 1–2):**
   - **Uji Reels Panduan #1 (Target #7):** *4 Shortcut Windows Penghemat Waktu* ([reel_it_shortcut_windows_35s.mp4](Project_AI/04_output/02_published/reels/reel_it_shortcut_windows_35s.mp4)) — hook *"Tahukah kamu..."*, caption ringkas, dan CTA pertanyaan komentar.
   - **Uji Feed / Carousel #1:** Konten panduan atau checklist teknis IT yang mendorong *Save*.
   - **Uji Reels Panduan/Informatif #2 (Target #8):** *Cara Cek Link Phishing dalam 5 Detik* — memancing *Share* ke rekan kerja/keluarga.
   - **Uji Reels Informatif #3:** Topik keamanan/produktivitas IT (mis. *Backup 3-2-1* atau *Dampak Menunda Update Sistem*).
2. **Mekanisme Publikasi & Persetujuan:**
   - Setiap konten disiapkan terlebih dahulu sebagai draf lengkap (media + rasio 9:16/4:5 + cover frame + caption + tag/hashtag).
   - **Human Approval Gate:** Pemilik meninjau tampilan final dan menyetujui sebelum konten resmi diterbitkan (*Share* di browser atau `ig_publish_post` via MCP setelah token Meta aktif).
3. Catat tanggal, jam tayang, format, jenis hook, dan tujuan setiap postingan di log eksperimen UAT.

**Acceptance Criteria UAT-3:**
- Seluruh postingan uji (Feed/Carousel & Reels) terbit mulus tanpa pelanggaran kebijakan, tanpa salah crop, dan dengan caption/hashtag yang rapi.

---

### UAT-4 — Manajemen Engagement & Komunitas
**Tujuan:** Membuktikan sistem mampu menjaga interaksi nyata dengan audiens, bukan sekadar "posting lalu ditinggal".

**Langkah Kerja:**
1. Pantau komentar dan DM pada jam-jam awal setelah posting (*golden window*) serta harian via Instagram UI / MCP (`ig_list_comments`).
2. Siapkan draf balasan komentar yang autentik, ramah, dan memancing diskusi lanjutan (bukan balasan robotik/spam), lalu kirim setelah disetujui pemilik (`ig_reply_comment`).
3. Uji penggunaan CTA berbasis respons (mis. *"Komen nomor berapa yang baru kamu tahu?"* atau *"Mau checklist-nya?"*) dan ukur apakah benar-benar memicu komentar/DM.
4. Terapkan moderasi dasar untuk komentar spam/phishing.

**Acceptance Criteria UAT-4:**
- 100% komentar relevan mendapat respons bermakna dalam target waktu (<24 jam).
- Terjadi peningkatan interaksi aktif dibandingkan baseline (`2` total interactions, `0` komentar).

---

### UAT-5 — Audit Insights, Evaluasi Data, & Optimasi Iteratif
**Tujuan:** Mengukur apakah strategi yang dijalankan benar-benar menaikkan performa akun dan memberi arah perbaikan berbasis data.

**Langkah Kerja:**
1. Ambil snapshot metrik setiap konten pada **+24 jam**, **+7 hari**, dan agregat **30 hari** menggunakan *Professional dashboard* dan/atau `ig_get_post_insights`:
   - *Views / Reach* & persentase *Non-follower Reach*
   - *Watch Time / Average View Duration* (untuk Reels)
   - *Likes, Comments, Saves, Shares*
   - *Profile Visits* & *Follows* baru
   - Klik link profil (`feira.my.id`) jika ada
2. Lakukan perbandingan antar-format dan antar-hook:
   - Reels Informatif vs Reels Panduan vs Carousel.
   - Hook *"Tahukah kamu..."* mana yang menghasilkan *non-follower reach* dan *saves/shares* tertinggi.
3. Lakukan minimal **2 siklus iterasi** (memperbaiki hook, durasi, gaya visual, atau jam tayang berdasarkan data batch sebelumnya, bukan menebak-nebak).

**Acceptance Criteria UAT-5:**
- Tersedia laporan evaluasi mingguan & laporan akhir UAT Instagram yang mengaitkan perubahan metrik dengan keputusan perbaikan konten berikutnya.

---

### UAT-6 — Uji Lanjutan Ekspansi Streaming & Kanal Video (Syarat Penuh Visi PADE)
**Tujuan:** Setelah UAT Instagram terbukti berhasil, uji kemampuan mengadaptasi materi yang sama ke ekosistem **video & streaming** sesuai cakupan PADE (*Medsos + Streaming*).

**Langkah Kerja:**
1. **Repurposing ke Short-Form Video Lintas Kanal:** Uji adaptasi konten Reels IT yang lolos/tertinggi performanya ke **YouTube Shorts** (dengan penyesuaian judul SEO, deskripsi, dan rasio 9:16).
2. **Uji Konten Video Panjang / Streaming Edukasi:**
   - Rancang skrip, overlay, thumbnail, dan alur siaran/rekaman untuk 1 sesi *long-form* atau *live streaming* (mis. demo teknis IT/produktivitas di YouTube Live / Twitch / OBS) menggunakan aset & skrip yang dihasilkan agent.
3. Ukur performa dasar pada kanal video/streaming (impressions, CTR thumbnail, average view duration, dan retensi penonton).

**Acceptance Criteria UAT-6:**
- Terbukti satu ide inti dapat diproduksi dan didistribusikan lintas format (Instagram Carousel/Reels + YouTube Shorts/Streaming) tanpa menurunkan kualitas pesan atau identitas personal brand.

---

## 5. Matriks Kriteria Kelulusan UAT (Keputusan Lanjut atau Berhenti)

Setelah siklus uji **4 minggu** pada akun pribadi (minimal **8–12 konten Instagram** yang terdiri dari Carousel + Reels, diikuti uji ekspansi video/streaming), dilakukan evaluasi akhir terhadap indikator berikut:

| Aspek Penilaian | Baseline Awal (`@aa.rheev`) | Target Minimum Lulus UAT (`PASS`) | Indikator Gagal (`FAIL`) |
| :--- | :--- | :--- | :--- |
| **Konsistensi Produksi & Publikasi** | 4 post beruntun lalu rawan berhenti | Minimal **80% jadwal tercapai** (mis. ≥ 10 dari 12 jadwal dalam 4 minggu) dengan alur produksi AI-assisted yang stabil | Alur produksi macet, butuh revisi manual total berulang, atau gagal menjaga ritme tayang |
| **Jangkauan & Discovery (30 Hari)** | `105` views (`39%` non-followers) | Kenaikan **≥ 3x views/reach** (≥ `350+` views/30 hari) dan **Non-follower Reach stabil ≥ 40%** pada konten baru | Views stagnan atau turun terus di bawah baseline meski sudah 2 siklus iterasi hook |
| **Kualitas Engagement (Saves, Shares, Comments)** | `2` interactions (`0` komentar) | Terjadi interaksi organik nyata (**≥ 15–20 total interactions/30 hari**, termasuk *saves*, *shares*, dan komentar relevan > 0) | Konten terbit tapi tidak ada sinyal *save/share/komentar* berarti audiens tidak merasa terbantu |
| **Konversi Profil & Pertumbuhan** | `3` profile visits · `100` followers | Kenaikan **Profile Visits ≥ 3x** (≥ `10+`/30 hari) serta pertumbuhan follower organik positif dari niche IT/profesional | Tidak ada ketertarikan pengunjung ke profil maupun link `feira.my.id` |
| **Kesiapan Lintas Kanal (Medsos + Streaming)** | Belum teruji | Minimal 1 siklus *repurposing* ke kanal video/streaming berjalan mulus dan mendapat respons audiens awal | Sistem gagal beradaptasi ke format video/streaming di luar Instagram |
| **Keamanan & Kepatuhan Akun** | Aman | **0 pelanggaran / pembatasan / checkpoint akun** selama seluruh proses uji | Akun terkena shadowban berat, pembatasan fitur, atau pelanggaran kebijakan platform |

---

## 6. Aturan Pengambilan Keputusan Akhir

```text
               [SELESAI SIKLUS UAT 4 MINGGU]
                             │
                             ▼
     ┌───────────────────────────────────────────────┐
     │  Apakah seluruh kriteria minimum PASS tercapai?│
     └───────────────────────────────────────────────┘
                │                         │
               YA                       TIDAK
                │                         │
                ▼                         ▼
    ┌───────────────────────┐   ┌───────────────────────────────────┐
    │       STATUS: GO      │   │  Apakah penyebabnya hanya teknis   │
    │ Lanjut Bangun Aplikasi│   │  kecil yang bisa di-iterasi 1x?   │
    │ PADE (ROADMAP Phase 0)│   └───────────────────────────────────┘
    └───────────────────────┘          │                   │
                                      YA                 TIDAK
                                       │                   │
                                       ▼                   ▼
                           ┌───────────────────┐  ┌─────────────────────────┐
                           │  ITERATE (1x Uji  │  │      STATUS: NO-GO      │
                           │  Perbaikan Hook/  │  │ TIDAK BERLANJUT MEMBUAT │
                           │  Format/Visual)   │  │      APLIKASI PADE      │
                           └───────────────────┘  └─────────────────────────┘
```

### Makna Status Keputusan
1. **`GO` (Lulus UAT):** Metode perumusan topik, produksi visual/video, publikasi, engagement, dan optimasi analitik **terbukti bekerja nyata**. Pengembangan repository **PADE** sesuai [README.md](README.md), [BLUEPRINT.md](BLUEPRINT.md), dan [ROADMAP.md](ROADMAP.md) resmi dimulai dari **Phase 0**.
2. **`ITERATE` (Maksimal 1 Siklus Tambahan 2 Minggu):** Diberikan hanya jika alur teknis lancar namun performa konten belum memenuhi ambang batas karena faktor strategi (misal *hook*, durasi, atau jam tayang).
3. **`NO-GO` (Gagal UAT):** Jika setelah iterasi perbaikan performa akun pribadi tetap gagal tumbuh atau sistem operasional tidak efektif, **pembangunan aplikasi PADE dihentikan / tidak dilanjutkan**.

---

## 7. Log Eksekusi UAT (Pelacakan Berjalan)

| Step | Aktivitas | Status | Bukti / Artefak |
| :--- | :--- | :--- | :--- |
| **UAT-0** | Audit profil `@aa.rheev`, cek Professional Dashboard, setup MCP lokal `instagram-graph` | `[~]` Berjalan | Baseline tercatat; [server.py](Project_AI/05_integrations/mcp_instagram/server.py) siap (menunggu pengisian token Meta lokal) |
| **UAT-1** | Penentuan topik IT pola *"Tahukah kamu...?"* (Reels #7 & #8) + penjadwalan ritme | `[x]` Selesai (Batch 1) | [reels_07_08_it_brief.md](Project_AI/03_process/briefs/reels_07_08_it_brief.md) |
| **UAT-2** | Produksi Reels #7, #8, & Eksperimen Touring (siluet/overlay biru, narator Bima, freeze-frame) | `[x]` Selesai | [02_published/reels/](Project_AI/04_output/02_published/reels/) |
| **UAT-3** | Publikasi Batch 1 ke Instagram `@aa.rheev` & catat metrik baseline pasca-tayang | `[~]` Berjalan | Reels #7, #8, & Touring dipindahkan ke `04_output/02_published/reels/` |
| **UAT-4** | Pengelolaan komentar, balasan terarah, dan evaluasi CTA | `[ ]` Belum dimulai | [uat_instagram_log.md](Project_AI/06_analytics/uat_instagram_log.md) |
| **UAT-5** | Audit Insights (+24j, +7h, +30h) dan iterasi konten Batch 2 | `[ ]` Belum dimulai | [uat_instagram_log.md](Project_AI/06_analytics/uat_instagram_log.md) |
| **UAT-6** | Ekspansi uji ke YouTube Shorts & Streaming + Penilaian Akhir `GO / NO-GO` PADE | `[ ]` Belum dimulai | — |
