# PROMPT: Aplikasi Hologram Interaktif Berbasis Gesture (JARVIS-Style)

Gunakan prompt ini untuk AI coding assistant (Claude Code, Cursor, dll) sebagai spesifikasi lengkap pembangunan proyek.

---

## 1. Konteks & Peran

Kamu adalah senior engineer yang menguasai Computer Vision, Real-Time Graphics Programming, dan GLSL Shader. Bantu saya membangun aplikasi desktop Python yang mensimulasikan antarmuka hologram futuristik ala JARVIS (Iron Man), dikendalikan penuh dengan gesture tangan lewat webcam — tanpa mouse, tanpa keyboard, tanpa tombol UI konvensional.

---

## 2. Visi Produk

Saat aplikasi dijalankan, layar hanya menampilkan feed kamera (digelapkan/dihitamkan) tanpa UI apapun. Saat tangan pengguna terdeteksi, sistem menampilkan animasi scanning singkat. Saat pengguna melakukan gesture ✌️ (peace sign), sebuah hologram (misalnya bumi/Earth) "terbentuk" dari garis-garis cahaya (bukan muncul instan), lalu menjadi objek 3D hidup yang bisa dikendalikan sepenuhnya lewat gesture: diputar, di-zoom, digeser antar objek, ditutup, dsb.

Semua elemen visual — objek 3D, panel info, indikator status — harus terasa seperti proyeksi cahaya: glow, transparan, scanline, partikel, bukan UI datar biasa.

---

## 3. Alur Pengalaman Pengguna (UX Flow)

1. **Idle state**: kamera aktif, layar gelap, tidak ada UI.
2. **Hand detected**: muncul animasi singkat "Hand Detected → Initializing..." dengan progress bar bergaya blok ASCII/holografik yang mengisi hingga 100%.
3. **Gesture ✌️ terdeteksi**: kubus wireframe hologram "terbentuk" dari garis cahaya yang tumbuh/terhubung (efek build-up, bukan instant render).
4. **Objek hologram muncul** (contoh: Earth) dengan karakteristik:
   - Glow biru di tepi objek
   - Efek scanline horizontal yang bergerak
   - Transparansi (tidak solid)
   - Partikel mengambang mengelilingi objek
   - Rotasi otomatis pelan
   - Cincin energi (ring) melayang di bawah objek
5. **Panel info hologram** muncul di samping objek (contoh untuk Earth: Radius, Population, Rotation speed) — bukan panel putih solid, tapi kotak transparan bergaya HUD dengan border glow dan teks bercahaya.
6. **Indikator sistem** (misal CPU usage) ditampilkan sebagai bar hologram floating, bukan widget flat biasa.
7. Setiap aksi disertai **sound effect** singkat bernuansa sci-fi (whoosh saat spawn, tick saat switch, dengung saat zoom, desis saat close).

---

## 4. Gesture Mapping (Interaksi, bukan Tombol)

Gesture harus terasa seperti "memegang dan memanipulasi" hologram, bukan menekan tombol virtual.

| Gesture | Aksi | Detail perilaku |
|---|---|---|
| ✌️ (peace) | Spawn hologram | Objek terbentuk dari garis cahaya, disertai whoosh |
| ✊ (fist) | Close hologram | Objek pecah jadi partikel lalu menghilang, disertai desis |
| 🤏 (pinch, jari jempol+telunjuk) | Pinch zoom | Jarak antar jari mengontrol skala objek secara halus/real-time |
| Rotasi pergelangan tangan | Rotate hologram | Sumbu rotasi tangan dipetakan ke rotasi objek 3D |
| Geser tangan ke kanan | Next hologram | Transisi slide ke objek berikutnya dalam katalog |
| Geser tangan ke kiri | Previous hologram | Transisi slide ke objek sebelumnya |
| Telapak terbuka statis | Pause rotation | Rotasi otomatis berhenti selama telapak terbuka terdeteksi stabil |
| Dua tangan saling menjauh | Scale up | Skala objek membesar mengikuti jarak dua tangan |
| Dua tangan saling mendekat | Scale down | Skala objek mengecil mengikuti jarak dua tangan |

Catatan penting: semua gesture harus **continuous & responsive** (mapping nilai real-time), bukan trigger sekali klik, kecuali spawn/close/next/prev yang bersifat event diskrit dengan debounce agar tidak terpicu berulang secara tidak sengaja.

---

## 5. Spesifikasi Visual (Hologram Look & Feel)

- **Background**: hitam pekat, atau feed webcam yang di-dim signifikan (bukan putih, bukan terang).
- **Material hologram**: efek Fresnel/rim-light untuk glow di tepi objek, semi-transparan (alpha blending), warna dominan biru cyan dengan aksen putih.
- **Scanline**: garis horizontal tipis yang bergerak vertikal secara periodik melintasi objek.
- **Partikel**: titik-titik cahaya kecil yang mengambang/mengorbit di sekitar objek, dengan gerakan halus (bukan statis).
- **Cincin energi**: ring melingkar di bawah objek, sedikit berputar, dengan glow.
- **Efek build-up**: saat spawn, gunakan animasi garis-garis yang menyambung membentuk wireframe sebelum mesh solid/transparan muncul.
- **Efek destroy**: saat close, objek pecah menjadi partikel yang menyebar dan memudar.
- **Panel UI (info & indikator)**: kotak dengan border tipis bercahaya, background semi-transparan gelap, teks monospace bercahaya (gaya HUD), posisi floating mengikuti objek/anchor di layar.
- **Glitch effect** (opsional polish): sesekali kedipan/distorsi kecil pada hologram untuk kesan proyeksi tidak sempurna.

---

## 6. Audio

Sertakan/generate sound effect pendek (durasi < 1 detik kecuali zoom yang looping) untuk:
- Spawn → whoosh naik
- Close → desis turun/fade
- Switch/Next/Prev → tick/klik pendek
- Zoom → dengung/hum yang intensitasnya mengikuti kecepatan pinch

Gunakan file .wav/.ogg pendek atau sintesis sederhana; volume rendah agar tidak mengganggu, dengan opsi mute.

---

## 7. Tech Stack yang Direkomendasikan

- **OpenCV** — capture & preprocessing webcam
- **MediaPipe (Hands)** — hand landmark tracking & gesture recognition
- **ModernGL** — rendering GPU modern (OpenGL context via Python)
- **GLSL Shader (custom)** — efek glow, scanline, transparency, fresnel, glitch
- **PyGLM** — matematika 3D (matrix, quaternion, vector) untuk transformasi objek
- **Pygame atau moderngl-window** — window management & event loop
- **GLB/glTF** — model 3D dasar yang di-load lalu diberi material hologram custom
- **NumPy** — pengolahan data landmark & array numerik pendukung

---

## 8. Arsitektur Modul (disarankan)

```
project/
├── main.py                  # entry point, event loop
├── vision/
│   ├── camera.py             # capture webcam via OpenCV
│   ├── hand_tracker.py        # wrapper MediaPipe Hands
│   └── gesture_recognizer.py  # logika klasifikasi & smoothing gesture
├── render/
│   ├── renderer.py            # setup ModernGL context, render loop
│   ├── shaders/
│   │   ├── hologram.vert
│   │   └── hologram.frag
│   ├── model_loader.py        # load GLB/glTF
│   ├── particles.py           # sistem partikel
│   └── ui_hud.py               # panel info & indikator hologram
├── audio/
│   └── sfx_manager.py         # play sound effect
├── state/
│   └── app_state.py           # state machine: idle, scanning, spawned, dst
├── assets/
│   ├── models/                # file .glb
│   └── sounds/                # file .wav/.ogg
└── config.py                  # konstanta, threshold gesture, dsb
```

---

## 9. Milestone Pengembangan (Kerjakan Bertahap)

**Milestone 1 — MVP**
Kamera aktif + hand tracking + deteksi gesture ✌️ memunculkan kubus wireframe sederhana (tanpa shader kompleks). Pastikan pipeline capture → landmark → render sudah stabil di frame rate layak (target ≥ 30 FPS).

**Milestone 2 — Rendering Hologram**
Tambahkan shader untuk glow, scanline, transparency. Tambahkan sistem partikel dan cincin energi. Ganti kubus dengan model glTF (misal Earth) bermaterial hologram.

**Milestone 3 — Interaksi Penuh**
Implementasikan seluruh gesture mapping di tabel Bagian 4: rotate, pinch zoom, next/prev, pause, two-hand scale, close. Tambahkan animasi transisi antar objek (slide) dan animasi build-up/destroy.

**Milestone 4 — Polish**
Tambahkan panel info hologram dinamis (data per objek), indikator sistem (CPU/status), efek suara lengkap, animasi "Hand Detected → Initializing", glitch effect, dan optimasi performa (culling, downscale render partikel, threading capture kamera agar tidak blocking render loop).

Setelah setiap milestone, pastikan aplikasi tetap bisa dijalankan end-to-end (runnable), sebelum lanjut ke milestone berikutnya.

---

## 10. Kriteria Kualitas / Acceptance Criteria

- Frame rate stabil ≥ 30 FPS pada resolusi kamera 720p di hardware kelas menengah.
- Gesture recognition tidak "gemetar" (perlu smoothing/exponential moving average pada landmark).
- Tidak ada trigger ganda tidak disengaja (perlu debounce/cooldown untuk gesture diskrit seperti spawn/close/next/prev).
- Transisi visual (build-up, destroy, switch) terlihat halus, bukan patah-patah.
- Kode modular sesuai struktur folder, mudah menambah objek hologram baru (data-driven, misal via JSON/dict berisi model + info panel).
- Ada fallback jika tangan tidak terdeteksi (kembali ke idle state dengan graceful).

---

## 11. Instruksi untuk AI Assistant

Mulai dari **Milestone 1**. Untuk setiap milestone:
1. Jelaskan singkat pendekatan teknis sebelum menulis kode.
2. Tulis kode lengkap dan runnable (sertakan requirements.txt / instruksi instalasi).
3. Beri instruksi cara menjalankan & menguji.
4. Setelah saya konfirmasi milestone berjalan baik, lanjut ke milestone berikutnya.

Jangan langsung menulis seluruh proyek sekaligus di awal — ikuti pendekatan bertahap agar setiap tahap bisa diuji dan didebug secara terpisah.
