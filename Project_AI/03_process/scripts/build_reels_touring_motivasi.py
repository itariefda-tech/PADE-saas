import os
import subprocess
import wave
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC_VIDEO = os.path.join(BASE_DIR, "02_assets", "videos", "touring-motor.mp4")
WORK_DIR = os.path.join(BASE_DIR, "03_process", "staging", "reel_touring_motivasi")
OUT_DIR = os.path.join(BASE_DIR, "04_output", "01_for_review", "reels")
FINAL_MP4 = os.path.join(OUT_DIR, "reel_touring_motivasi_mie_instan.mp4")

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"

WIDTH, HEIGHT = 1080, 1920
FPS = 30

# Cinema theater window placement inside 1080x1920 so eagle + bike + speaker are 100% visible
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


def generate_travel_acoustic_lofi(wav_path: str, duration: float, intro_dur: float, sr: int = 44100) -> None:
    """Warm acoustic/Rhodes travel lo-fi bed: low (11%) under opening dialog, swelling smoothly (75%) on freeze slides."""
    n_samples = int(round(duration * sr))
    beat_len = 0.6667  # 90 BPM warm road-trip chill
    bar_len = beat_len * 4.0

    # Uplifting warm progression: Gmaj7 -> Em9 -> Cmaj9 -> D6
    chords = [
        [196.00, 246.94, 293.66, 369.99],
        [164.81, 196.00, 246.94, 293.66],
        [130.81, 164.81, 196.00, 293.66],
        [146.83, 185.00, 220.00, 246.94],
    ]
    bass_notes = [98.00, 82.41, 65.41, 73.42]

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

        # Warm guitar/Rhodes strum arpeggio on beat 1 & beat 3
        ep_l = np.zeros(seg_len)
        ep_r = np.zeros(seg_len)
        for beat_off in (0.0, 1.333):
            for i, f in enumerate(freqs):
                off = int((beat_off + i * 0.045) * sr)
                if off < seg_len:
                    tl = np.linspace(0, (seg_len - off) / sr, seg_len - off, endpoint=False)
                    env = (1.0 - np.exp(-tl * 75.0)) * np.exp(-tl * 1.65)
                    tone = (0.68 * np.sin(2 * np.pi * f * tl) + 0.18 * np.sin(4 * np.pi * f * tl) * np.exp(-tl * 3.0)) * env
                    pan = 0.32 + 0.36 * (i / 3.0)
                    ep_l[off:] += tone * (1.0 - pan) * 0.24
                    ep_r[off:] += tone * pan * 0.24

        # Soft airy pad
        pad_env = np.sin(np.pi * lt / (seg_len / sr)) ** 0.65
        pad = sum(0.08 * np.sin(2 * np.pi * f * lt) for f in freqs[:3]) * pad_env

        # Warm sub bass
        bass_env = (1.0 - np.exp(-lt * 25.0)) * np.exp(-lt * 0.5)
        bass = 0.30 * np.sin(2 * np.pi * bass_f * lt) * bass_env

        left[start_s:end_s] += ep_l + pad + bass
        right[start_s:end_s] += ep_r + pad + bass

    # Soft lo-fi kick & brush shaker
    rng = np.random.default_rng(19)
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

    # Dynamic ducking envelope: 11% during Part 1 dialog, ramps smoothly to 75% across 0.9s after intro_dur
    t = np.linspace(0, duration, n_samples, endpoint=False)
    gain = np.where(t < intro_dur, 0.11, 0.75)
    trans = (t >= intro_dur) & (t < intro_dur + 0.9)
    gain[trans] = 0.11 + (0.75 - 0.11) * ((t[trans] - intro_dur) / 0.9)

    fade_in = min(int(0.4 * sr), n_samples)
    fade_out = min(int(1.4 * sr), n_samples)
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


def make_opening_chrome_png(out_png: str) -> None:
    """Top hook banner & header chrome over the 1080x1920 opening vertical canvas."""
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    f_top = ImageFont.truetype(FONT_BOLD, 30)
    f_tag = ImageFont.truetype(FONT_BOLD, 28)
    f_hook = ImageFont.truetype(FONT_BOLD, 54)
    f_sub = ImageFont.truetype(FONT_REG, 32)

    # Top bar
    draw.text((70, 92), "@aa.rheev  •  Touring Story", font=f_top, fill=(*WHITE, 235))
    cb = draw.textbbox((0, 0), "01 / 04", font=f_top)
    draw.text((WIDTH - 70 - (cb[2] - cb[0]), 92), "01 / 04", font=f_top, fill=(*AMBER, 245))

    # Top Hook Banner above cinema frame (y=220..520)
    tag = "FILOSOFI ANAK TOURING"
    tb = draw.textbbox((0, 0), tag, font=f_tag)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    pw, ph = tw + 56, th + 28
    px, py = (WIDTH - pw) // 2, 226
    draw.rounded_rectangle([px, py, px + pw, py + ph], radius=14, fill=(*AMBER, 250))
    draw.text((px + 28 - tb[0], py + (ph - th) // 2 - tb[1]), tag, font=f_tag, fill=(*NAVY, 255))

    y_cur = draw_centered_block(draw, ["Pelajaran Hidup di Kebun Teh"], 315, f_hook, (*WHITE, 255), gap=10)
    draw_centered_block(draw, ["Tonton sampai elangnya mendarat..."], y_cur + 4, f_sub, (*CYAN, 240), gap=8)

    # Thin glowing border framing the 16:9 cinema window
    draw.line([(0, WIN_Y - 3), (WIDTH, WIN_Y - 3)], fill=(*CYAN, 180), width=4)
    draw.line([(0, WIN_Y + WIN_H + 2), (WIDTH, WIN_Y + WIN_H + 2)], fill=(*CYAN, 180), width=4)

    img.save(out_png)


def make_subtitle_png(out_png: str, text: str) -> None:
    """Crisp subtitle pill placed below the cinema window (y=1270)."""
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
    """Create the exact match-cut frozen frame (plain AND with 48% blue overlay) for smooth animated transition."""
    with Image.open(last_frame_jpg) as fg:
        fg = fg.convert("RGB")
        # 1) Full-screen blurred dark mountain backdrop
        scale_h = HEIGHT
        scale_w = int(fg.width * (scale_h / fg.height))
        bg_big = fg.resize((scale_w, scale_h), Image.Resampling.LANCZOS)
        left = (scale_w - WIDTH) // 2
        bg_crop = bg_big.crop((left, 0, left + WIDTH, HEIGHT))
        bg_blur = bg_crop.filter(ImageFilter.GaussianBlur(radius=28))
        bg_blur = ImageEnhance.Brightness(bg_blur).enhance(0.45)

        # 2) Sharp cinema window centered at WIN_Y
        fg_win = fg.resize((WIN_W, WIN_H), Image.Resampling.LANCZOS)
        fg_win = ImageEnhance.Contrast(fg_win).enhance(1.06)
        fg_win = ImageEnhance.Color(fg_win).enhance(1.10)

        canvas = bg_blur.copy()
        canvas.paste(fg_win, (0, WIN_Y))
        canvas.save(plain_bg_png)

        # 3) Apply signature rich blue overlay (48% opacity) across the frozen canvas
        base_rgba = canvas.convert("RGBA")
        blue_layer = Image.new("RGBA", (WIDTH, HEIGHT), (*BLUE_OV, 122))
        composited = Image.alpha_composite(base_rgba, blue_layer)
        # Subtle navy vertical vignette so narrative text reads effortlessly
        draw_v = ImageDraw.Draw(composited)
        for y in range(0, 340):
            al = int(170 * (1 - y / 340))
            draw_v.line([(0, y), (WIDTH, y)], fill=(*NAVY, al))
        for y in range(1060, HEIGHT):
            t = (y - 1060) / (HEIGHT - 1060)
            al = int(225 * (t ** 1.05))
            draw_v.line([(0, y), (WIDTH, y)], fill=(*NAVY, al))
        composited.convert("RGB").save(blue_bg_png)


def make_narrative_slide_overlay(
    out_png: str,
    idx: int,
    total: int,
    tag: str,
    headline: str,
    body: str,
    footer: str = "",
) -> None:
    """Create crisp continuation narrative overlay over the frozen blue-tinted slide."""
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    f_top = ImageFont.truetype(FONT_BOLD, 30)
    f_tag = ImageFont.truetype(FONT_BOLD, 28)
    f_head = ImageFont.truetype(FONT_BOLD, 56)
    f_body = ImageFont.truetype(FONT_REG, 38)
    f_footer = ImageFont.truetype(FONT_BOLD, 30)

    # Top bar
    draw.text((70, 92), "@aa.rheev  •  Touring Story", font=f_top, fill=(*WHITE, 235))
    cnt = f"{idx:02d} / {total:02d}"
    cb = draw.textbbox((0, 0), cnt, font=f_top)
    draw.text((WIDTH - 70 - (cb[2] - cb[0]), 92), cnt, font=f_top, fill=(*AMBER, 245))

    # Top title reminder above frozen cinema frame
    tb = draw.textbbox((0, 0), tag, font=f_tag)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    pw, ph = tw + 56, th + 28
    px, py = (WIDTH - pw) // 2, 276
    draw.rounded_rectangle([px, py, px + pw, py + ph], radius=14, fill=(*AMBER, 250))
    draw.text((px + 28 - tb[0], py + (ph - th) // 2 - tb[1]), tag, font=f_tag, fill=(*NAVY, 255))

    # Thin glowing border matching opening frame
    draw.line([(0, WIN_Y - 3), (WIDTH, WIN_Y - 3)], fill=(*CYAN, 180), width=4)
    draw.line([(0, WIN_Y + WIN_H + 2), (WIDTH, WIN_Y + WIN_H + 2)], fill=(*CYAN, 180), width=4)

    # Narrative Card below the frozen frame (y=1240..1710)
    card_top = 1235
    draw.rounded_rectangle(
        [62, card_top, WIDTH - 62, 1705],
        radius=28,
        fill=(*NAVY, 215),
        outline=(*CYAN, 200),
        width=3,
    )
    max_w = WIDTH - 196
    h_lines = wrap_text(draw, headline, f_head, max_w)
    y_cur = draw_centered_block(draw, h_lines, card_top + 42, f_head, (*WHITE, 255), gap=14)
    draw.rectangle([WIDTH // 2 - 90, y_cur + 10, WIDTH // 2 + 90, y_cur + 16], fill=(*AMBER, 255))
    b_lines = wrap_text(draw, body, f_body, max_w)
    draw_centered_block(draw, b_lines, y_cur + 42, f_body, (*CREAM, 245), gap=12)

    if footer:
        fb = draw.textbbox((0, 0), footer, font=f_footer)
        draw.text(((WIDTH - (fb[2] - fb[0])) // 2, 1745), footer, font=f_footer, fill=(*AMBER, 245))

    img.save(out_png)


def main() -> None:
    os.makedirs(WORK_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)

    intro_dur = probe_duration(SRC_VIDEO)
    slide_durs = [6.0, 6.0, 5.0]  # Slide 2 (with 1.0s incoming blue overlay), Slide 3, Slide 4 CTA
    total_dur = intro_dur + sum(slide_durs)
    print(f"Source opening video: {intro_dur:.2f}s | Combined total: {total_dur:.2f}s")

    # 1. Extract opening chrome + 4 synced subtitle overlays
    chrome_png = os.path.join(WORK_DIR, "opening_chrome.png")
    make_opening_chrome_png(chrome_png)

    sub_specs = [
        (0.00, 2.35, "Ingat teman-teman, hidup itu seperti mie instan."),
        (2.35, 5.05, "Jangan terlalu banyak berharap pada bumbunya..."),
        (5.05, 7.65, "Yang penting kuahnya hangat dan terus berjuang!"),
        (7.65, intro_dur, "Tetap semangat... dan jangan lupa sarapan!"),
    ]
    sub_pngs = []
    for i, (_, _, txt) in enumerate(sub_specs, start=1):
        sp = os.path.join(WORK_DIR, f"sub_{i:02d}.png")
        make_subtitle_png(sp, txt)
        sub_pngs.append(sp)

    # Render Part 1 (0 -> intro_dur): blurred mountain backdrop + crisp 16:9 cinema window + chrome + live subtitles
    part1_mp4 = os.path.join(WORK_DIR, "part1_opening.mp4")
    print("Rendering Part 1 (opening touring video + subtitles)...")
    fc_part1 = (
        f"[0:v]fps={FPS},scale=-1:{HEIGHT}:force_original_aspect_ratio=increase,"
        f"crop={WIDTH}:{HEIGHT},gblur=sigma=26,eq=brightness=-0.22[bg];"
        f"[0:v]fps={FPS},scale={WIN_W}:{WIN_H},eq=contrast=1.06:saturation=1.10[fg];"
        f"[bg][fg]overlay=0:{WIN_Y}[v0];"
        f"[v0][1:v]overlay=0:0:format=auto[v1];"
        f"[v1][2:v]overlay=0:0:enable='between(t,{sub_specs[0][0]},{sub_specs[0][1]})'[v2];"
        f"[v2][3:v]overlay=0:0:enable='between(t,{sub_specs[1][0]},{sub_specs[1][1]})'[v3];"
        f"[v3][4:v]overlay=0:0:enable='between(t,{sub_specs[2][0]},{sub_specs[2][1]})'[v4];"
        f"[v4][5:v]overlay=0:0:enable='between(t,{sub_specs[3][0]},{sub_specs[3][1]})',format=yuv420p[v]"
    )
    run_ffmpeg([
        "-i", SRC_VIDEO,
        "-loop", "1", "-i", chrome_png,
        "-loop", "1", "-i", sub_pngs[0],
        "-loop", "1", "-i", sub_pngs[1],
        "-loop", "1", "-i", sub_pngs[2],
        "-loop", "1", "-i", sub_pngs[3],
        "-filter_complex", fc_part1,
        "-map", "[v]",
        "-t", f"{intro_dur:.3f}",
        "-an",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-r", str(FPS),
        part1_mp4,
    ])

    # 2. Extract exact final frame of opening video for seamless freeze-frame match cut
    last_frame_jpg = os.path.join(WORK_DIR, "last_frame.jpg")
    run_ffmpeg(["-sseof", "-0.08", "-i", SRC_VIDEO, "-frames:v", "1", "-q:v", "2", last_frame_jpg])

    plain_bg_png = os.path.join(WORK_DIR, "freeze_plain.png")
    blue_bg_png = os.path.join(WORK_DIR, "freeze_blue.png")
    build_freeze_base_images(last_frame_jpg, plain_bg_png, blue_bg_png)

    # 3. Render Slide 2, Slide 3, Slide 4 over the frozen frame
    slides = [
        {
            "idx": 2,
            "dur": slide_durs[0],
            "animate_blue": True,  # Blue overlay sweeps/fades in smoothly over 1.0s!
            "tag": "FILOSOFI MIE INSTAN",
            "headline": "Jangan Terpaku pada 'Bumbu' Ekspektasi.",
            "body": "Kadang hidup tak sesuai takaran yang kita mau. Yang penting semangatnya tetap hangat dan terus berjuang.",
            "footer": "",
        },
        {
            "idx": 3,
            "dur": slide_durs[1],
            "animate_blue": False,
            "tag": "ENERGI DI JALAN & KERJA",
            "headline": "Touring Butuh Bensin, Berjuang Butuh Energi.",
            "body": "Pelan bukan masalah, asal tetap melaju. Jaga kesehatanmu dan jangan lupa sarapan sebelum mulai hari.",
            "footer": "",
        },
        {
            "idx": 4,
            "dur": slide_durs[2],
            "animate_blue": False,
            "tag": "SIMPAN & FOLLOW",
            "headline": "Sudah Sarapan Hari Ini?",
            "body": "Simpan pengingat ini, bagikan ke teman seperjuanganmu, dan follow @aa.rheev untuk cerita berikutnya.",
            "footer": "Arief Dharmaa  |  @aa.rheev",
        },
    ]

    clip_paths = [part1_mp4]
    for sc in slides:
        ov_png = os.path.join(WORK_DIR, f"slide_{sc['idx']:02d}_ov.png")
        clip_mp4 = os.path.join(WORK_DIR, f"part_{sc['idx']:02d}.mp4")
        print(f"Rendering freeze-frame Slide {sc['idx']}/4 ({sc['tag']})...")
        make_narrative_slide_overlay(
            ov_png,
            idx=sc["idx"],
            total=4,
            tag=sc["tag"],
            headline=sc["headline"],
            body=sc["body"],
            footer=sc["footer"],
        )
        if sc["animate_blue"]:
            # Smoothly fade/transition from frozen plain frame -> frozen blue-overlay frame over first 1.0s
            fc_slide = (
                f"[0:v]format=rgba[plain];"
                f"[1:v]format=rgba,fade=t=in:st=0:d=1.0:alpha=1[blue];"
                f"[plain][blue]overlay=0:0:shortest=1[bg];"
                f"[2:v]format=rgba,fade=t=in:st=0.25:d=0.6:alpha=1[ov];"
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

    # 4. Concat video parts cleanly
    concat_txt = os.path.join(WORK_DIR, "concat.txt")
    with open(concat_txt, "w", encoding="utf-8") as f:
        for p in clip_paths:
            f.write(f"file '{p}'\n")
    concat_raw = os.path.join(WORK_DIR, "concat_raw.mp4")
    run_ffmpeg(["-f", "concat", "-safe", "0", "-i", concat_txt, "-c", "copy", concat_raw])

    # 5. Extract original opening audio + synthesize warm travel lo-fi bed + mux with amber progress bar
    orig_wav = os.path.join(WORK_DIR, "opening_orig.wav")
    run_ffmpeg(["-i", SRC_VIDEO, "-ar", "44100", "-ac", "2", orig_wav])

    bg_wav = os.path.join(WORK_DIR, "travel_lofi_bg.wav")
    print("Generating warm travel acoustic lo-fi backsound...")
    generate_travel_acoustic_lofi(bg_wav, duration=total_dur, intro_dur=intro_dur)

    print("Mixing original opening dialog + music swell + progress bar...")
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
