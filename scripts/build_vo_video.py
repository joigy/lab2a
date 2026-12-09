#!/usr/bin/env python3
"""把用户录音按段落对齐到 2A 录屏，重建节奏、混音并烧录讲解字幕。"""
import os
import subprocess
import sys
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = os.path.join(ROOT, "video")
WORK = os.path.join(ROOT, "voice", "work")
CH = os.path.join(WORK, "chunks")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from build_video import FFMPEG  # noqa: E402
from make_srt import split_cues, wrap_cue, ass_time  # noqa: E402

# name, video start, video end, audio chunk
SECTIONS = [
    ("banner", 0.00, 2.23, None),
    ("env", 2.23, 14.09, "env"),
    ("ret2text", 14.09, 29.09, "ret2text"),
    ("ret2shellcode", 29.09, 43.00, "ret2shellcode"),
    ("ret2syscall", 43.00, 58.86, "ret2syscall"),
    ("ret2libc1", 58.86, 68.26, "ret2libc1"),
    ("ret2libc2", 68.26, 77.69, "ret2libc2"),
    ("ret2libc3", 77.69, 90.87, "ret2libc3"),
    ("ret2csu", 90.87, 113.20, "ret2csu"),
    ("end", 113.20, 116.20, None),
]

TEXT = {
    "intro": "大家好，这是软件与系统安全实验 2A 的演示。",
    "env": "先看实验环境：i686 用户空间、glibc 2.31。checksec 显示六个课堂靶机，加上扩展题 level5。",
    "ret2text": "ret2text 的漏洞在 vuln 的 gets。缓冲区距离 ebp 是 0x6c，覆盖到返回地址需要 112 字节。把返回地址改成 secure，就能执行 system。",
    "ret2shellcode": "ret2shellcode 用 mprotect 把 buf2 设为可读写可执行。三十字节的 shellcode 不含零字节，返回地址覆盖成 buf2。",
    "ret2syscall": "ret2syscall 没有 system，但有 /bin/sh。我们用 gadget 设置 eax、ebx、ecx、edx，然后执行 int 0x80，发起 execve。",
    "ret2libc1": "ret2libc1 有 system 的 PLT 和 /bin/sh，只要按 cdecl 约定构造 system 的栈帧。",
    "ret2libc2": "ret2libc2 没有 /bin/sh，先用 gets 写入 buf2，再用 pop ebx 平衡栈，最后调用 system。",
    "ret2libc3": "ret2libc3 既没有 system 也没有字符串。第一次用 puts 泄露 libc 基址，第二次用 gets 写入 /bin/sh，再调用 system。",
    "ret2csu": "最后是 level5。六十四位程序没有 pop rdi 这些参数 gadget。我们用 libc csu init 的通用 gadget：先设置 rdx、rsi、edi，再 call write 泄露 libc；然后用 libc 里的 pop rdi 调用 system。",
}


def dur(path):
    with wave.open(path, "rb") as w:
        return w.getnframes() / w.getframerate()


def run(cmd, **kw):
    subprocess.run(cmd, check=True, **kw)


def main():
    os.makedirs(os.path.join(WORK, "vo_seg"), exist_ok=True)
    # intro audio trim to 4.0
    intro_wav = os.path.join(CH, "intro.wav")
    intro_trim = os.path.join(CH, "intro_trim.wav")
    intro_target = max(4.0, dur(intro_wav) + 0.1)
    run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", intro_wav,
         "-t", f"{intro_target:.3f}", "-ar", "48000", "-ac", "1", intro_trim])

    targets = {}
    starts = {}
    starts["intro"] = 0.0
    targets["intro"] = intro_target
    t = intro_target
    for name, vs, ve, ch in SECTIONS:
        vlen = ve - vs
        if ch:
            alen = dur(os.path.join(CH, ch + ".wav"))
            target = max(vlen, alen + 0.25)
        else:
            target = vlen
        starts[name] = t
        targets[name] = target
        t += target
    starts["outro"] = t
    targets["outro"] = 4.0
    total = t + 4.0

    print("timeline:")
    for k in ["intro"] + [s[0] for s in SECTIONS] + ["outro"]:
        print(f"  {k:14s} start={starts[k]:7.2f} dur={targets[k]:6.2f}")
    print(f"  total={total:.2f}s")

    # ---------- video segments ----------
    segdir = os.path.join(WORK, "vo_seg")
    vids = []

    def enc_video(inp, out, vf, t):
        run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
             "-i", inp, "-vf", vf, "-an", "-t", f"{t:.3f}",
             "-r", "24", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
             "-pix_fmt", "yuv420p", out])

    # intro card
    p = os.path.join(segdir, "00_intro.mp4")
    iextra = max(0.0, targets["intro"] - 4.0)
    ivf = "fps=24,format=yuv420p"
    if iextra > 0.01:
        ivf = f"tpad=stop_mode=clone:stop_duration={iextra:.3f}," + ivf
    enc_video(os.path.join(VID, "live_intro.mp4"), p, ivf, targets["intro"])
    vids.append(p)

    for name, vs, ve, ch in SECTIONS:
        vlen = ve - vs
        extra = max(0.0, targets[name] - vlen)
        out = os.path.join(segdir, f"{name}.mp4")
        vf = "fps=24,format=yuv420p"
        if extra > 0.01:
            vf = f"tpad=stop_mode=clone:stop_duration={extra:.3f}," + vf
        run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
             "-ss", f"{vs:.3f}", "-to", f"{ve:.3f}", "-i", os.path.join(VID, "live_main.mp4"),
             "-vf", vf, "-an", "-t", f"{targets[name]:.3f}",
             "-r", "24", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
             "-pix_fmt", "yuv420p", out])
        vids.append(out)

    p = os.path.join(segdir, "99_outro.mp4")
    enc_video(os.path.join(VID, "live_outro.mp4"), p,
              "fps=24,format=yuv420p", 4.0)
    vids.append(p)

    listfile = os.path.join(WORK, "vo_video.txt")
    with open(listfile, "w") as f:
        for p in vids:
            f.write(f"file '{p}'\n")
    vo_video = os.path.join(WORK, "vo_video.mp4")
    run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
         "-f", "concat", "-safe", "0", "-i", listfile,
         "-c:v", "copy", vo_video])
    print("video", vo_video)

    # ---------- audio timeline ----------
    inputs = [intro_trim]
    delays = [0]
    for name, vs, ve, ch in SECTIONS:
        if ch:
            inputs.append(os.path.join(CH, ch + ".wav"))
            delays.append(int(starts[name] * 1000))
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error"]
    for p in inputs:
        cmd += ["-i", p]
    parts = []
    for i, (p, d) in enumerate(zip(inputs, delays)):
        parts.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={d}|{d}[a{i}]")
    mix = "".join(f"[a{i}]" for i in range(len(inputs)))
    filt = ";".join(parts) + f";{mix}amix=inputs={len(inputs)}:duration=longest:normalize=0," \
           f"highpass=f=60,apad=whole_dur={total:.3f},atrim=0:{total:.3f}," \
           f"loudnorm=I=-16:TP=-1.5:LRA=11[out]"
    vo_audio = os.path.join(WORK, "vo_audio.m4a")
    cmd += ["-filter_complex", filt, "-map", "[out]", "-c:a", "aac", "-b:a", "160k",
            "-ar", "48000", vo_audio]
    run(cmd)
    print("audio", vo_audio)

    # ---------- ASS ----------
    lines = []
    # banner
    lines.append((4.0 + 0.2, starts["env"] - 0.1, "终端实拍演示"))
    for name, vs, ve, ch in SECTIONS:
        if not ch:
            continue
        text = TEXT[name]
        cues = split_cues(text)
        weights = [max(1.0, len(c)) for c in cues]
        total_w = sum(weights)
        st = starts[name] + 0.15
        span = max(1.0, dur(os.path.join(CH, ch + ".wav")) - 0.2)
        for c, w in zip(cues, weights):
            d = span * w / total_w
            lines.append((st, st + d, r"\N".join(wrap_cue(c))))
            st += d
    lines.append((starts["end"], starts["end"] + 3.0, r"演示结束\Ngithub.com/joigy/lab2a"))
    # 保证不重叠
    lines.sort()
    fixed = []
    for i, (a, b, txt) in enumerate(lines):
        if i + 1 < len(lines) and b > lines[i + 1][0] - 0.05:
            b = max(a + 0.5, lines[i + 1][0] - 0.05)
        fixed.append((a, b, txt))
    lines = fixed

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
    ass = os.path.join(WORK, "vo.ass")
    with open(ass, "w", encoding="utf-8") as f:
        f.write(header)
        for a, b, txt in lines:
            f.write(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Default,,0,0,0,,{txt}\n")
    print("ass", ass)

    # ---------- mux + burn ----------
    out = os.path.join(VID, "2A_live_vo.mp4")
    run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
         "-i", "vo_video.mp4", "-i", "vo_audio.m4a",
         "-vf", "ass=vo.ass",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
         "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-shortest", "2A_live_vo.mp4"],
        cwd=WORK)
    # move to video/
    os.replace(os.path.join(WORK, "2A_live_vo.mp4"), out)
    print("final", out, os.path.getsize(out) / 1e6, "MB")


if __name__ == "__main__":
    main()
