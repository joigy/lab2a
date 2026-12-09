#!/usr/bin/env python3
"""把真实屏幕录制加工成 1080p 演示视频：裁剪 + 片头片尾 + ASS 字幕。"""
import os
import subprocess
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = os.path.join(ROOT, "video")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from build_video import SEGMENTS, render_card, FFMPEG  # noqa: E402

RAW = os.path.join(VID, "live_raw.mov")
REC = os.path.join(VID, "live_rec.txt")
START = os.path.join(VID, "live_start.txt")
DONE = os.path.join(VID, "live_done.txt")
TL = os.path.join(VID, "live_timeline.txt")

CAPTIONS = {
    "01": "实验环境：i686 / glibc 2.31\nchecksec：6 个课堂靶机 + level5",
    "02": "ret2text：覆盖 vuln 返回地址到 secure()\n缓冲区在 ebp-0x6c，偏移 112",
    "03": "ret2shellcode：mprotect(buf2, rwx)\n30 字节 execve shellcode，返回地址 → buf2",
    "04": "ret2syscall：ROP 设置 eax/ebx/ecx/edx\nexecve(\"/bin/sh\") + int 0x80",
    "05": "ret2libc1：system@plt + \"/bin/sh\"\n按 cdecl 约定构造 system 栈帧",
    "06": "ret2libc2：gets 写入 \"/bin/sh\"\npop ebx 平衡栈后调用 system",
    "07": "ret2libc3：puts(puts@got) 泄露 libc\n计算基址后二次劫持 system",
    "08": "ret2csu：__libc_csu_init 通用 gadget\nwrite 泄露 libc → system(\"/bin/sh\")",
}


def read_time(path):
    return float(open(path).read().strip())


def ass_time(t):
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def make_card(seg, progress, idx, out):
    im = render_card(seg, progress, idx, len(SEGMENTS))
    im.save(out)
    print("card", out)


def still_video(png, out, dur=4.0):
    subprocess.run(
        [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
         "-loop", "1", "-i", png,
         "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
         "-t", str(dur), "-r", "24",
         "-vf", "scale=1920:1080,format=yuv420p",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
         "-c:a", "aac", "-b:a", "128k", "-shortest", out],
        check=True)
    print("still", out)


def main():
    for p in (RAW, REC, START, DONE, TL):
        if not os.path.exists(p):
            sys.exit(f"missing {p}")

    rec = read_time(REC)
    start = read_time(START)
    done = read_time(DONE)
    offset = max(0.0, start - rec)
    dur = max(5.0, done - start + 3.0)
    print(f"rec={rec:.2f} start={start:.2f} done={done:.2f} offset={offset:.2f} dur={dur:.2f}")

    # 裁剪 + 缩放到 1080p
    main_raw = os.path.join(VID, "live_main.mp4")
    subprocess.run(
        [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
         "-ss", f"{offset:.3f}", "-i", RAW, "-t", f"{dur:.3f}",
         "-vf", "crop=3160:1792:0:0,scale=1920:960,fps=24,format=yuv420p,pad=1920:1080:0:0:color=0x05070c",
         "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
         main_raw],
        check=True)
    print("main", main_raw)

    # 字幕
    entries = []
    for ln in open(TL, encoding="utf-8"):
        ln = ln.strip()
        if not ln:
            continue
        ts, title = ln.split("\t", 1)
        entries.append((float(ts) - start, title))
    entries.sort()

    lines = []
    # banner 段
    if entries:
        lines.append((0.0, max(0.8, entries[0][0]), "实验 2A\n终端实拍演示"))
    for i, (t, title) in enumerate(entries):
        end = entries[i + 1][0] if i + 1 < len(entries) else min(dur, done - start)
        key = title[:2]
        text = CAPTIONS.get(key, title)
        lines.append((max(0.0, t), max(t + 1.5, end), text))
    lines.append((max(0.0, done - start), dur, "演示结束\ngithub.com/joigy/lab2a"))

    ass_path = os.path.join(VID, "live.ass")
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,PingFang SC,42,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,2.2,0,2,80,80,10,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(header)
        for a, b, text in lines:
            f.write(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Default,,0,0,0,,{text.replace(chr(10), r'\N')}\n")
    print("ass", ass_path)

    main_cap = os.path.join(VID, "live_main_cap.mp4")
    subprocess.run(
        [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
         "-i", "live_main.mp4",
         "-vf", "ass=live.ass",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
         "-an", "live_main_cap.mp4"],
        cwd=VID, check=True)
    print("captioned", main_cap)

    # 片头 / 片尾
    intro_png = os.path.join(VID, "live_intro.png")
    outro_png = os.path.join(VID, "live_outro.png")
    make_card(SEGMENTS[0], 0.0, 1, intro_png)
    make_card(SEGMENTS[-1], 1.0, len(SEGMENTS), outro_png)
    intro = os.path.join(VID, "live_intro.mp4")
    outro = os.path.join(VID, "live_outro.mp4")
    still_video(intro_png, intro, 4.0)
    still_video(outro_png, outro, 4.0)

    # 给主片加静音轨并统一参数
    main_final = os.path.join(VID, "live_main_final.mp4")
    subprocess.run(
        [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
         "-i", "live_main_cap.mp4",
         "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest",
         "live_main_final.mp4"],
        cwd=VID, check=True)

    listfile = os.path.join(VID, "live_concat.txt")
    with open(listfile, "w") as f:
        for p in ("live_intro.mp4", "live_main_final.mp4", "live_outro.mp4"):
            f.write(f"file '{p}'\n")
    out = os.path.join(VID, "2A_live.mp4")
    subprocess.run(
        [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
         "-f", "concat", "-safe", "0", "-i", "live_concat.txt",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
         "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "2A_live.mp4"],
        cwd=VID, check=True)
    print("final", out, os.path.getsize(out) / 1e6, "MB")


if __name__ == "__main__":
    main()
