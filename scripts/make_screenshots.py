#!/usr/bin/env python3
"""把真实运行日志渲染成终端风格 PNG（用于报告插图）。"""
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "images")

W = 1500
PAD = 28
HEADER = 48
LINE_H = 27
FONT_SIZE = 18
TITLE_SIZE = 16

MONO = "/System/Library/Fonts/Menlo.ttc"
CJK = "/System/Library/Fonts/STHeiti Medium.ttc"

BG = "#0b0e14"
WIN = "#0d1117"
BAR = "#161b22"
BORDER = "#30363d"
FG = "#c9d1d9"
DIM = "#8b949e"
GREEN = "#56d364"
BLUE = "#79c0ff"
ORANGE = "#ffa657"
RED = "#ff7b72"
PURPLE = "#d2a8ff"


def load_fonts():
    mono = ImageFont.truetype(MONO, FONT_SIZE)
    cjk = ImageFont.truetype(CJK, FONT_SIZE)
    mono_b = ImageFont.truetype(MONO, FONT_SIZE, index=1) if os.path.exists(MONO) else mono
    title = ImageFont.truetype(CJK, TITLE_SIZE)
    return mono, cjk, mono_b, title


MONO_F, CJK_F, MONO_B, TITLE_F = load_fonts()


def is_cjk(ch):
    o = ord(ch)
    return (
        0x2E80 <= o <= 0x9FFF
        or 0xF900 <= o <= 0xFAFF
        or 0xFF00 <= o <= 0xFFEF
        or 0x3000 <= o <= 0x303F
    )


def run_width(s):
    w = 0.0
    for ch in s:
        w += CJK_F.getlength(ch) if is_cjk(ch) else MONO_F.getlength(ch)
    return w


def draw_runs(d, x, y, s, fill, bold=False):
    if not s:
        return x
    runs = []
    cur = s[0]
    cur_cjk = is_cjk(s[0])
    for ch in s[1:]:
        c = is_cjk(ch)
        if c == cur_cjk:
            cur += ch
        else:
            runs.append((cur, cur_cjk))
            cur, cur_cjk = ch, c
    runs.append((cur, cur_cjk))

    for text, cjk in runs:
        f = CJK_F if cjk else (MONO_B if bold else MONO_F)
        d.text((x, y), text, font=f, fill=fill)
        for ch in text:
            x += CJK_F.getlength(ch) if cjk else MONO_F.getlength(ch)
    return x


def wrap(s, maxw):
    if run_width(s) <= maxw:
        return [s]
    out, cur = [], ""
    for ch in s:
        if run_width(cur + ch) > maxw:
            out.append(cur)
            cur = "    " + ch
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


def color_for(line):
    if line.startswith("$ "):
        return GREEN
    if line.startswith("[+]"):
        return GREEN
    if line.startswith("[*]"):
        return BLUE
    if line.startswith("[x]"):
        return ORANGE
    if line.startswith("[!]"):
        return RED
    if "PWNED" in line or "flag{" in line or "Congrt" in line:
        return GREEN
    if line.startswith("0x") and " : " in line:
        return PURPLE
    return FG


def normalize(text):
    text = text.replace(ROOT, "~/lab2a")
    text = text.replace(
        "/Users/joypan/Downloads/研究生/教务/软件与系统安全/实验二/lab2a", "~/lab2a"
    )
    lines = []
    for ln in text.splitlines():
        if "ttyname failed" in ln or ln.startswith("mesg:"):
            continue
        lines.append(ln.rstrip().replace("\t", "        "))
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def render(title, lines, out_path, cmd=None):
    body = []
    if cmd:
        body.append("$ " + cmd)
    for ln in lines:
        body.extend(wrap(ln, W - 2 * PAD))

    h = HEADER + PAD + max(1, len(body)) * LINE_H + PAD
    img = Image.new("RGB", (W, h), BG)
    d = ImageDraw.Draw(img)

    d.rounded_rectangle([6, 6, W - 6, h - 6], radius=12, fill=WIN, outline=BORDER, width=1)
    d.rounded_rectangle([6, 6, W - 6, HEADER], radius=12, fill=BAR)
    d.rectangle([6, HEADER - 12, W - 6, HEADER], fill=BAR)
    d.line([6, HEADER, W - 6, HEADER], fill=BORDER, width=1)
    for i, c in enumerate(("#ff5f56", "#ffbd2e", "#27c93f")):
        x = 24 + i * 22
        d.ellipse([x, 17, x + 13, 30], fill=c)

    tw = run_width(title)
    draw_runs(d, (W - tw) / 2, 14, title, DIM)

    y = HEADER + PAD - 4
    for ln in body:
        if ln.startswith("$ "):
            draw_runs(d, PAD, y, "$", GREEN, bold=True)
            draw_runs(d, PAD + MONO_F.getlength("$ "), y, ln[2:], "#ffffff", bold=True)
        else:
            draw_runs(d, PAD, y, ln, color_for(ln))
        y += LINE_H

    img.save(out_path)
    print("wrote", out_path, img.size)


SPECS = [
    ("env_2a", "实验环境：i386 Ubuntu 20.04 / glibc 2.31", "docs/logs/env_2a.txt", None),
    ("checksec_2a", "checksec：九个靶机的保护机制", "docs/logs/checksec_2a.txt", None),
    ("offset", "定位溢出偏移：vuln() 的缓冲区在 ebp-0x6c", "docs/logs/offset.txt", None),
    ("ret2shellcode_seg", "ret2shellcode：RWX 段与 rwx 缓冲区", "docs/logs/ret2shellcode_seg.txt", None),
    ("ret2syscall_gadgets", "ret2syscall：gadget 搜索", "docs/logs/ret2syscall_gadgets.txt", None),
    ("level5_csu", "level5：__libc_csu_init 中的通用 gadget", "docs/logs/level5_csu.txt", None),
    ("env_2b", "实验环境：glibc 2.23（16.04）与 glibc 2.31（20.04）", "docs/logs/env_2b.txt", None),
    ("unsorted_demo", "Unsorted Bin Attack 原理验证", "docs/logs/unsorted_demo.txt", None),
    ("ret2text", "ret2text：劫持返回地址到 secure()", "2A/logs/ret2text.log", "python3 2A/exploit/ret2text.py"),
    ("ret2shellcode", "ret2shellcode：跳转到 buf2 执行 shellcode", "2A/logs/ret2shellcode.log", "python3 2A/exploit/ret2shellcode.py"),
    ("ret2syscall", "ret2syscall：ROP 构造 execve 系统调用", "2A/logs/ret2syscall.log", "python3 2A/exploit/ret2syscall.py"),
    ("ret2libc1", "ret2libc1：构造 system('/bin/sh') 栈帧", "2A/logs/ret2libc1.log", "python3 2A/exploit/ret2libc1.py"),
    ("ret2libc2", "ret2libc2：gets 写入 /bin/sh 后调用 system", "2A/logs/ret2libc2.log", "python3 2A/exploit/ret2libc2.py"),
    ("ret2libc3", "ret2libc3：泄露 libc 后二次劫持", "2A/logs/ret2libc3.log", "python3 2A/exploit/ret2libc3.py"),
    ("level5", "level5（ret2csu）：泄露 libc 并 getshell", "2A/logs/level5_ret2csu.log", "python3 2A/exploit/level5_ret2csu.py"),
    ("magicheap", "magicheap：Unsorted Bin Attack 修改 magic", "2B/logs/magicheap.log", "python3 2B/exploit/magicheap.py"),
    ("noteheap", "NoteHeap：UAF + tcache poisoning 劫持 __free_hook", "2B/logs/noteheap.log", "python3 2B/exploit/noteheap.py"),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, title, rel, cmd in SPECS:
        path = os.path.join(ROOT, rel)
        lines = normalize(open(path, encoding="utf-8", errors="replace").read())
        render(title, lines, os.path.join(OUT, f"fig_{name}.png"), cmd)


if __name__ == "__main__":
    main()
