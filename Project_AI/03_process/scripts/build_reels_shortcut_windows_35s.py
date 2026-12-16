import os
import subprocess
import wave
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PHOTO_DIR = os.path.join(BASE_DIR, "02_assets", "photos")
WORK_DIR = os.path.join(BASE_DIR, "03_process", "staging", "reel_shortcut_35s")
OUT_DIR = os.path.join(BASE_DIR, "04_output", "01_for_review", "reels")
FINAL_MP4 = os.path.join(OUT_DIR, "reel_it_shortcut_windows_35s.mp4")

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"

WIDTH, HEIGHT = 1080, 1920
FPS = 30
TOTAL_DURATION = 35.0

NAVY = (13, 22, 40)
AMBER = (245, 166, 35)
CYAN = (56, 189, 248)
WHITE = (255, 255, 255)
CREAM = (232, 236, 244)
KEY_BG = (24, 36, 62)
KEY_BORDER = (96, 125, 175)


def run_ffmpeg(args: list[str]) -> None:
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + args
    subprocess.run(cmd, check=True)


def generate_upbeat_tech_backsound(wav_path: str, duration: float = 35.0, sr: int = 44100) -> None:
    """Synthesize a crisp 100 BPM upbeat tech groove for tutorial Reels."""
    n_samples = int(duration * sr)
    beat_len = 0.60  # 100 BPM
    bar_len = 2.40   # 4 beats per bar

    # Bright, modern tech progression: Am9 -> Fmaj7 -> Cmaj9 -> G6
    chords = [
        [220.00, 261.63, 329.63, 392.00, 493.88],
        [174.61, 220.00, 261.63, 329.63, 392.00],
        [130.81, 196.00, 246.94, 293.66, 329.63],
        [196.00, 246.94, 293.66, 329.63, 440.00],
    ]
    bass_notes = [110.00, 87.31, 65.41, 98.00]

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

        # Clean pluck synth chord on beats 1 and 2.5
        ep_l = np.zeros(seg_len)
        ep_r = np.zeros(seg_len)
        for trig in (0.0, 0.90, 1.50):
            off = int(trig * sr)
            if off < seg_len:
                tl = np.linspace(0, (seg_len - off) / sr, seg_len - off, endpoint=False)
                env = (1.0 - np.exp(-tl * 90.0)) * np.exp(-tl * 3.2)
                for i, f in enumerate(freqs[:4]):
                    pan = 0.3 + 0.4 * (i / 3.0)
                    tone = (0.7 * np.sin(2 * np.pi * f * tl) + 0.2 * np.sin(4 * np.pi * f * tl)) * env
                    ep_l[off:] += tone * (1.0 - pan) * 0.16
                    ep_r[off:] += tone * pan * 0.16

        # Punchy tech bassline on 8th-note groove
        bass = np.zeros(seg_len)
        for step in range(8):
            if step in (0, 2, 3, 4, 6):
                off = int(step * (beat_len / 2.0) * sr)
                if off < seg_len:
                    bl = np.linspace(0, (seg_len - off) / sr, seg_len - off, endpoint=False)
                    b_env = (1.0 - np.exp(-bl * 60.0)) * np.exp(-bl * 5.5)
                    bass[off:] += 0.32 * np.sin(2 * np.pi * bass_f * bl) * b_env

        left[start_s:end_s] += ep_l + bass
        right[start_s:end_s] += ep_r + bass

    # Crisp 100 BPM kick + hi-hat pulse
    rng = np.random.default_rng(7)
    num_beats = int(np.ceil(duration / beat_len))
    for b_idx in range(num_beats):
        pos = int(b_idx * beat_len * sr)
        if pos >= n_samples:
            break
        # Kick on every beat (clean four-on-the-floor tutorial pulse)
        k_len = min(int(0.14 * sr), n_samples - pos)
        kt = np.linspace(0, k_len / sr, k_len, endpoint=False)
        k_freq = 55.0 + 85.0 * np.exp(-kt * 35.0)
        kick = 0.24 * np.sin(2 * np.pi * np.cumsum(k_freq) / sr) * np.exp(-kt * 18.0)
        left[pos:pos + k_len] += kick
        right[pos:pos + k_len] += kick

        # Off-beat hi-hat
        hat_pos = pos + int((beat_len / 2.0) * sr)
        if hat_pos < n_samples:
            h_len = min(int(0.045 * sr), n_samples - hat_pos)
            ht = np.linspace(0, h_len / sr, h_len, endpoint=False)
            hat = 0.055 * rng.standard_normal(h_len) * np.exp(-ht * 65.0)
            left[hat_pos:hat_pos + h_len] += hat
            right[hat_pos:hat_pos + h_len] += hat

    # Soft fade-in & fade-out
    fade_in = int(0.4 * sr)
    fade_out = int(1.2 * sr)
    left[:fade_in] *= np.linspace(0, 1, fade_in)
    right[:fade_in] *= np.linspace(0, 1, fade_in)
    left[-fade_out:] *= np.linspace(1, 0, fade_out)
    right[-fade_out:] *= np.linspace(1, 0, fade_out)

    stereo = np.stack([left, right], axis=1)
    peak = np.max(np.abs(stereo)) + 1e-9
    stereo = np.clip(stereo / peak * 0.85, -1.0, 1.0)
    pcm = (stereo * 32767.0).astype(np.int16)

    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def apply_eyecatching_filter(im: Image.Image, silhouette: bool = False) -> Image.Image:
    """Apply +15% contrast/vibrancy, optional silhouette treatment, and 40% opacity blue overlay."""
    if silhouette:
        # High-contrast moody silhouette look: deepen shadows/midtones, preserve edge outline
        im = ImageEnhance.Color(im).enhance(0.25)
        im = ImageEnhance.Contrast(im).enhance(1.65)
        im = ImageEnhance.Brightness(im).enhance(0.55)
    else:
        im = ImageEnhance.Contrast(im).enhance(1.15)
        im = ImageEnhance.Color(im).enhance(1.15)
        im = ImageEnhance.Sharpness(im).enhance(1.08)

    # Overlay solid tech blue at 40% opacity (alpha = 102/255)
    base_rgba = im.convert("RGBA")
    blue_layer = Image.new("RGBA", base_rgba.size, (16, 74, 188, 102))
    composited = Image.alpha_composite(base_rgba, blue_layer)
    return composited.convert("RGB")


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


def draw_keycaps(draw: ImageDraw.ImageDraw, keys: list[str], center_y: int) -> int:
    """Draw a row of crisp 3D-style keyboard keycaps centered horizontally."""
    f_key = ImageFont.truetype(FONT_BOLD, 46)
    f_plus = ImageFont.truetype(FONT_BOLD, 44)
    pad_x = 34
    key_h = 96
    plus_w = 42
    widths = []
    for k in keys:
        kw = draw.textbbox((0, 0), k, font=f_key)[2] + pad_x * 2
        widths.append(kw)
    total_w = sum(widths) + plus_w * (len(keys) - 1)
    cur_x = (WIDTH - total_w) // 2

    for idx, (k, kw) in enumerate(zip(keys, widths)):
        # Drop shadow / 3D bottom lip
        draw.rounded_rectangle(
            [cur_x, center_y + 8, cur_x + kw, center_y + key_h + 8],
            radius=18,
            fill=(8, 12, 24, 240),
        )
        draw.rounded_rectangle(
            [cur_x, center_y, cur_x + kw, center_y + key_h],
            radius=18,
            fill=(*KEY_BG, 248),
            outline=(*AMBER, 230),
            width=3,
        )
        kb = draw.textbbox((0, 0), k, font=f_key)
        tx = cur_x + (kw - (kb[2] - kb[0])) // 2
        ty = center_y + (key_h - (kb[3] - kb[1])) // 2 - 4
        draw.text((tx, ty), k, font=f_key, fill=(*WHITE, 255))
        cur_x += kw
        if idx < len(keys) - 1:
            pb = draw.textbbox((0, 0), "+", font=f_plus)
            px = cur_x + (plus_w - (pb[2] - pb[0])) // 2
            py = center_y + (key_h - (pb[3] - pb[1])) // 2 - 4
            draw.text((px, py), "+", font=f_plus, fill=(*AMBER, 255))
            cur_x += plus_w
    return center_y + key_h


def create_overlay(
    out_png: str,
    idx: int,
    total: int,
    tag: str,
    headline: str,
    body: str,
    mode: str = "shortcut",
    keys: list[str] | None = None,
    footer: str = "",
) -> None:
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    f_header = ImageFont.truetype(FONT_BOLD, 30)
    f_tag = ImageFont.truetype(FONT_BOLD, 28)
    f_head = ImageFont.truetype(FONT_BOLD, 62 if mode == "shortcut" else 66)
    f_body = ImageFont.truetype(FONT_REG, 38)
    f_footer = ImageFont.truetype(FONT_BOLD, 30)

    # Top & bottom readability scrims
    for y in range(0, 260):
        alpha = int(175 * (1 - y / 260))
        draw.line([(0, y), (WIDTH, y)], fill=(*NAVY, alpha))

    if mode in ("hook", "cta"):
        grad_start = 820
        for y in range(grad_start, HEIGHT):
            t = (y - grad_start) / (HEIGHT - grad_start)
            alpha = int(238 * (t ** 1.05))
            draw.line([(0, y), (WIDTH, y)], fill=(*NAVY, alpha))
    else:
        grad_start = 760
        for y in range(grad_start, HEIGHT):
            t = (y - grad_start) / (HEIGHT - grad_start)
            alpha = int(246 * (t ** 0.95))
            draw.line([(0, y), (WIDTH, y)], fill=(*NAVY, alpha))

    # Top bar
    draw.text((76, 90), "@aa.rheev  •  IT Tips", font=f_header, fill=(*WHITE, 240))
    counter_txt = f"{idx:02d} / {total:02d}"
    cb = draw.textbbox((0, 0), counter_txt, font=f_header)
    draw.text((WIDTH - 76 - (cb[2] - cb[0]), 90), counter_txt, font=f_header, fill=(*AMBER, 245))

    max_w = WIDTH - 152

    if mode in ("hook", "cta"):
        tb = draw.textbbox((0, 0), tag, font=f_tag)
        tw = tb[2] - tb[0]
        th = tb[3] - tb[1]
        px = (WIDTH - (tw + 54)) // 2
        py = 1040
        draw.rounded_rectangle([px, py, px + tw + 54, py + th + 24], radius=14, fill=(*AMBER, 255))
        draw.text((px + 27, py + 10), tag, font=f_tag, fill=(*NAVY, 255))

        h_lines = wrap_text(draw, headline, f_head, max_w)
        y_cur = py + th + 54
        for line in h_lines:
            lb = draw.textbbox((0, 0), line, font=f_head)
            lx = (WIDTH - (lb[2] - lb[0])) // 2
            draw.text((lx, y_cur), line, font=f_head, fill=(*WHITE, 255))
            y_cur += (lb[3] - lb[1]) + 18

        draw.rectangle([(WIDTH // 2 - 90), y_cur + 16, (WIDTH // 2 + 90), y_cur + 22], fill=(*AMBER, 255))

        b_lines = wrap_text(draw, body, f_body, max_w - 40)
        y_cur += 52
        for line in b_lines:
            lb = draw.textbbox((0, 0), line, font=f_body)
            lx = (WIDTH - (lb[2] - lb[0])) // 2
            draw.text((lx, y_cur), line, font=f_body, fill=(*CREAM, 240))
            y_cur += (lb[3] - lb[1]) + 14

        if footer:
            fb = draw.textbbox((0, 0), footer, font=f_footer)
            fx = (WIDTH - (fb[2] - fb[0])) // 2
            draw.text((fx, 1710), footer, font=f_footer, fill=(*AMBER, 245))
    else:
        # Shortcut card mode: keycaps + headline + body anchored cleanly
        key_bottom = draw_keycaps(draw, keys or [], center_y=1030)

        tb = draw.textbbox((0, 0), tag, font=f_tag)
        draw.rectangle([76, key_bottom + 54, 86, key_bottom + 94], fill=(*AMBER, 255))
        draw.text((104, key_bottom + 56), tag, font=f_tag, fill=(*AMBER, 255))

        h_lines = wrap_text(draw, headline, f_head, max_w)
        y_cur = key_bottom + 118
        for line in h_lines:
            lb = draw.textbbox((0, 0), line, font=f_head)
            draw.text((76, y_cur), line, font=f_head, fill=(*WHITE, 255))
            y_cur += (lb[3] - lb[1]) + 16

        b_lines = wrap_text(draw, body, f_body, max_w)
        y_cur += 16
        for line in b_lines:
            lb = draw.textbbox((0, 0), line, font=f_body)
            draw.text((76, y_cur), line, font=f_body, fill=(*CREAM, 238))
            y_cur += (lb[3] - lb[1]) + 12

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
        im = apply_eyecatching_filter(im, silhouette=silhouette)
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


def main() -> None:
    os.makedirs(WORK_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)
    backsound_wav = os.path.join(WORK_DIR, "backsound_tech_35s.wav")
    print("Generating 100 BPM upbeat tech backsound...")
    generate_upbeat_tech_backsound(backsound_wav, duration=TOTAL_DURATION)

    scenes = [
        {
            "src": os.path.join(PHOTO_DIR, "IMG_20250917_141953.jpg"),
            "duration": 4.0,
            "mode": "hook",
            "tag": "TAHUKAH KAMU?",
            "headline": "4 Shortcut Windows Ini Bikin Kerja Jauh Lebih Cepat!",
            "body": "Bawaan Windows—tanpa install aplikasi tambahan.",
            "footer": "",
            "zoom": "in",
            "silhouette": True,
        },
        {
            "src": os.path.join(PHOTO_DIR, "IMG_20261128_152239.jpg"),
            "duration": 6.5,
            "mode": "shortcut",
            "keys": ["Win", "V"],
            "tag": "SHORTCUT 01",
            "headline": "Riwayat Copy-Paste",
            "body": "Lihat semua teks & gambar yang baru saja kamu copy—tidak perlu bolak-balik Ctrl+C lagi.",
            "zoom": "out",
        },
        {
            "src": os.path.join(PHOTO_DIR, "IMG_20260725_135420.jpg"),
            "duration": 6.5,
            "mode": "shortcut",
            "keys": ["Ctrl", "Shift", "T"],
            "tag": "SHORTCUT 02",
            "headline": "Buka Tab yang Tertutup",
            "body": "Tab browser tidak sengaja ketutup? Tekan kombinasi ini, tab langsung kembali utuh.",
            "zoom": "in",
        },
        {
            "src": os.path.join(PHOTO_DIR, "IMG_20260923_085930.jpg"),
            "duration": 6.5,
            "mode": "shortcut",
            "keys": ["Win", "Shift", "S"],
            "tag": "SHORTCUT 03",
            "headline": "Screenshot Area Instan",
            "body": "Pilih area layar mana saja untuk langsung di-capture dan tempel ke chat atau dokumen.",
            "zoom": "out",
        },
        {
            "src": os.path.join(PHOTO_DIR, "IMG_20261109_121510.jpg"),
            "duration": 6.5,
            "mode": "shortcut",
            "keys": ["Win", "L"],
            "tag": "SHORTCUT 04",
            "headline": "Kunci Layar Seketika",
            "body": "Wajib dipakai setiap kali kamu meninggalkan meja kerja agar data tetap aman.",
            "zoom": "in",
        },
        {
            "src": os.path.join(PHOTO_DIR, "IMG_20261128_152335.jpg"),
            "duration": 5.0,
            "mode": "cta",
            "tag": "SIMPAN BIAR TIDAK LUPA",
            "headline": "Mana yang Baru Kamu Tahu Hari Ini?",
            "body": "Tulis nomornya di komentar & bagikan ke rekan kerja kamu.",
            "footer": "Arief Dharmaa  |  @aa.rheev",
            "zoom": "out",
            "silhouette": False,
        },
    ]

    concat_list = []
    for i, sc in enumerate(scenes, start=1):
        ov_png = os.path.join(WORK_DIR, f"overlay_{i:02d}.png")
        clip_mp4 = os.path.join(WORK_DIR, f"scene_{i:02d}.mp4")
        print(f"Rendering scene {i}/{len(scenes)} ({sc['tag']})...")
        create_overlay(
            ov_png,
            idx=i,
            total=len(scenes),
            tag=sc["tag"],
            headline=sc["headline"],
            body=sc["body"],
            mode=sc["mode"],
            keys=sc.get("keys"),
            footer=sc.get("footer", ""),
        )
        prepare_photo_clip(
            sc["src"], ov_png, clip_mp4, sc["duration"], sc.get("zoom", "in"), silhouette=sc.get("silhouette", False)
        )
        concat_list.append(clip_mp4)

    concat_file = os.path.join(WORK_DIR, "concat.txt")
    with open(concat_file, "w", encoding="utf-8") as f:
        for p in concat_list:
            f.write(f"file '{p}'\n")

    concat_raw = os.path.join(WORK_DIR, "concat_raw.mp4")
    run_ffmpeg(["-f", "concat", "-safe", "0", "-i", concat_file, "-c", "copy", concat_raw])

    print("Adding amber progress bar & muxing audio...")
    vf_bar = (
        f"color=c=#F5A623:s={WIDTH}x10[bar];"
        f"[0:v][bar]overlay=x='-W+(W*t/{TOTAL_DURATION})':y={HEIGHT - 10}:shortest=1,format=yuv420p[v]"
    )
    run_ffmpeg([
        "-i", concat_raw,
        "-i", backsound_wav,
        "-filter_complex", vf_bar,
        "-map", "[v]", "-map", "1:a",
        "-t", f"{TOTAL_DURATION:.3f}",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
        "-movflags", "+faststart",
        FINAL_MP4,
    ])
    print("Done:", FINAL_MP4)


if __name__ == "__main__":
    main()
