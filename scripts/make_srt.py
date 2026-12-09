#!/usr/bin/env python3
"""从 build.log 的时间轴生成 SRT + ASS 字幕，并重新烧录到 2A_demo.mp4。"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = os.path.join(ROOT, "video")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from build_video import SEGMENTS, FFMPEG  # noqa: E402

MAX_UNITS = 34
LINE_UNITS = 32


def cjk(ch):
    o = ord(ch)
    return 0x2E80 <= o <= 0x9FFF or 0xFF00 <= o <= 0xFFEF or 0x3000 <= o <= 0x303F


def vislen(s):
    return sum(1.0 if cjk(ch) else (0.55 if ch not in " " else 0.35) for ch in s)


def split_cues(text, max_units=MAX_UNITS):
    cues = []
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        for sent in re.split(r"(?<=[。！？；])", line):
            sent = sent.strip()
            while sent:
                if vislen(sent) <= max_units:
                    cues.append(sent)
                    break
                cut = None
                # 优先在中文标点处切
                for i in range(min(len(sent), int(max_units) + 8), 7, -1):
                    if sent[i - 1] in "，、：；":
                        cut = i
                        break
                if cut is None:
                    for i in range(min(len(sent), int(max_units) + 2), 7, -1):
                        if sent[i - 1] == " ":
                            cut = i
                            break
                if cut is None:
                    cut = int(max_units)
                cues.append(sent[:cut].strip("，、：； "))
                sent = sent[cut:].strip("，、：； ")
    return [c for c in cues if c]


def wrap_cue(s, units=LINE_UNITS):
    toks = re.findall(r"[A-Za-z0-9_./:+\-\[\](){}'\"<>]+|.", s)
    lines, cur = [], ""
    for t in toks:
        w = vislen(t)
        if cur and vislen(cur) + w > units:
            lines.append(cur)
            cur = t
        else:
            cur += t
    if cur:
        lines.append(cur)
    if len(lines) > 2:
        lines = [lines[0], "".join(lines[1:])]
    return lines


def srt_time(t):
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = int(t % 60)
    ms = int(round((t - int(t)) * 1000))
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def ass_time(t):
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def read_timeline():
    ids = []
    info = {}
    cur = None
    for ln in open(os.path.join(VID, "build.log"), encoding="utf-8"):
        m = re.match(r"\[\*\] segment (\w+)", ln)
        if m:
            cur = m.group(1)
            ids.append(cur)
        m = re.search(r"TTS ([\d.]+)s.*target ([\d.]+)s", ln)
        if m and cur:
            info[cur] = (float(m.group(1)), float(m.group(2)))
    return ids, info


def main():
    ids, info = read_timeline()
    by_id = {s["id"]: s for s in SEGMENTS}
    srt, ass = [], []
    t0 = 0.0
    for sid in ids:
        seg = by_id[sid]
        D, target = info[sid]
        cues = split_cues(seg["sub"])
        weights = [max(1.0, vislen(c)) for c in cues]
        total = sum(weights)
        st = t0 + 0.15
        span = max(0.8, D - 0.15)
        for c, w in zip(cues, weights):
            d = span * w / total
            lines = wrap_cue(c)
            srt.append((st, st + d, "\n".join(lines)))
            ass.append((st, st + d, r"\N".join(lines)))
            st += d
        t0 += target

    with open(os.path.join(VID, "2A_demo.srt"), "w", encoding="utf-8") as f:
        for i, (a, b, txt) in enumerate(srt, 1):
            f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n")

    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,PingFang SC,42,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,2.2,0,2,90,90,44,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    with open(os.path.join(VID, "2A_demo.ass"), "w", encoding="utf-8") as f:
        f.write(header)
        for a, b, txt in ass:
            f.write(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Default,,0,0,0,,{txt}\n")

    if "--burn" in sys.argv:
        subprocess.run(
            [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
             "-i", "2A_demo_nosub.mp4", "-vf", "ass=2A_demo.ass",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
             "-c:a", "copy", "-movflags", "+faststart", "2A_demo.mp4"],
            cwd=VID, check=True)
        print("burned", os.path.join(VID, "2A_demo.mp4"))
    print(f"srt cues: {len(srt)}, duration: {t0/60:.2f} min")


if __name__ == "__main__":
    main()
