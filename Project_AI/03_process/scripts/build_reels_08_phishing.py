import asyncio
import json
import os
import subprocess
import wave
import edge_tts
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PHOTO_DIR = os.path.join(BASE_DIR, "02_assets", "photos")
WORK_DIR = os.path.join(BASE_DIR, "03_process", "staging", "reel_08_phishing")
OUT_DIR = os.path.join(BASE_DIR, "04_output", "01_for_review", "reels")
FINAL_MP4 = os.path.join(OUT_DIR, "reel_08_phishing_check.mp4")

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"
FONT_MONO = r"C:\Windows\Fonts\consolab.ttf"

WIDTH, HEIGHT = 1080, 1920
FPS = 30

# Cyber-Security palette (distinct from Reels #7 navy+amber)
SLATE = (7, 15, 30)
CARD_BG = (15, 26, 48)
CYAN = (56, 189, 248)
RED = (244, 63, 94)
EMERALD = (16, 185, 129)
AMBER = (245, 166, 35)
WHITE = (248, 250, 252)
MUTED = (203, 213, 225)

# Male AI Narrator "Bima" (Microsoft Neural Indonesian Male)
BIMA_VOICE = "id-ID-ArdiNeural"
BIMA_RATE = "+6%"
BIMA_PITCH = "-2Hz"


def run_ffmpeg(args: list[str]) -> None:
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + args
    subprocess.run(cmd, check=True)


def probe_duration(media_path: str) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            media_path,
        ],
        text=True,
    ).strip()
    return float(out)


async def synth_bima_clip(text: str, mp3_path: str) -> None:
    comm = edge_tts.Communicate(text=text, voice=BIMA_VOICE, rate=BIMA_RATE, pitch=BIMA_PITCH)
    await comm.save(mp3_path)


def generate_cyber_backsound(wav_path: str, duration: float, sr: int = 44100) -> None:
    """Synthesize a clean 96 BPM subtle cyber-tech ambient pulse under narration."""
    n_samples = int(duration * sr)
    beat_len = 0.625  # 96 BPM
    bar_len = 2.50

    # Minor atmospheric tech progression: Em9 -> Cmaj7 -> Am9 -> Bsus4
    chords = [
        [164.81, 196.00, 246.94, 293.66],
        [130.81, 164.81, 196.00, 246.94],
        [110.00, 164.81, 196.00, 246.94],
        [123.47, 164.81, 185.00, 246.94],
    ]
    bass_notes = [82.41, 65.41, 55.00, 61.74]

    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)

    num_bars = int(np.ceil(duration / bar_len))
    for bar_idx in range(num_bars):
        c_idx = bar_idx % len(chords)
        freqs = chords[c_idx]
        bass_f = bass_notes[c_idx]

        start_s = int(bar_idx * bar_len * sr)
        end_s = min(n_samples, int((bar_idx + 1) * bar_len * sr))
        seg_len = end_s - start_s
        if seg_len <= 0:
            continue
        lt = np.linspace(0, seg_len / sr, seg_len, endpoint=False)

        # Soft synth pad
        pad_env = np.sin(np.pi * lt / (seg_len / sr)) ** 0.55
        pad = np.zeros(seg_len)
        for f in freqs:
            pad += 0.22 * np.sin(2 * np.pi * f * lt)
        pad *= pad_env

        # Subtle 8th-note cyber arpeggio pluck
        arp_l = np.zeros(seg_len)
        arp_r = np.zeros(seg_len)
        for step in range(8):
            off = int(step * (beat_len / 2.0) * sr)
            if off < seg_len:
                tl = np.linspace(0, (seg_len - off) / sr, seg_len - off, endpoint=False)
                f = freqs[step % len(freqs)] * 2.0
                env = (1.0 - np.exp(-tl * 80.0)) * np.exp(-tl * 7.0)
                tone = 0.09 * np.sin(2 * np.pi * f * tl) * env
                pan = 0.35 + 0.3 * ((step % 2) == 0)
                arp_l[off:] += tone * (1.0 - pan)
                arp_r[off:] += tone * pan

        # Warm sub bass
        bass_env = (1.0 - np.exp(-lt * 30.0)) * np.exp(-lt * 0.6)
        bass = 0.28 * np.sin(2 * np.pi * bass_f * lt) * bass_env

        left[start_s:end_s] += pad * 0.48 + arp_l + bass
        right[start_s:end_s] += pad * 0.52 + arp_r + bass

    # Soft muted pulse on beats
    num_beats = int(np.ceil(duration / beat_len))
    for b_idx in range(num_beats):
        pos = int(b_idx * beat_len * sr)
        if pos >= n_samples:
            break
        k_len = min(int(0.12 * sr), n_samples - pos)
        kt = np.linspace(0, k_len / sr, k_len, endpoint=False)
        k_freq = 50.0 + 70.0 * np.exp(-kt * 32.0)
        kick = 0.18 * np.sin(2 * np.pi * np.cumsum(k_freq) / sr) * np.exp(-kt * 19.0)
        left[pos:pos + k_len] += kick
        right[pos:pos + k_len] += kick

    fade_in = min(int(0.5 * sr), n_samples)
    fade_out = min(int(1.2 * sr), n_samples)
    left[:fade_in] *= np.linspace(0, 1, fade_in)
    right[:fade_in] *= np.linspace(0, 1, fade_in)
    left[-fade_out:] *= np.linspace(1, 0, fade_out)
    right[-fade_out:] *= np.linspace(1, 0, fade_out)

    stereo = np.stack([left, right], axis=1)
    peak = np.max(np.abs(stereo)) + 1e-9
    stereo = np.clip(stereo / peak * 0.80, -1.0, 1.0)
    pcm = (stereo * 32767.0).astype(np.int16)

    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def apply_cyber_blue_grade(im: Image.Image, silhouette: bool = False) -> Image.Image:
    """Apply dark cyber mood + 40% opacity blue overlay (alpha 102/255)."""
    if silhouette:
        im = ImageEnhance.Color(im).enhance(0.20)
        im = ImageEnhance.Contrast(im).enhance(1.65)
        im = ImageEnhance.Brightness(im).enhance(0.50)
    else:
        im = ImageEnhance.Color(im).enhance(0.75)
        im = ImageEnhance.Contrast(im).enhance(1.15)
        im = ImageEnhance.Brightness(im).enhance(0.58)

    base_rgba = im.convert("RGBA")
    blue_overlay = Image.new("RGBA", base_rgba.size, (14, 68, 178, 102))  # 40% blue overlay
    return Image.alpha_composite(base_rgba, blue_overlay).convert("RGB")


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    lines: list[str] = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for w in words:
            cand = (cur + " " + w).strip()
            if draw.textbbox((0, 0), cand, font=font)[2] <= max_w:
                cur = cand
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def draw_centered_text(draw: ImageDraw.ImageDraw, text: str, y: int, font: ImageFont.FreeTypeFont, fill: tuple) -> int:
    bb = draw.textbbox((0, 0), text, font=font)
    x = (WIDTH - (bb[2] - bb[0])) // 2
    draw.text((x, y), text, font=font, fill=fill)
    return y + (bb[3] - bb[1])


def draw_base_hud(draw: ImageDraw.ImageDraw, idx: int, total: int, badge_text: str, badge_color: tuple) -> None:
    """Draw consistent cyber-defense top HUD and bottom dark scrim."""
    for y in range(0, 260):
        alpha = int(195 * (1 - y / 260))
        draw.line([(0, y), (WIDTH, y)], fill=(*SLATE, alpha))
    for y in range(1180, HEIGHT):
        t = (y - 1180) / (HEIGHT - 1180)
        alpha = int(242 * (t ** 1.05))
        draw.line([(0, y), (WIDTH, y)], fill=(*SLATE, alpha))

    f_top = ImageFont.truetype(FONT_BOLD, 28)
    draw.text((70, 88), "@aa.rheev  •  Cyber Guard", font=f_top, fill=(*WHITE, 235))
    cnt = f"{idx:02d} / {total:02d}"
    cb = draw.textbbox((0, 0), cnt, font=f_top)
    draw.text((WIDTH - 70 - (cb[2] - cb[0]), 88), cnt, font=f_top, fill=(*CYAN, 245))

    # Subtle HUD corner brackets
    b_col = (*CYAN, 170)
    draw.line([(64, 155), (120, 155)], fill=b_col, width=3)
    draw.line([(64, 155), (64, 210)], fill=b_col, width=3)
    draw.line([(WIDTH - 120, 155), (WIDTH - 64, 155)], fill=b_col, width=3)
    draw.line([(WIDTH - 64, 155), (WIDTH - 64, 210)], fill=b_col, width=3)

    # Top-center pill badge
    f_badge = ImageFont.truetype(FONT_BOLD, 26)
    tb = draw.textbbox((0, 0), badge_text, font=f_badge)
    pw = (tb[2] - tb[0]) + 48
    ph = (tb[3] - tb[1]) + 22
    px = (WIDTH - pw) // 2
    py = 175
    draw.rounded_rectangle([px, py, px + pw, py + ph], radius=14, fill=(*badge_color, 245))
    draw.text((px + 24, py + 9), badge_text, font=f_badge, fill=(*SLATE, 255))


def create_scene_overlay(out_png: str, scene_id: int, total: int) -> None:
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    f_h1 = ImageFont.truetype(FONT_BOLD, 64)
    f_h2 = ImageFont.truetype(FONT_BOLD, 46)
    f_body = ImageFont.truetype(FONT_REG, 36)
    f_mono = ImageFont.truetype(FONT_MONO, 34)
    f_small = ImageFont.truetype(FONT_BOLD, 28)

    if scene_id == 1:
        # Hook + Radar Ring around silhouette
        draw_base_hud(draw, 1, total, "TAHUKAH KAMU?", RED)
        cx, cy = WIDTH // 2, 620
        for r, al in [(275, 110), (335, 65)]:
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(*CYAN, al), width=3)

        y_cur = 1040
        for line in ["Link Penipu Bisa Ditebak", "Dalam 5 DETIK!"]:
            y_cur = draw_centered_text(draw, line, y_cur, f_h1, (*WHITE, 255)) + 16
        draw.rectangle([WIDTH // 2 - 110, y_cur + 12, WIDTH // 2 + 110, y_cur + 18], fill=(*CYAN, 255))
        y_cur += 44
        for line in wrap_text(draw, "Jangan asal klik. Cek 3 tanda ini dulu sebelum data kamu bocor.", f_body, WIDTH - 150):
            y_cur = draw_centered_text(draw, line, y_cur, f_body, (*MUTED, 245)) + 12

    elif scene_id == 2:
        # Interactive Browser URL Inspector Mockup
        draw_base_hud(draw, 2, total, "LANGKAH 01 / CEK DOMAIN", CYAN)

        # Fake URL card
        draw.rounded_rectangle([70, 400, WIDTH - 70, 820], radius=26, fill=(*CARD_BG, 245), outline=(*RED, 230), width=4)
        draw.text((106, 434), "CONTOH LINK JEBAKAN (PHISHING):", font=f_small, fill=(*RED, 255))

        # Browser bar inside card
        draw.rounded_rectangle([104, 494, WIDTH - 104, 594], radius=16, fill=(10, 18, 35, 255), outline=(*MUTED, 120), width=2)
        p1 = "https://login-bank."
        p2 = "verifikasi-x.xyz"
        p3 = "/ok"
        w1 = draw.textbbox((0, 0), p1, font=f_mono)[2]
        w2 = draw.textbbox((0, 0), p2, font=f_mono)[2]
        x1 = 126
        hl_x = x1 + w1
        draw.text((x1, 524), p1, font=f_mono, fill=(*MUTED, 220))
        # Highlight real domain before '/'
        draw.rounded_rectangle([hl_x - 6, 512, hl_x + w2 + 8, 576], radius=10, fill=(*RED, 55), outline=(*AMBER, 255), width=3)
        draw.text((hl_x, 524), p2, font=f_mono, fill=(*AMBER, 255))
        draw.text((hl_x + w2 + 12, 524), p3, font=f_mono, fill=(*MUTED, 220))

        draw.text((106, 625), "▲ Domain asli ada TEPAT sebelum '/' pertama!", font=f_small, fill=(*AMBER, 255))
        draw.text((106, 678), "Kata 'login-bank' di depan cuma jebakan.", font=f_body, fill=(*WHITE, 235))
        st_txt = "STATUS: MENCURIGAKAN"
        st_w = draw.textbbox((0, 0), st_txt, font=f_small)[2]
        draw.rounded_rectangle([106, 742, 106 + st_w + 48, 794], radius=10, fill=(*RED, 235))
        draw.text((130, 751), st_txt, font=f_small, fill=(*WHITE, 255))

        # Verified green contrast card
        draw.rounded_rectangle([70, 865, WIDTH - 70, 1080], radius=24, fill=(*CARD_BG, 240), outline=(*EMERALD, 230), width=3)
        draw.text((106, 898), "BANDINGKAN DENGAN DOMAIN RESMI:", font=f_small, fill=(*EMERALD, 255))
        draw.text((106, 954), "https://bankresmi.co.id/login", font=f_mono, fill=(*WHITE, 255))
        draw.text((106, 1012), "Domain utama jelas milik instansi resmi.", font=f_body, fill=(*MUTED, 235))

        # Bottom summary
        draw.text((76, 1260), "1. Cek Domain Sebelum '/'", font=f_h1, fill=(*WHITE, 255))
        y_cur = 1356
        for line in wrap_text(draw, "Arahkan kursor atau tahan link di chat untuk melihat alamat aslinya sebelum dibuka.", f_body, WIDTH - 152):
            draw.text((76, y_cur), line, font=f_body, fill=(*MUTED, 245))
            y_cur += 48

    elif scene_id == 3:
        # Typosquatting & Fake Urgency Card
        draw_base_hud(draw, 3, total, "LANGKAH 02 / HURUF MIRIP & PANIK", AMBER)

        # Chat alert bubble card
        draw.rounded_rectangle([70, 390, WIDTH - 70, 770], radius=26, fill=(*CARD_BG, 245), outline=(*AMBER, 220), width=3)
        draw.text((106, 424), "PESAN PENIPU BIASANYA MEMAKSA PANIK:", font=f_small, fill=(*AMBER, 255))
        draw.rounded_rectangle([104, 480, WIDTH - 104, 660], radius=18, fill=(28, 18, 32, 245), outline=(*RED, 200), width=2)
        draw.text((132, 506), '"PENTING! Akun Anda diblokir', font=f_body, fill=(*WHITE, 250))
        draw.text((132, 554), '1 jam lagi. Verifikasi di sini..."', font=f_body, fill=(*WHITE, 250))
        draw.rounded_rectangle([WIDTH - 340, 684, WIDTH - 104, 742], radius=12, fill=(*RED, 245))
        draw.text((WIDTH - 308, 694), "RED FLAG!", font=f_small, fill=(*WHITE, 255))

        # Typosquatting comparison card
        draw.rounded_rectangle([70, 815, WIDTH - 70, 1110], radius=24, fill=(*CARD_BG, 245), outline=(*CYAN, 210), width=3)
        draw.text((106, 848), "WASPADAI HURUF MIRIP (TYPOSQUATTING):", font=f_small, fill=(*CYAN, 255))
        draw.text((106, 916), "micros0ft-support.com", font=f_mono, fill=(*RED, 255))
        draw.text((640, 918), "<- pakai angka '0'", font=f_small, fill=(*AMBER, 255))
        draw.text((106, 986), "arnazon-security.com", font=f_mono, fill=(*RED, 255))
        draw.text((640, 988), "<- pakai 'r + n'", font=f_small, fill=(*AMBER, 255))
        draw.text((106, 1048), "Beda 1 huruf = website palsu!", font=f_small, fill=(*WHITE, 235))

        draw.text((76, 1260), "2. Waspadai Huruf Mirip", font=f_h1, fill=(*WHITE, 255))
        y_cur = 1356
        for line in wrap_text(draw, "Penipu sering menukar huruf 'o' dengan '0' dan mendorong korban bertindak terburu-buru.", f_body, WIDTH - 152):
            draw.text((76, y_cur), line, font=f_body, fill=(*MUTED, 245))
            y_cur += 48

    elif scene_id == 4:
        # Fake CAPTCHA Guard + VirusTotal Scan Card
        draw_base_hud(draw, 4, total, "LANGKAH 03 / CEK & BLOKIR", EMERALD)

        # Red Danger Card: Fake CAPTCHA & APK
        draw.rounded_rectangle([70, 400, WIDTH - 70, 740], radius=26, fill=(*CARD_BG, 245), outline=(*RED, 235), width=4)
        draw.rounded_rectangle([106, 434, 480, 486], radius=10, fill=(*RED, 245))
        draw.text((126, 444), "HINDARI JEBAKAN BARU", font=f_small, fill=(*WHITE, 255))
        draw.text((106, 514), "Fake CAPTCHA & File .APK", font=f_h2, fill=(*WHITE, 255))
        y_cur = 586
        for line in wrap_text(draw, "Jangan pernah tekan Win+R lalu Paste kode dari situs asing, dan tolak file .APK yang tidak jelas.", f_body, WIDTH - 210):
            draw.text((106, y_cur), line, font=f_body, fill=(*MUTED, 240))
            y_cur += 46

        # Green Shield Card: VirusTotal URL Check
        draw.rounded_rectangle([70, 785, WIDTH - 70, 1110], radius=26, fill=(*CARD_BG, 245), outline=(*EMERALD, 235), width=4)
        draw.rounded_rectangle([106, 820, 470, 872], radius=10, fill=(*EMERALD, 245))
        draw.text((126, 830), "SOLUSI AMAN & GRATIS", font=f_small, fill=(*SLATE, 255))
        draw.text((106, 902), "Scan Link di VirusTotal.com", font=f_h2, fill=(*WHITE, 255))
        y_cur = 972
        for line in wrap_text(draw, "Copy alamat link mencurigakan lalu tempel di VirusTotal untuk diperiksa puluhan mesin keamanan.", f_body, WIDTH - 210):
            draw.text((106, y_cur), line, font=f_body, fill=(*MUTED, 240))
            y_cur += 46

        draw.text((76, 1260), "3. Scan Sebelum Percaya", font=f_h1, fill=(*WHITE, 255))
        y_cur = 1356
        for line in wrap_text(draw, "Pastikan Windows Security Phishing Protection juga aktif untuk lapisan proteksi ekstra.", f_body, WIDTH - 152):
            draw.text((76, y_cur), line, font=f_body, fill=(*MUTED, 245))
            y_cur += 48

    else:
        # Scene 5: Follow-Trigger Series CTA
        draw_base_hud(draw, 5, total, "BAGIKAN BIAR MAKIN AMAN", EMERALD)

        draw.rounded_rectangle([70, 560, WIDTH - 70, 1120], radius=30, fill=(*CARD_BG, 240), outline=(*CYAN, 220), width=3)
        y_cur = 620
        y_cur = draw_centered_text(draw, "Kirim ke Grup Kerja", y_cur, f_h1, (*WHITE, 255)) + 10
        y_cur = draw_centered_text(draw, "& Keluarga Kamu!", y_cur, f_h1, (*CYAN, 255)) + 36
        draw.rectangle([WIDTH // 2 - 100, y_cur, WIDTH // 2 + 100, y_cur + 6], fill=(*EMERALD, 255))
        y_cur += 40
        for line in wrap_text(draw, "Follow @aa.rheev untuk Seri Berikutnya:\nCek Biang Laptop Lemot Tanpa Install Aplikasi!", f_body, WIDTH - 210):
            y_cur = draw_centered_text(draw, line, y_cur, f_body, (*MUTED, 245)) + 14

        draw_centered_text(draw, "Arief Dharmaa  |  @aa.rheev", 1590, f_small, (*CYAN, 245))
        draw_centered_text(draw, "Narator AI: Bima  •  IT & Cyber Guard Series", 1645, f_small, (*MUTED, 210))

    img.save(out_png)


def prepare_photo_clip(
    src_img: str, overlay_png: str, out_mp4: str, duration: float, zoom_dir: str = "in", silhouette: bool = False
) -> None:
    prep_jpg = out_mp4 + ".prep.jpg"
    with Image.open(src_img) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        target_w, target_h = 1200, 2133
        src_ratio = im.width / im.height
        tgt_ratio = target_w / target_h
        if src_ratio > tgt_ratio:
            new_h = im.height
            new_w = int(new_h * tgt_ratio)
            left = (im.width - new_w) // 2
            im = im.crop((left, 0, left + new_w, new_h))
        else:
            new_w = im.width
            new_h = int(new_w / tgt_ratio)
            top = (im.height - new_h) // 2
            im = im.crop((0, top, new_w, top + new_h))
        im = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
        im = apply_cyber_blue_grade(im, silhouette=silhouette)
        im.save(prep_jpg, quality=95)

    frames = int(round(duration * FPS))
    if zoom_dir == "in":
        z_expr = f"1+0.09*(on/{frames})"
    else:
        z_expr = f"1.09-0.09*(on/{frames})"

    vf = (
        f"[0:v]zoompan=z='{z_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS},format=rgba[bg];"
        f"[bg][1:v]overlay=0:0:format=auto,format=yuv420p[v]"
    )
    run_ffmpeg([
        "-loop", "1", "-i", prep_jpg,
        "-loop", "1", "-i", overlay_png,
        "-filter_complex", vf,
        "-map", "[v]",
        "-t", f"{duration:.3f}",
        "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-r", str(FPS),
        out_mp4,
    ])


async def build_all_narration(scenes: list[dict]) -> tuple[list[dict], str, float]:
    """Generate Bima AI voiceover per scene and assemble a timed full-length narration WAV."""
    total_dur = 0.0
    timed_segments = []
    for i, sc in enumerate(scenes, start=1):
        mp3_p = os.path.join(WORK_DIR, f"vo_bima_{i:02d}.mp3")
        wav_p = os.path.join(WORK_DIR, f"vo_bima_{i:02d}.wav")
        print(f"Synthesizing Bima VO scene {i}/{len(scenes)}...")
        await synth_bima_clip(sc["vo"], mp3_p)
        run_ffmpeg(["-i", mp3_p, "-ar", "44100", "-ac", "2", wav_p])
        vo_dur = probe_duration(wav_p)
        # Pad 0.75s after voice finishes (minimum 4.0s for scene 1)
        scene_dur = max(4.2 if i == 1 else 5.0, round(vo_dur + 0.80, 2))
        timed_segments.append({
            "idx": i,
            "wav": wav_p,
            "vo_dur": vo_dur,
            "scene_dur": scene_dur,
            "start": total_dur,
        })
        total_dur += scene_dur

    # Build combined narration track aligned to scene boundaries (0.20s lead-in per scene)
    sr = 44100
    full_samples = int(round(total_dur * sr))
    vo_full = np.zeros((full_samples, 2), dtype=np.float64)
    for seg in timed_segments:
        with wave.open(seg["wav"], "rb") as wf:
            raw = wf.readframes(wf.getnframes())
            arr = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32767.0
            arr = arr.reshape(-1, 2)
        start_idx = int(round((seg["start"] + 0.20) * sr))
        end_idx = min(full_samples, start_idx + len(arr))
        copy_len = end_idx - start_idx
        if copy_len > 0:
            vo_full[start_idx:end_idx] += arr[:copy_len]

    vo_wav = os.path.join(WORK_DIR, "narration_bima_full.wav")
    pcm = (np.clip(vo_full, -1.0, 1.0) * 32767.0).astype(np.int16)
    with wave.open(vo_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

    return timed_segments, vo_wav, total_dur


def main() -> None:
    os.makedirs(WORK_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)

    scenes = [
        {
            "src": os.path.join(PHOTO_DIR, "IMG_20250917_141953.jpg"),
            "zoom": "in",
            "silhouette": True,  # Owner portrait shown ONLY 1x as silhouette + 40% blue overlay
            "vo": "Tahukah kamu, link penipuan atau phishing ternyata bisa kamu kenali hanya dalam lima detik sebelum telanjur diklik?",
        },
        {
            "src": os.path.join(PHOTO_DIR, "IMG_20261128_152239.jpg"),
            "zoom": "out",
            "silhouette": False,
            "vo": "Pertama, jangan langsung klik. Tahan atau arahkan kursor ke link-nya, lalu cek nama domain persis sebelum garis miring pertama. Jangan terkecoh kata resmi di bagian depan.",
        },
        {
            "src": os.path.join(PHOTO_DIR, "IMG_20260923_085930.jpg"),
            "zoom": "in",
            "silhouette": False,
            "vo": "Kedua, perhatikan huruf yang sengaja dimiripkan, seperti angka nol menggantikan huruf O. Dan waspadai pesan yang memaksa kamu panik atau buru-buru.",
        },
        {
            "src": os.path.join(PHOTO_DIR, "IMG_20260725_135420.jpg"),
            "zoom": "out",
            "silhouette": False,
            "vo": "Ketiga, jangan pernah salin kode aneh ke terminal atau menginstal file APK sembarangan. Kalau ragu, cek dulu link-nya di VirusTotal.",
        },
        {
            "src": os.path.join(PHOTO_DIR, "IMG_20261109_121510.jpg"),
            "zoom": "in",
            "silhouette": False,
            "vo": "Bagikan video ini ke rekan kerja atau keluarga biar makin aman. Follow akun ini untuk seri tips keamanan dan produktivitas IT berikutnya.",
        },
    ]

    timed_segments, vo_wav, total_dur = asyncio.run(build_all_narration(scenes))
    print(f"Total synced Reel duration: {total_dur:.2f}s")

    bg_wav = os.path.join(WORK_DIR, "backsound_cyber_96bpm.wav")
    print("Generating 96 BPM cyber-tech ambient backsound...")
    generate_cyber_backsound(bg_wav, duration=total_dur)

    concat_list = []
    for seg, sc in zip(timed_segments, scenes):
        i = seg["idx"]
        dur = seg["scene_dur"]
        ov_png = os.path.join(WORK_DIR, f"overlay_{i:02d}.png")
        clip_mp4 = os.path.join(WORK_DIR, f"scene_{i:02d}.mp4")
        print(f"Rendering scene {i}/{len(scenes)} ({dur:.2f}s)...")
        create_scene_overlay(ov_png, scene_id=i, total=len(scenes))
        prepare_photo_clip(sc["src"], ov_png, clip_mp4, dur, zoom_dir=sc["zoom"], silhouette=sc["silhouette"])
        concat_list.append(clip_mp4)

    concat_file = os.path.join(WORK_DIR, "concat.txt")
    with open(concat_file, "w", encoding="utf-8") as f:
        for p in concat_list:
            f.write(f"file '{p}'\n")

    concat_raw = os.path.join(WORK_DIR, "concat_raw.mp4")
    run_ffmpeg(["-f", "concat", "-safe", "0", "-i", concat_file, "-c", "copy", concat_raw])

    # Mix Bima voice (100% + normalize) with low cyber backsound (13% volume) + cyan progress bar
    print("Mixing Bima narration + backsound + cyber progress bar...")
    filter_complex = (
        f"color=c=#38BDF8:s={WIDTH}x10[bar];"
        f"[0:v][bar]overlay=x='-W+(W*t/{total_dur:.3f})':y={HEIGHT - 10}:shortest=1,format=yuv420p[v];"
        f"[1:a]volume=1.15[vo];"
        f"[2:a]volume=0.13[bg];"
        f"[vo][bg]amix=inputs=2:duration=first:dropout_transition=2,alimiter=limit=0.95[a]"
    )
    run_ffmpeg([
        "-i", concat_raw,
        "-i", vo_wav,
        "-i", bg_wav,
        "-filter_complex", filter_complex,
        "-map", "[v]", "-map", "[a]",
        "-t", f"{total_dur:.3f}",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
        "-movflags", "+faststart",
        FINAL_MP4,
    ])

    meta = {
        "output": FINAL_MP4,
        "status": "01_for_review",
        "narrator": f"Bima ({BIMA_VOICE})",
        "total_duration": round(total_dur, 2),
        "scenes": [{"scene": s["idx"], "vo_dur": round(s["vo_dur"], 2), "scene_dur": s["scene_dur"]} for s in timed_segments],
    }
    with open(os.path.join(WORK_DIR, "render_meta.json"), "w", encoding="utf-8") as mf:
        json.dump(meta, mf, indent=2)

    print("Done (for review):", FINAL_MP4)


if __name__ == "__main__":
    main()
