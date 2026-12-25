import os
import subprocess
import wave
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC_VIDEO = os.path.join(BASE_DIR, "02_assets", "videos", "touring_usia_40_plus.mp4")
WORK_DIR = os.path.join(BASE_DIR, "03_process", "staging", "reel_touring_40plus")
OUT_DIR = os.path.join(BASE_DIR, "04_output", "01_for_review", "reels")
FINAL_MP4 = os.path.join(OUT_DIR, "reel_touring_usia_40_plus.mp4")

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"
FONT_ITALIC = r"C:\Windows\Fonts\segoeuii.ttf"

WIDTH, HEIGHT = 1080, 1920
FPS = 30

# Cinema theater window inside 1080x1920 so bike, helmet removal, onlookers & eagle stay 100% visible
WIN_W, WIN_H = 1080, 608
WIN_Y = 580

NAVY = (10, 20, 42)
BLUE_OV = (18, 76, 196)
AMBER = (245, 166, 35)
CYAN = (56, 189, 248)
WHITE = (255, 255, 255)
CREAM = (232, 238, 248)


def run_ffmpeg(args: list[str]) -> None:
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + args
    subprocess.run(cmd, check=True)


def probe_duration(path: str) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            path,
        ],
        text=True,
    ).strip()
    return float(out)


def generate_uplifting_travel_lofi(wav_path: str, duration: float, intro_dur: float, sr: int = 44100) -> None:
    """Uplifting warm acoustic/Rhodes travel lo-fi bed: 10% under spoken opening, swelling to 75% on freeze slides."""
    n_samples = int(round(duration * sr))
    beat_len = 0.652  # ~92 BPM uplifting road-trip groove
    bar_len = beat_len * 4.0

    # Warm uplifting progression: Fmaj9 -> Cmaj7 -> Dm9 -> Bbmaj7
    chords = [
        [174.61, 220.00, 261.63, 329.63],
        [130.81, 164.81, 196.00, 246.94],
        [146.83, 174.61, 220.00, 261.63],
        [116.54, 146.83, 174.61, 220.00],
    ]
    bass_notes = [87.31, 65.41, 73.42, 58.27]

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

        # Warm electric piano + acoustic strum on beats 1 and 3
        ep_l = np.zeros(seg_len)
        ep_r = np.zeros(seg_len)
        for beat_off in (0.0, beat_len * 2.0):
            for i, f in enumerate(freqs):
                off = int((beat_off + i * 0.042) * sr)
                if off < seg_len:
                    tl = np.linspace(0, (seg_len - off) / sr, seg_len - off, endpoint=False)
                    env = (1.0 - np.exp(-tl * 80.0)) * np.exp(-tl * 1.6)
                    tone = (0.68 * np.sin(2 * np.pi * f * tl) + 0.18 * np.sin(4 * np.pi * f * tl) * np.exp(-tl * 3.0)) * env
                    pan = 0.30 + 0.40 * (i / 3.0)
                    ep_l[off:] += tone * (1.0 - pan) * 0.24
                    ep_r[off:] += tone * pan * 0.24

        # Gentle uplifting octave pluck on beat 4
        m_off = int((beat_len * 3.0) * sr)
        if m_off < seg_len:
            ml = np.linspace(0, (seg_len - m_off) / sr, seg_len - m_off, endpoint=False)
            m_env = (1.0 - np.exp(-ml * 90.0)) * np.exp(-ml * 2.5)
            m_tone = 0.09 * np.sin(2 * np.pi * (freqs[-1] * 2.0) * ml) * m_env
            ep_l[m_off:] += m_tone * 0.45
            ep_r[m_off:] += m_tone * 0.55

        pad_env = np.sin(np.pi * lt / (seg_len / sr)) ** 0.65
        pad = sum(0.08 * np.sin(2 * np.pi * f * lt) for f in freqs[:3]) * pad_env

        bass_env = (1.0 - np.exp(-lt * 25.0)) * np.exp(-lt * 0.5)
        bass = 0.30 * np.sin(2 * np.pi * bass_f * lt) * bass_env

        left[start_s:end_s] += ep_l + pad + bass
        right[start_s:end_s] += ep_r + pad + bass

    rng = np.random.default_rng(40)
    num_beats = int(np.ceil(duration / beat_len))
    for b_idx in range(num_beats):
        pos = int(b_idx * beat_len * sr)
        if pos >= n_samples:
            break
        if b_idx % 2 == 0:
            k_len = min(int(0.15 * sr), n_samples - pos)
            kt = np.linspace(0, k_len / sr, k_len, endpoint=False)
            k_freq = 54.0 + 70.0 * np.exp(-kt * 28.0)
            kick = 0.19 * np.sin(2 * np.pi * np.cumsum(k_freq) / sr) * np.exp(-kt * 15.0)
            left[pos:pos + k_len] += kick
            right[pos:pos + k_len] += kick
        else:
            s_len = min(int(0.05 * sr), n_samples - pos)
            st = np.linspace(0, s_len / sr, s_len, endpoint=False)
            brush = 0.04 * rng.standard_normal(s_len) * np.exp(-st * 55.0)
            left[pos:pos + s_len] += brush
            right[pos:pos + s_len] += brush

    t = np.linspace(0, duration, n_samples, endpoint=False)
    gain = np.where(t < intro_dur, 0.10, 0.75)
    trans = (t >= intro_dur) & (t < intro_dur + 0.85)
    gain[trans] = 0.10 + (0.75 - 0.10) * ((t[trans] - intro_dur) / 0.85)

    fade_in = min(int(0.4 * sr), n_samples)
    fade_out = min(int(1.2 * sr), n_samples)
    gain[:fade_in] *= np.linspace(0, 1, fade_in)
    gain[-fade_out:] *= np.linspace(1, 0, fade_out)

    stereo = np.stack([left * gain, right * gain], axis=1)
    peak = np.max(np.abs(stereo)) + 1e-9
    if peak > 0.88:
        stereo = stereo / peak * 0.88
    pcm = (np.clip(stereo, -1.0, 1.0) * 32767.0).astype(np.int16)

    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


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


def draw_centered_block(
    draw: ImageDraw.ImageDraw,
    lines: list[str],
    y: int,
    font: ImageFont.FreeTypeFont,
    fill: tuple,
    gap: int = 14,
) -> int:
    for line in lines:
        bb = draw.textbbox((0, 0), line, font=font)
        x = (WIDTH - (bb[2] - bb[0])) // 2
        draw.text((x, y), line, font=font, fill=fill)
        y += (bb[3] - bb[1]) + gap
    return y


def draw_pill_centered(draw: ImageDraw.ImageDraw, text: str, y: int, font: ImageFont.FreeTypeFont, bg: tuple, fg: tuple) -> None:
    tb = draw.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    pw, ph = tw + 56, th + 28
    px = (WIDTH - pw) // 2
    draw.rounded_rectangle([px, y, px + pw, y + ph], radius=14, fill=(*bg, 250))
    draw.text((px + 28 - tb[0], y + (ph - th) // 2 - tb[1]), text, font=font, fill=(*fg, 255))


def make_opening_chrome_png(out_png: str) -> None:
    """Viral hook banner + header chrome over the 1080x1920 opening vertical frame."""
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Top dark navy gradient scrim so header, hook & sub-hook pop clearly against misty sky
    for y in range(0, 540):
        al = int(215 * (1 - y / 540) ** 0.75)
        draw.line([(0, y), (WIDTH, y)], fill=(*NAVY, al))

    f_top = ImageFont.truetype(FONT_BOLD, 30)
    f_tag = ImageFont.truetype(FONT_BOLD, 28)
    f_hook = ImageFont.truetype(FONT_BOLD, 52)
    f_sub = ImageFont.truetype(FONT_REG, 32)

    draw.text((70, 92), "@aa.rheev  •  Usia 40+ Series", font=f_top, fill=(*WHITE, 235))
    cb = draw.textbbox((0, 0), "01 / 03", font=f_top)
    draw.text((WIDTH - 70 - (cb[2] - cb[0]), 92), "01 / 03", font=f_top, fill=(*AMBER, 245))

    draw_pill_centered(draw, "USIA 40+ BUKAN AKHIR", 226, f_tag, AMBER, NAVY)
    y_cur = draw_centered_block(draw, ["Untuk Kamu yang Merasa Terlambat..."], 312, f_hook, (*WHITE, 255), gap=10)
    draw_centered_block(draw, ["Tonton sampai elangnya mendarat di setang..."], y_cur + 4, f_sub, (*CYAN, 240), gap=8)

    # Decorative corner brackets framing cinema window
    draw.line([(0, WIN_Y - 3), (WIDTH, WIN_Y - 3)], fill=(*CYAN, 190), width=4)
    draw.line([(0, WIN_Y + WIN_H + 2), (WIDTH, WIN_Y + WIN_H + 2)], fill=(*CYAN, 190), width=4)

    img.save(out_png)


def make_subtitle_png(out_png: str, text: str) -> None:
    """Crisp subtitle pill placed cleanly below the cinema window."""
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    f_sub = ImageFont.truetype(FONT_BOLD, 42)
    lines = wrap_text(draw, text, f_sub, WIDTH - 180)
    line_heights = [draw.textbbox((0, 0), l, font=f_sub)[3] - draw.textbbox((0, 0), l, font=f_sub)[1] for l in lines]
    total_h = sum(line_heights) + max(0, len(lines) - 1) * 14
    box_top = 1280
    box_bot = box_top + total_h + 52
    draw.rounded_rectangle([70, box_top, WIDTH - 70, box_bot], radius=22, fill=(*NAVY, 225), outline=(*AMBER, 210), width=3)
    draw_centered_block(draw, lines, box_top + 24, f_sub, (*WHITE, 255), gap=14)
    img.save(out_png)


def build_freeze_base_images(last_frame_jpg: str, plain_bg_png: str, blue_bg_png: str) -> None:
    """Build exact match-cut frozen frame (plain AND 45% blue overlay) for smooth transition."""
    with Image.open(last_frame_jpg) as fg:
        fg = fg.convert("RGB")
        scale_h = HEIGHT
        scale_w = int(fg.width * (scale_h / fg.height))
        bg_big = fg.resize((scale_w, scale_h), Image.Resampling.LANCZOS)
        left = (scale_w - WIDTH) // 2
        bg_crop = bg_big.crop((left, 0, left + WIDTH, HEIGHT))
        bg_blur = bg_crop.filter(ImageFilter.GaussianBlur(radius=28))
        bg_blur = ImageEnhance.Brightness(bg_blur).enhance(0.45)

        fg_win = fg.resize((WIN_W, WIN_H), Image.Resampling.LANCZOS)
        fg_win = ImageEnhance.Contrast(fg_win).enhance(1.06)
        fg_win = ImageEnhance.Color(fg_win).enhance(1.10)

        canvas = bg_blur.copy()
        canvas.paste(fg_win, (0, WIN_Y))
        canvas.save(plain_bg_png)

        # Apply 45% blue overlay across the frozen canvas
        base_rgba = canvas.convert("RGBA")
        blue_layer = Image.new("RGBA", (WIDTH, HEIGHT), (*BLUE_OV, 115))
        composited = Image.alpha_composite(base_rgba, blue_layer)
        draw_v = ImageDraw.Draw(composited)
        for y in range(0, 340):
            al = int(170 * (1 - y / 340))
            draw_v.line([(0, y), (WIDTH, y)], fill=(*NAVY, al))
        for y in range(1060, HEIGHT):
            t = (y - 1060) / (HEIGHT - 1060)
            al = int(225 * (t ** 1.05))
            draw_v.line([(0, y), (WIDTH, y)], fill=(*NAVY, al))
        composited.convert("RGB").save(blue_bg_png)


def make_decorative_narrative_overlay(
    out_png: str,
    idx: int,
    total: int,
    tag: str,
    headline: str,
    body: str,
    quote_chip: str = "",
    footer: str = "",
) -> None:
    """Decorative narrative continuation card with corner tech brackets, quote chip & gold divider."""
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    f_top = ImageFont.truetype(FONT_BOLD, 30)
    f_tag = ImageFont.truetype(FONT_BOLD, 28)
    f_head = ImageFont.truetype(FONT_BOLD, 54)
    f_body = ImageFont.truetype(FONT_REG, 36)
    f_chip = ImageFont.truetype(FONT_ITALIC, 28)
    f_footer = ImageFont.truetype(FONT_BOLD, 30)

    draw.text((70, 92), "@aa.rheev  •  Usia 40+ Series", font=f_top, fill=(*WHITE, 235))
    cnt = f"{idx:02d} / {total:02d}"
    cb = draw.textbbox((0, 0), cnt, font=f_top)
    draw.text((WIDTH - 70 - (cb[2] - cb[0]), 92), cnt, font=f_top, fill=(*AMBER, 245))

    draw_pill_centered(draw, tag, 276, f_tag, AMBER, NAVY)

    draw.line([(0, WIN_Y - 3), (WIDTH, WIN_Y - 3)], fill=(*CYAN, 190), width=4)
    draw.line([(0, WIN_Y + WIN_H + 2), (WIDTH, WIN_Y + WIN_H + 2)], fill=(*CYAN, 190), width=4)

    # Decorative narrative card below frozen frame
    c_left, c_top, c_right, c_bot = 62, 1228, WIDTH - 62, 1712
    draw.rounded_rectangle(
        [c_left, c_top, c_right, c_bot],
        radius=28,
        fill=(*NAVY, 222),
        outline=(*CYAN, 170),
        width=2,
    )
    # Decorative gold corner accents on the narrative card
    accent = (*AMBER, 245)
    draw.line([(c_left + 26, c_top + 22), (c_left + 84, c_top + 22)], fill=accent, width=4)
    draw.line([(c_left + 26, c_top + 22), (c_left + 26, c_top + 74)], fill=accent, width=4)
    draw.line([(c_right - 84, c_bot - 22), (c_right - 26, c_bot - 22)], fill=accent, width=4)
    draw.line([(c_right - 26, c_bot - 74), (c_right - 26, c_bot - 22)], fill=accent, width=4)

    max_w = WIDTH - 208
    y_cur = c_top + 44
    if quote_chip:
        y_cur = draw_centered_block(draw, [quote_chip], y_cur, f_chip, (*CYAN, 235), gap=16)

    h_lines = wrap_text(draw, headline, f_head, max_w)
    y_cur = draw_centered_block(draw, h_lines, y_cur, f_head, (*WHITE, 255), gap=14)
    draw.rectangle([WIDTH // 2 - 90, y_cur + 8, WIDTH // 2 + 90, y_cur + 14], fill=(*AMBER, 255))
    b_lines = wrap_text(draw, body, f_body, max_w)
    draw_centered_block(draw, b_lines, y_cur + 38, f_body, (*CREAM, 245), gap=12)

    if footer:
        fb = draw.textbbox((0, 0), footer, font=f_footer)
        draw.text(((WIDTH - (fb[2] - fb[0])) // 2, 1748), footer, font=f_footer, fill=(*AMBER, 245))

    img.save(out_png)


def main() -> None:
    os.makedirs(WORK_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)

    intro_dur = probe_duration(SRC_VIDEO)
    slide_durs = [6.0, 5.5]  # Concise 2 freeze-frame reflection slides (~21.5s total for high completion!)
    total_dur = intro_dur + sum(slide_durs)
    print(f"Source opening video: {intro_dur:.2f}s | Combined total: {total_dur:.2f}s")

    chrome_png = os.path.join(WORK_DIR, "opening_chrome.png")
    make_opening_chrome_png(chrome_png)

    sub_specs = [
        (0.00, 3.60, "40+ bukan waktunya berhenti melangkah..."),
        (3.60, 6.50, '"Di usia 40 tahun ke atas, teruslah melangkah..."'),
        (6.50, intro_dur, '"...karena masa terbaik dalam hidupmu masih menanti."'),
    ]
    sub_pngs = []
    for i, (_, _, txt) in enumerate(sub_specs, start=1):
        sp = os.path.join(WORK_DIR, f"sub_{i:02d}.png")
        make_subtitle_png(sp, txt)
        sub_pngs.append(sp)

    part1_mp4 = os.path.join(WORK_DIR, "part1_opening.mp4")
    print("Rendering Part 1 (opening riding + eagle landing + subtitles)...")
    fc_part1 = (
        f"[0:v]fps={FPS},scale=-1:{HEIGHT}:force_original_aspect_ratio=increase,"
        f"crop={WIDTH}:{HEIGHT},gblur=sigma=26,eq=brightness=-0.22[bg];"
        f"[0:v]fps={FPS},scale={WIN_W}:{WIN_H},eq=contrast=1.06:saturation=1.10[fg];"
        f"[bg][fg]overlay=0:{WIN_Y}[v0];"
        f"[v0][1:v]overlay=0:0:format=auto[v1];"
        f"[v1][2:v]overlay=0:0:enable='between(t,{sub_specs[0][0]},{sub_specs[0][1]})'[v2];"
        f"[v2][3:v]overlay=0:0:enable='between(t,{sub_specs[1][0]},{sub_specs[1][1]})'[v3];"
        f"[v3][4:v]overlay=0:0:enable='between(t,{sub_specs[2][0]},{sub_specs[2][1]})',format=yuv420p[v]"
    )
    run_ffmpeg([
        "-i", SRC_VIDEO,
        "-loop", "1", "-i", chrome_png,
        "-loop", "1", "-i", sub_pngs[0],
        "-loop", "1", "-i", sub_pngs[1],
        "-loop", "1", "-i", sub_pngs[2],
        "-filter_complex", fc_part1,
        "-map", "[v]",
        "-t", f"{intro_dur:.3f}",
        "-an",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-r", str(FPS),
        part1_mp4,
    ])

    last_frame_jpg = os.path.join(WORK_DIR, "last_frame.jpg")
    run_ffmpeg(["-sseof", "-0.08", "-i", SRC_VIDEO, "-frames:v", "1", "-q:v", "2", last_frame_jpg])

    plain_bg_png = os.path.join(WORK_DIR, "freeze_plain.png")
    blue_bg_png = os.path.join(WORK_DIR, "freeze_blue.png")
    build_freeze_base_images(last_frame_jpg, plain_bg_png, blue_bg_png)

    slides = [
        {
            "idx": 2,
            "dur": slide_durs[0],
            "animate_blue": True,
            "tag": "CATATAN USIA 40+",
            "quote_chip": "— Lanjutan Refleksi —",
            "headline": "Bukan Terlambat, Justru Puncak Pengalaman.",
            "body": "Semua jatuh bangunmu dulu adalah bekal terkuat hari ini. Pelan di tanjakan tak masalah, asal jangan putar balik.",
            "footer": "",
        },
        {
            "idx": 3,
            "dur": slide_durs[1],
            "animate_blue": False,
            "tag": "SIMPAN & BAGIKAN",
            "quote_chip": "— Untuk Rekan Seperjuangan —",
            "headline": "Jangan Pernah Berhenti Berkarya!",
            "body": "Simpan pengingat ini, tag teman seangkatanmu, dan follow @aa.rheev untuk cerita & tips hidup usia 40+.",
            "footer": "Arief Dharmaa  |  @aa.rheev",
        },
    ]

    clip_paths = [part1_mp4]
    for sc in slides:
        ov_png = os.path.join(WORK_DIR, f"slide_{sc['idx']:02d}_ov.png")
        clip_mp4 = os.path.join(WORK_DIR, f"part_{sc['idx']:02d}.mp4")
        print(f"Rendering freeze-frame Slide {sc['idx']}/3 ({sc['tag']})...")
        make_decorative_narrative_overlay(
            ov_png,
            idx=sc["idx"],
            total=3,
            tag=sc["tag"],
            headline=sc["headline"],
            body=sc["body"],
            quote_chip=sc["quote_chip"],
            footer=sc["footer"],
        )
        if sc["animate_blue"]:
            fc_slide = (
                f"[0:v]format=rgba[plain];"
                f"[1:v]format=rgba,fade=t=in:st=0:d=0.9:alpha=1[blue];"
                f"[plain][blue]overlay=0:0:shortest=1[bg];"
                f"[2:v]format=rgba,fade=t=in:st=0.25:d=0.55:alpha=1[ov];"
                f"[bg][ov]overlay=0:0:shortest=1,format=yuv420p[v]"
            )
            run_ffmpeg([
                "-loop", "1", "-i", plain_bg_png,
                "-loop", "1", "-i", blue_bg_png,
                "-loop", "1", "-i", ov_png,
                "-filter_complex", fc_slide,
                "-map", "[v]",
                "-t", f"{sc['dur']:.3f}",
                "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-r", str(FPS),
                clip_mp4,
            ])
        else:
            fc_slide = (
                f"[0:v]format=rgba[bg];"
                f"[1:v]format=rgba,fade=t=in:st=0:d=0.45:alpha=1[ov];"
                f"[bg][ov]overlay=0:0:shortest=1,format=yuv420p[v]"
            )
            run_ffmpeg([
                "-loop", "1", "-i", blue_bg_png,
                "-loop", "1", "-i", ov_png,
                "-filter_complex", fc_slide,
                "-map", "[v]",
                "-t", f"{sc['dur']:.3f}",
                "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-r", str(FPS),
                clip_mp4,
            ])
        clip_paths.append(clip_mp4)

    concat_txt = os.path.join(WORK_DIR, "concat.txt")
    with open(concat_txt, "w", encoding="utf-8") as f:
        for p in clip_paths:
            f.write(f"file '{p}'\n")
    concat_raw = os.path.join(WORK_DIR, "concat_raw.mp4")
    run_ffmpeg(["-f", "concat", "-safe", "0", "-i", concat_txt, "-c", "copy", concat_raw])

    orig_wav = os.path.join(WORK_DIR, "opening_orig.wav")
    run_ffmpeg(["-i", SRC_VIDEO, "-ar", "44100", "-ac", "2", orig_wav])

    bg_wav = os.path.join(WORK_DIR, "uplifting_travel_bg.wav")
    print("Generating uplifting travel lo-fi backsound...")
    generate_uplifting_travel_lofi(bg_wav, duration=total_dur, intro_dur=intro_dur)

    print("Mixing original audio + music swell + progress bar...")
    fc_final = (
        f"color=c=#F5A623:s={WIDTH}x10[bar];"
        f"[0:v][bar]overlay=x='-W+(W*t/{total_dur:.3f})':y={HEIGHT - 10}:shortest=1,format=yuv420p[v];"
        f"[1:a]apad=whole_dur={total_dur:.3f}[orig];"
        f"[orig][2:a]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]"
    )
    run_ffmpeg([
        "-i", concat_raw,
        "-i", orig_wav,
        "-i", bg_wav,
        "-filter_complex", fc_final,
        "-map", "[v]", "-map", "[a]",
        "-t", f"{total_dur:.3f}",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
        "-movflags", "+faststart",
        FINAL_MP4,
    ])
    print("Done (for review):", FINAL_MP4)


if __name__ == "__main__":
    main()
