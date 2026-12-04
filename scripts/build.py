#!/usr/bin/env python3
"""Mesin Reels otomatis AISNU Jawa Barat.

Pemakaian:  python3 scripts/build.py reels/<id>/naskah.json
Hasil:      reels/<id>/reel.mp4  dan  reels/<id>/sampul.png

naskah.json:
{
  "id": "2026-12-05-7",
  "label": "ULAMA PEREMPUAN JABAR",
  "scenes": [
    {"onscreen": "JUDUL LAYAR", "narration": "Kalimat narasi.", "style": "cover|tokoh|stat|quote|",
     "image": "img/nama.jpg (opsional, relatif ke public/)", "photo": "foto/tokoh.jpg (opsional)"}
  ]
}

Suara: ElevenLabs (kunci lewat Network secret api.elevenlabs.io) (ELEVENLABS_VOICE_ID opsional),
lalu Piper (voices/id_ID-news_tts-medium.onnx) sebagai cadangan, lalu tanpa suara.
SFX: dipilih acak dari public/sfx/<jenis>/. Musik: acak dari public/music/.
"""
import json, os, random, subprocess, sys, glob, shutil, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, "public")
FPS = 30
CHROME = shutil.which("google-chrome") or shutil.which("chromium") or ""


def dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip()
    return float(out or 0)


def tts_eleven(text, out):
    # Kunci disisipkan otomatis oleh proxy (Network secret, header xi-api-key);
    # ELEVENLABS_API_KEY hanya dipakai bila diset di lingkungan.
    key = os.environ.get("ELEVENLABS_API_KEY")
    if os.environ.get("ELEVENLABS_OFF") == "1":
        return False
    voice = os.environ.get("ELEVENLABS_VOICE_ID", "JBFqnCBsd6RMkjVDRZzb")
    body = json.dumps({"text": text, "model_id": os.environ.get("ELEVENLABS_MODEL", "eleven_multilingual_v2"),
                       "language_code": "id",
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "style": 0.2}}).encode()
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128",
        data=body, headers={**({"xi-api-key": key} if key else {}), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r, open(out, "wb") as f:
            f.write(r.read())
        return dur(out) > 0.3
    except Exception as e:  # kuota habis / jaringan
        print("ElevenLabs gagal:", e, file=sys.stderr)
        return False


def tts_piper(text, out):
    model = os.path.join(ROOT, "voices", "id_ID-news_tts-medium.onnx")
    if not os.path.exists(model):
        return False
    wav = out.replace(".mp3", ".wav")
    r = subprocess.run([sys.executable, "-m", "piper", "-m", model, "-f", wav], input=text, text=True,
                       capture_output=True)
    if r.returncode != 0 or not os.path.exists(wav):
        print("Piper gagal:", r.stderr[-300:], file=sys.stderr)
        return False
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-b:a", "128k", out])
    return True


def pick(kind):
    files = [f for f in glob.glob(os.path.join(PUB, "sfx", kind, "*")) if f.lower().endswith((".mp3", ".wav", ".m4a", ".ogg", ".aac"))]
    return os.path.relpath(random.choice(files), PUB) if files else None


def main(src):
    d = json.load(open(src))
    rid = d.get("id", "reel")
    outdir = os.path.join(ROOT, "reels", rid)
    os.makedirs(outdir, exist_ok=True)
    vodir = os.path.join(PUB, "vo", rid)
    os.makedirs(vodir, exist_ok=True)
    engine = None
    n = len(d["scenes"])
    for i, s in enumerate(d["scenes"]):
        text = (s.get("narration") or "").strip()
        s.pop("vo", None)
        if text:
            mp3 = os.path.join(vodir, f"{i+1:02d}.mp3")
            ok = tts_eleven(text, mp3) and "elevenlabs"
            if not ok and os.environ.get("PIPER_FALLBACK") == "1":
                ok = tts_piper(text, mp3) and "piper"
            if ok:
                engine = engine or ok
                s["vo"] = os.path.relpath(mp3, PUB)
                s["secs"] = round(dur(mp3) + 0.55, 2)
        # SFX: impact di sampul, riser di angka, pop di kutipan, whoosh di transisi, klik di ajakan akhir
        sfx = []
        kind = "impact" if i == 0 else ("riser" if s.get("style") == "stat" else
                                         ("scan" if s.get("style") == "map" else "whoosh"))
        f = pick(kind)
        if f:
            sfx.append({"file": f, "at": 0, "vol": 0.4})
        if s.get("style") in ("stat", "quote"):
            f = pick("impact" if s.get("style") == "stat" else "pop")
            if f:
                sfx.append({"file": f, "at": 12, "vol": 0.45})
        if i == n - 1:
            f = pick("klik")
            if f:
                sfx.append({"file": f, "at": int(max(1, s.get("secs", 6) - 2.5) * FPS), "vol": 0.5})
        s["sfx"] = sfx
    music = [f for f in glob.glob(os.path.join(PUB, "music", "*")) if f.lower().endswith((".mp3", ".ogg", ".wav", ".m4a"))]
    if music and not d.get("music"):
        d["music"] = os.path.relpath(random.choice(music), PUB)
    d["vo"] = bool(engine)
    json.dump(d, open(os.path.join(ROOT, "data", "reel.json"), "w"), ensure_ascii=False, indent=1)
    base = ["npx", "remotion"]
    extra = ["--browser-executable=" + CHROME] if CHROME else []
    subprocess.run(base + ["render", "src/index.jsx", "Reel", os.path.join(outdir, "reel.mp4"),
                           "--crf=20", "--log=error"] + extra, cwd=ROOT, check=True)
    subprocess.run(base + ["still", "src/index.jsx", "Reel", os.path.join(outdir, "sampul.png"),
                           "--frame=0", "--log=error"] + extra, cwd=ROOT, check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(outdir, "sampul.png"),
                    "-q:v", "3", os.path.join(outdir, "sampul.jpg")], check=True)
    json.dump(d, open(os.path.join(outdir, "naskah-final.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"id": rid, "suara": engine or "tanpa suara",
                      "durasi": round(dur(os.path.join(outdir, "reel.mp4")), 1),
                      "video": f"reels/{rid}/reel.mp4", "sampul": f"reels/{rid}/sampul.jpg"}))


if __name__ == "__main__":
    main(sys.argv[1])
