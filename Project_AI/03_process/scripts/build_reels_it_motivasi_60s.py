import math
import os
import subprocess
import wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PHOTO_DIR = os.path.join(BASE_DIR, "02_assets", "photos")
VIDEO_DIR = os.path.join(BASE_DIR, "02_assets", "videos")
OUT_DIR = os.path.join(BASE_DIR, "04_output", "01_for_review", "reels")
WORK_DIR = os.path.join(BASE_DIR, "03_process", "staging", "reel_motivasi_60s")
FINAL_MP4 = os.path.join(OUT_DIR, "reel_it_tips_motivasi_60s.mp4")

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"
FONT_ITALIC = r"C:\Windows\Fonts\segoeuii.ttf"

WIDTH, HEIGHT = 1080, 1920
FPS = 30
TOTAL_DURATION = 60.0

NAVY = (13, 22, 40)
AMBER = (245, 166, 35)
WHITE = (255, 255, 255)
CREAM = (232, 236, 244)
MUTED = (176, 188, 210)


def run_ffmpeg(args: list[str]) -> None:
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + args
    subprocess.run(cmd, check=True)


def generate_backsound(wav_path: str, duration: float = 60.0, sr: int = 44100) -> None:
    """Synthesize a warm 80 BPM lo-fi ambient Rhodes + pad + soft pulse backsound."""
    n_samples = int(duration * sr)
    t = np.linspace(0, duration, n_samples, endpoint=False)

    # 80 BPM: 1 beat = 0.75s, 1 bar (4 beats) = 3.0s, 4 bars = 12.0s (5 loops = 60.0s)
    bar_len = 3.0
    beat_len = 0.75

    # Warm chord progression: Fmaj9 -> Em7 -> Dm9 -> Cmaj9 (Hz)
    chords = [
        [174.61, 220.00, 261.63, 329.63, 392.00],  # Fmaj9
        [164.81, 196.00, 246.94, 293.66, 392.00],  # Em7
        [146.83, 174.61, 220.00, 261.63, 329.63],  # Dm9
        [130.81, 164.81, 196.00, 246.94, 293.66],  # Cmaj9
    ]
    bass_notes = [87.31, 82.41, 73.42, 65.41]  # F2, E2, D2, C2

    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)

    num_bars = int(round(duration / bar_len))
    for bar_idx in range(num_bars):
        c_idx = bar_idx % len(chords)
        freqs = chords[c_idx]
        bass_f = bass_notes[c_idx]

        start_s = int(bar_idx * bar_len * sr)
        end_s = min(n_samples, int((bar_idx + 1) * bar_len * sr))
        seg_len = end_s - start_s
        lt = np.linspace(0, seg_len / sr, seg_len, endpoint=False)

        # Warm Rhodes-style electric piano hit on beat 1 + gentle re-trigger on beat 3
        env_ep = np.exp(-lt * 1.15) * (1.0 - np.exp(-lt * 65.0))
        ep_l = np.zeros(seg_len)
        ep_r = np.zeros(seg_len)
        for i, f in enumerate(freqs):
            pan = 0.35 + 0.3 * (i / max(1, len(freqs) - 1))
            tone = (
                0.65 * np.sin(2 * np.pi * f * lt)
                + 0.22 * np.sin(2 * np.pi * (2 * f) * lt) * np.exp(-lt * 2.5)
                + 0.08 * np.sin(2 * np.pi * (3 * f) * lt) * np.exp(-lt * 4.0)
            )
            ep_l += tone * (1.0 - pan)
            ep_r += tone * pan

        # Soft ambient pad underneath
        pad_env = np.sin(np.pi * lt / (seg_len / sr)) ** 0.6
        pad = np.zeros(seg_len)
        for f in freqs[:3]:
            pad += 0.35 * np.sin(2 * np.pi * f * lt + 0.4)
        pad *= pad_env

        # Warm sub-bass root
        bass_env = (1.0 - np.exp(-lt * 25.0)) * np.exp(-lt * 0.45)
        bass = 0.42 * np.sin(2 * np.pi * bass_f * lt) * bass_env

        left[start_s:end_s] += 0.24 * ep_l * env_ep + 0.12 * pad + bass
        right[start_s:end_s] += 0.24 * ep_r * env_ep + 0.12 * pad + bass

        # Gentle reflective top-melody pluck on select beats
        melody_notes = [523.25, 493.88, 440.00, 392.00]  # C5, B4, A4, G4
        m_f = melody_notes[c_idx]
        m_offset = int(1.5 * sr)
        if m_offset < seg_len:
            mt = np.linspace(0, (seg_len - m_offset) / sr, seg_len - m_offset, endpoint=False)
            m_env = (1.0 - np.exp(-mt * 80.0)) * np.exp(-mt * 2.2)
            m_wave = 0.10 * (np.sin(2 * np.pi * m_f * mt) + 0.2 * np.sin(2 * np.pi * 2 * m_f * mt)) * m_env
            left[start_s + m_offset:end_s] += m_wave * 0.45
            right[start_s + m_offset:end_s] += m_wave * 0.55

    # Soft lo-fi brushed pulse at 80 BPM (kick on 1 & 3, soft shaker on 2 & 4)
    rng = np.random.default_rng(42)
    num_beats = int(round(duration / beat_len))
    for b_idx in range(num_beats):
        pos = int(b_idx * beat_len * sr)
        if b_idx % 2 == 0:
            # Soft warm kick
            k_len = min(int(0.18 * sr), n_samples - pos)
            kt = np.linspace(0, k_len / sr, k_len, endpoint=False)
            k_freq = 52.0 + 68.0 * np.exp(-kt * 28.0)
            kick = 0.20 * np.sin(2 * np.pi * np.cumsum(k_freq) / sr) * np.exp(-kt * 16.0)
            left[pos:pos + k_len] += kick
            right[pos:pos + k_len] += kick
        else:
            # Very subtle soft brush/shaker
            s_len = min(int(0.06 * sr), n_samples - pos)
            st = np.linspace(0, s_len / sr, s_len, endpoint=False)
            noise = rng.normal(0, 1, s_len)
            # Simple moving-average smoothing to keep it warm, not harsh
            kernel = np.ones(8) / 8.0
            warm_noise = np.convolve(noise, kernel, mode="same")
            shaker = 0.025 * warm_noise * np.exp(-st * 45.0)
            left[pos:pos + s_len] += shaker * 0.45
            right[pos:pos + s_len] += shaker * 0.55

    # Fade in (2.0s) and fade out (3.0s)
    fi = int(2.0 * sr)
    fo = int(3.0 * sr)
    left[:fi] *= np.linspace(0, 1, fi)
    right[:fi] *= np.linspace(0, 1, fi)
    left[-fo:] *= np.linspace(1, 0, fo)
    right[-fo:] *= np.linspace(1, 0, fo)

    # Soft normalize to -3 dBFS
    peak = max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-6)
    scale = 0.70 / peak
    stereo = np.stack([left * scale, right * scale], axis=1)
    pcm = np.clip(stereo * 32767.0, -32767, 32767).astype(np.int16)

    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    lines: list[str] = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        cur = ""
        for w in words:
            test = (cur + " " + w).strip()
            bbox = draw.textbbox((0, 0), test, font=font)
            if bbox[2] - bbox[0] <= max_width:
                cur = test
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def draw_text_block(
    draw: ImageDraw.ImageDraw,
    lines: list[str],
    x: int,
    y: int,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    line_gap: int = 12,
    align: str = "left",
    max_width: int = 920,
) -> int:
    cur_y = y
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
        draw_x = x + (max_width - w) // 2 if align == "center" else x
        draw.text((draw_x, cur_y), line, font=font, fill=fill)
        cur_y += h + line_gap
    return cur_y


def create_overlay(
    out_png: str,
    idx: int,
    total_scenes: int,
    tag: str,
    headline: str,
    body: str,
    mode: str = "bottom",
    footer: str = "",
) -> None:
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    f_header = ImageFont.truetype(FONT_BOLD, 30)
    f_tag = ImageFont.truetype(FONT_BOLD, 28)
    f_head = ImageFont.truetype(FONT_BOLD, 62 if mode == "bottom" else 68)
    f_body = ImageFont.truetype(FONT_REG, 38 if mode == "bottom" else 36)
    f_footer = ImageFont.truetype(FONT_REG, 30)

    if mode == "center_dark":
        # Full dark navy card with subtle border
        draw.rectangle([0, 0, WIDTH, HEIGHT], fill=(*NAVY, 245))
        draw.rectangle([48, 48, WIDTH - 48, HEIGHT - 48], outline=(*AMBER, 90), width=2)
    elif mode == "hook":
        # Darkened top-to-bottom navy tint so background photo is atmospheric
        draw.rectangle([0, 0, WIDTH, HEIGHT], fill=(*NAVY, 175))
    else:
        # Top subtle scrim + strong bottom gradient scrim for readability
        for y in range(0, 260):
            alpha = int(170 * (1 - y / 260))
            draw.line([(0, y), (WIDTH, y)], fill=(*NAVY, alpha))
        grad_start = 860
        for y in range(grad_start, HEIGHT):
            t = (y - grad_start) / (HEIGHT - grad_start)
            alpha = int(242 * (t ** 1.15))
            draw.line([(0, y), (WIDTH, y)], fill=(*NAVY, alpha))

    # Top header bar
    draw.text((76, 92), "@aa.rheev", font=f_header, fill=(*WHITE, 235))
    counter_txt = f"{idx:02d} / {total_scenes:02d}"
    cb = draw.textbbox((0, 0), counter_txt, font=f_header)
    draw.text((WIDTH - 76 - (cb[2] - cb[0]), 92), counter_txt, font=f_header, fill=(*AMBER, 240))

    max_w = WIDTH - 152
    if mode in ("hook", "center_dark"):
        # Centered editorial layout
        tb = draw.textbbox((0, 0), tag, font=f_tag)
        tw = tb[2] - tb[0]
        th = tb[3] - tb[1]
        px = (WIDTH - (tw + 52)) // 2
        py = 580
        draw.rounded_rectangle([px, py, px + tw + 52, py + th + 24], radius=12, fill=(*AMBER, 255))
        draw.text((px + 26, py + 10), tag, font=f_tag, fill=(*NAVY, 255))

        h_lines = wrap_text(draw, headline, f_head, max_w)
        next_y = draw_text_block(
            draw, h_lines, 76, py + th + 68, f_head, (*WHITE, 255), line_gap=18, align="center", max_width=max_w
        )

        # Gold divider line
        draw.rectangle([(WIDTH // 2 - 90), next_y + 24, (WIDTH // 2 + 90), next_y + 30], fill=(*AMBER, 255))

        b_lines = wrap_text(draw, body, f_body, max_w - 40)
        next_y = draw_text_block(
            draw, b_lines, 96, next_y + 62, f_body, (*CREAM, 235), line_gap=14, align="center", max_width=max_w - 40
        )

        if footer:
            flines = wrap_text(draw, footer, f_footer, max_w)
            draw_text_block(
                draw, flines, 76, 1600, f_footer, (*AMBER, 240), line_gap=10, align="center", max_width=max_w
            )
    else:
        # Bottom card layout
        h_lines = wrap_text(draw, headline, f_head, max_w)
        b_lines = wrap_text(draw, body, f_body, max_w)

        # Measure height to anchor cleanly above bottom safe zone (y <= 1740)
        h_height = sum((draw.textbbox((0, 0), l, font=f_head)[3] - draw.textbbox((0, 0), l, font=f_head)[1] + 16) for l in h_lines)
        b_height = sum((draw.textbbox((0, 0), l, font=f_body)[3] - draw.textbbox((0, 0), l, font=f_body)[1] + 12) for l in b_lines)
        total_h = 56 + 24 + h_height + 26 + b_height
        top_y = max(1060, 1730 - total_h)

        # Amber accent bar + tag
        draw.rectangle([76, top_y, 86, top_y + 40], fill=(*AMBER, 255))
        draw.text((104, top_y + 2), tag, font=f_tag, fill=(*AMBER, 255))

        next_y = draw_text_block(
            draw, h_lines, 76, top_y + 62, f_head, (*WHITE, 255), line_gap=16, align="left", max_width=max_w
        )
        draw_text_block(
            draw, b_lines, 76, next_y + 18, f_body, (*CREAM, 235), line_gap=12, align="left", max_width=max_w
        )

    img.save(out_png)


def prepare_photo_clip(src_img: str, overlay_png: str, out_mp4: str, duration: float, zoom_dir: str = "in") -> None:
    """Create a 1080x1920 30fps Ken Burns clip from a photo + RGBA overlay."""
    prep_jpg = out_mp4 + ".prep.jpg"
    with Image.open(src_img) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        # Crop/scale to 1200x2133 (1080x1920 * ~1.11) for smooth Ken Burns without upscaling artifacts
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
        im.save(prep_jpg, quality=95)

    frames = int(round(duration * FPS))
    if zoom_dir == "in":
        z_expr = f"1+0.08*(on/{frames})"
    else:
        z_expr = f"1.08-0.08*(on/{frames})"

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


def prepare_video_clip(src_vid: str, overlay_png: str, out_mp4: str, duration: float) -> None:
    """Create a 1080x1920 30fps clip from a repo video (looped/trimmed cleanly) + RGBA overlay."""
    vf = (
        f"[0:v]scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
        f"crop={WIDTH}:{HEIGHT},fps={FPS},eq=brightness=-0.04:contrast=1.05,format=rgba[bg];"
        f"[bg][1:v]overlay=0:0:format=auto,format=yuv420p[v]"
    )
    run_ffmpeg([
        "-stream_loop", "-1", "-i", src_vid,
        "-loop", "1", "-i", overlay_png,
        "-filter_complex", vf,
        "-map", "[v]",
        "-t", f"{duration:.3f}",
        "-an",
        "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-r", str(FPS),
        out_mp4,
    ])


def main() -> None:
    os.makedirs(WORK_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)

    # 1. Generate 60s ambient backsound
    backsound_wav = os.path.join(WORK_DIR, "backsound_60s.wav")
    print("Generating 60s lo-fi ambient backsound...")
    generate_backsound(backsound_wav, duration=TOTAL_DURATION)

    # 2. Define 7 scenes totaling exactly 60.0s
    scenes = [
        {
            "type": "photo",
            "src": os.path.join(PHOTO_DIR, "IMG_20260119_091056.jpg"),
            "duration": 6.0,
            "mode": "hook",
            "tag": "CATATAN IT CONSULTANT",
            "headline": "Di dunia IT, teknologi berubah tiap hari.",
            "body": "Tapi cara kita bertahan, ditentukan oleh kebiasaan kecil.",
            "footer": "Arief Dharmaa  |  @aa.rheev",
            "zoom": "in",
        },
        {
            "type": "video",
            "src": os.path.join(VIDEO_DIR, "VID_20260611_152609.mp4"),
            "duration": 9.0,
            "mode": "bottom",
            "tag": "01 / TIPS IT",
            "headline": "Catat setiap masalah yang pernah kamu selesaikan.",
            "body": "Error hari ini adalah dokumentasi berharga untuk besok. Jangan cuma mengandalkan ingatan.",
            "footer": "",
        },
        {
            "type": "photo",
            "src": os.path.join(PHOTO_DIR, "IMG_20250920_131909.jpg"),
            "duration": 9.0,
            "mode": "bottom",
            "tag": "02 / MAINTENANCE",
            "headline": "Laptop saja butuh dibersihkan biar tidak overheat.",
            "body": "Begitu juga pikiranmu. Jeda 5 menit dari layar bukan buang waktu—itu pendinginan sistem.",
            "footer": "",
            "zoom": "out",
        },
        {
            "type": "photo",
            "src": os.path.join(PHOTO_DIR, "IMG_20261109_121510.jpg"),
            "duration": 9.0,
            "mode": "bottom",
            "tag": "03 / SKILL UPGRADE",
            "headline": "Tidak perlu langsung menguasai semua framework.",
            "body": "Cukup pahami fondasinya, lalu upgrade pelan-pelan—seperti menambah kapasitas memori satu per satu.",
            "footer": "",
            "zoom": "in",
        },
        {
            "type": "video",
            "src": os.path.join(VIDEO_DIR, "VID_20260612_101937.mp4"),
            "duration": 9.0,
            "mode": "bottom",
            "tag": "MOTIVASI",
            "headline": "Kamu tidak harus jadi yang paling cepat di ruangan.",
            "body": "Di dunia teknologi, yang paling konsisten dan mau belajar teruslah yang akan bertahan.",
            "footer": "",
        },
        {
            "type": "photo",
            "src": os.path.join(PHOTO_DIR, "IMG_20250917_142012.jpg"),
            "duration": 9.0,
            "mode": "bottom",
            "tag": "PENGINGAT DIRI",
            "headline": "Teknologi hanyalah alat.",
            "body": "Nilai terbesarnya ada pada seberapa nyata ia membantu manusia bekerja lebih tenang dan bermakna.",
            "footer": "",
            "zoom": "in",
        },
        {
            "type": "photo",
            "src": os.path.join(PHOTO_DIR, "IMG_20260612_101808.jpg"),
            "duration": 9.0,
            "mode": "center_dark",
            "tag": "MULAI HARI INI",
            "headline": "Sistem yang kuat selalu dibangun bertahap.",
            "body": "Mulai dari satu perbaikan kecil hari ini—untuk kerja yang lebih sehat dan karir yang lebih panjang.",
            "footer": "Arief Dharmaa  |  @aa.rheev\nSimpan untuk pengingat • Share ke rekan IT kamu",
            "zoom": "out",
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
            total_scenes=len(scenes),
            tag=sc["tag"],
            headline=sc["headline"],
            body=sc["body"],
            mode=sc["mode"],
            footer=sc["footer"],
        )
        if sc["type"] == "photo":
            prepare_photo_clip(sc["src"], ov_png, clip_mp4, sc["duration"], sc.get("zoom", "in"))
        else:
            prepare_video_clip(sc["src"], ov_png, clip_mp4, sc["duration"])
        concat_list.append(clip_mp4)

    concat_file = os.path.join(WORK_DIR, "concat.txt")
    with open(concat_file, "w", encoding="utf-8") as f:
        for p in concat_list:
            f.write(f"file '{p}'\n")

    concat_raw = os.path.join(WORK_DIR, "concat_raw.mp4")
    run_ffmpeg(["-f", "concat", "-safe", "0", "-i", concat_file, "-c", "copy", concat_raw])

    # Add animated bottom amber progress bar across 60s + mux AAC audio
    print("Adding progress bar & muxing backsound...")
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
