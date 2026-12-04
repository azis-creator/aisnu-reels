# aisnu-reels — mesin Reels otomatis AISNU Jawa Barat

## Persiapan sesi (sekali per sesi)
1. `npm ci || npm install`
2. `pip install --break-system-packages -q piper-tts` (suara cadangan)
3. Suara cadangan Piper (jika belum ada): unduh ke `voices/` dari
   `https://huggingface.co/rhasspy/piper-voices/resolve/main/id/id_ID/news_tts/medium/` berkas
   `id_ID-news_tts-medium.onnx` dan `.onnx.json`.

## Membuat satu Reels
1. Tulis `reels/<id>/naskah.json` (format di `scripts/build.py`). `<id>` = id post Ruang Redaksi, mis. `2026-12-05-7`.
2. Foto: cari lewat alat Unsplash (atau Wikimedia Commons), unduh ke `public/img/<id>-<n>.jpg`
   dari images.unsplash.com / upload.wikimedia.org, pasang di adegan sebagai `"image"`. Catat kredit.
   DILARANG: foto tokoh nyata, foto berita/media, gambar ber-watermark, logo NU/banom, close-up anak.
   Adegan tokoh memakai `"style":"tokoh"` tanpa foto (bingkai [FOTO TOKOH] untuk admin).
3. Musik: `public/music/` (kacapi-tenang, kacapi-semangat, kacapi-haru; buatan sendiri, bebas lisensi).
   Pilih dengan `"music": "music/kacapi-<suasana>.mp3"` di naskah. Musik baru: `python3 scripts/musik.py`.
4. `python3 scripts/build.py reels/<id>/naskah.json` → `reels/<id>/reel.mp4` + `sampul.jpg`.
5. Periksa durasi & beberapa frame (ffmpeg), lalu commit + push ke `main`.
6. Link publik: `https://raw.githubusercontent.com/azis-creator/aisnu-reels/main/reels/<id>/reel.mp4`
   (sampul: `.../sampul.jpg`). Isi `videoUrl` dan `coverUrl` post di Ruang Redaksi.

## Suara
Suara HANYA ElevenLabs (pilihan admin). Kunci disisipkan proxy (Rahasia jaringan api.elevenlabs.io,
header xi-api-key), jangan pernah menulis kunci di kode. Suara tetap: ELEVENLABS_VOICE_ID (lihat
meta/strategi di Ruang Redaksi bila sudah dipilih). Jika ElevenLabs gagal (401/kuota habis), video tetap
dirender TANPA suara dan post diberi catatan "SUARA GAGAL: <pesan galat>" agar admin tahu.
Piper hanya dipakai bila admin meminta (PIPER_FALLBACK=1); langkah persiapan Piper boleh dilewati.
Selalu push ke branch main (link publik memakai main).
Jika memakai ElevenLabs paket gratis, tambahkan "Suara: ElevenLabs" di caption.

## Tes suara (bila diminta "jalankan tes suara")
1. Persiapan sesi.
2. `curl -s https://api.elevenlabs.io/v1/voices | python3 -c "import json,sys;[print(v['voice_id'],v['name'],v.get('labels',{})) for v in json.load(sys.stdin)['voices']]"` → catat daftar suara.
3. Untuk 4 suara (campur pria & wanita), buat `tes-suara/<nama>.mp3` membacakan:
   "Assalamu'alaikum. Ia percaya, santriwati tidak punya batas untuk belajar dan berkarya."
   lewat `POST https://api.elevenlabs.io/v1/text-to-speech/<voice_id>?output_format=mp3_44100_128`
   (model eleven_multilingual_v2, language_code id). Buat juga `tes-suara/piper.mp3`.
4. Render ulang `reels/2026-12-05-7` dengan suara pertama yang berhasil.
5. Commit + push, lalu laporkan hasil tiap langkah (berhasil/gagal + pesan galat).
