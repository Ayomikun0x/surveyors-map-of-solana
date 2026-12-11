#!/usr/bin/env python3
"""60-second flyover of the map sheet: lowlands to highlands.

Pans/zooms across output/surveyors-map-solana-A3.png in time with the
Ronan voiceover lines in output/vo/, burning subtitles per line.
Output: output/flyover.mp4 (1920x1080).
"""
import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FPS = 24
OW, OH = 1920, 1080
GAP = 0.22          # seconds between narration lines
TEMPO = 1.10        # gentle speed-up so the flight lands near 60s

LINES = [
    "This is Solana, surveyed like land. 126 parcels, $44.8B of mapped estate.",
    "One estate dominates: SOL, $33.9B — three quarters of the boundary.",
    "Area is market cap. Elevation is turnover. Green is lowland, brown is high ground.",
    "The peaks are small and restless: FIGHT turns over 60% of its value daily.",
    "The lowlands barely move: staked-SOL parcels, elevation near zero.",
    "Two parcels returned no volume. A surveyor does not guess — hatched, unsurveyed.",
    "87 smaller parcels share the remaining ground, aggregated and labelled.",
    "Re-surveyed daily; every change published. Surveyor's Map of Solana. Data by CoinGecko.",
]
# camera keyframes per line: (centre_x, centre_y, crop_width) in sheet pixels
KEYS = [
    (2480, 1754, 4961),   # full sheet
    (1700, 1750, 2700),   # SOL estate
    (3300, 1050, 2300),   # PUMP / JUP hills + legend side
    (3180, 1950, 1650),   # peaks: PENGU / FIGHT / JTO
    (3180, 1180, 1750),   # lowlands: BNSOL / JITOSOL / JLP
    (2950, 1520, 1450),   # hatched DSOL / DFDVSOL
    (3180, 2480, 1750),   # remaining parcels
    (2480, 1754, 4961),   # pull back to full sheet
]


def duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return float(out.stdout.strip())


def smooth(t):
    return t * t * (3 - 2 * t)


def main():
    sheet = Image.open(ROOT / "output/surveyors-map-solana-A3.png").convert("RGB")
    vo = [ROOT / f"output/vo/line{i+1}.mp3" for i in range(len(LINES))]
    durs = [duration(p) / TEMPO + GAP for p in vo]
    total = sum(durs) + 1.2
    print(f"Flyover duration {total:.1f}s")

    # concatenated, tempo-adjusted voiceover
    inputs, filters = [], []
    for i, p in enumerate(vo):
        inputs += ["-i", str(p)]
        filters.append(f"[{i}:a]atempo={TEMPO},apad=pad_dur={GAP}[a{i}]")
    filters.append("".join(f"[a{i}]" for i in range(len(vo))) +
                   f"concat=n={len(vo)}:v=0:a=1[vo]")
    subprocess.run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filters),
                    "-map", "[vo]", str(ROOT / "output/vo/voiceover.mp3")],
                   check=True, capture_output=True)

    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
         "-i", str(ROOT / "output/vo/voiceover.mp3"),
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
         "-c:a", "aac", "-shortest", str(ROOT / "output/flyover.mp4")],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    bounds, acc = [], 0.0
    for d in durs:
        bounds.append((acc, acc + d))
        acc += d
    n_frames = int(total * FPS)
    for f in range(n_frames):
        t = f / FPS
        seg = next((i for i, (a, b) in enumerate(bounds) if a <= t < b), len(LINES) - 1)
        a, b = bounds[seg]
        local = min(1.0, max(0.0, (t - a) / (b - a)))
        # ease from previous keyframe into this segment's keyframe
        prev = KEYS[seg - 1] if seg > 0 else KEYS[0]
        cur = KEYS[seg]
        e = smooth(min(1.0, local * 1.6))
        cx = prev[0] + (cur[0] - prev[0]) * e
        cy = prev[1] + (cur[1] - prev[1]) * e
        cw = prev[2] + (cur[2] - prev[2]) * e
        ch = cw * OH / OW
        x0 = min(max(0, cx - cw / 2), sheet.width - cw)
        y0 = min(max(0, cy - ch / 2), sheet.height - ch)
        frame = sheet.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))) \
                     .resize((OW, OH), Image.LANCZOS)
        d = ImageDraw.Draw(frame, "RGBA")
        text = LINES[seg]
        wrapped = textwrap.wrap(text, 62)
        bar_h = 64 * len(wrapped) + 36
        d.rectangle([0, OH - bar_h, OW, OH], fill=(30, 22, 14, 205))
        ty = OH - bar_h + 18
        for line in wrapped:
            tw = d.textlength(line, font=font)
            d.text(((OW - tw) / 2, ty), line, font=font, fill=(250, 244, 226))
            ty += 64
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    proc.wait()
    print(f"Written {ROOT}/output/flyover.mp4")


if __name__ == "__main__":
    main()
