#!/usr/bin/env python3
"""
根据 docs/video_script_2A.md 生成实验 2A 演示视频：
真实运行日志 -> 终端动画 -> TTS 配音 -> SRT 字幕 -> 1080p MP4

用法：
  python3 scripts/build_video.py            # 完整视频
  python3 scripts/build_video.py --only env  # 只生成某一段（调试）
"""
import argparse
import math
import os
import re
import shutil
import subprocess
import wave

from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = os.path.join(ROOT, "video")
FRAMES = os.path.join(VID, "frames")
AUDIO = os.path.join(VID, "audio")
SEGS = os.path.join(VID, "segments")
FFMPEG = subprocess.check_output(
    ["python3", "-c", "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"]
).decode().strip()

W, H = 1920, 1080
FPS = 24
MENLO = "/System/Library/Fonts/Menlo.ttc"
CJK = "/System/Library/Fonts/Hiragino Sans GB.ttc"

BG_TOP = (5, 7, 12)
BG_BOT = (11, 18, 32)
WIN = (13, 17, 23)
BAR = (22, 27, 34)
BORDER = (48, 54, 61)
FG = (201, 209, 217)
DIM = (139, 148, 158)
GREEN = (126, 231, 135)
BLUE = (121, 192, 255)
ORANGE = (255, 166, 87)
RED = (255, 123, 114)
ACCENT = (88, 166, 255)
WHITE = (255, 255, 255)

TERM_FONT = ImageFont.truetype(MENLO, 21)
TERM_FONT_B = ImageFont.truetype(MENLO, 21, index=1)
CJK_FONT = ImageFont.truetype(CJK, 21)
UI = ImageFont.truetype(CJK, 24)
UI_SMALL = ImageFont.truetype(CJK, 20)
UI_BIG = ImageFont.truetype(CJK, 64)
UI_HUGE = ImageFont.truetype(CJK, 92)

WIN_X, WIN_Y, WIN_W, WIN_H = 90, 132, 1740, 770
TERM_X = WIN_X + 34
TERM_Y = WIN_Y + 54 + 26
TERM_W = WIN_W - 68
LINE_H = 27
MAX_LINES = 22


# ---------------------------------------------------------------- text utils
def is_cjk(ch):
    o = ord(ch)
    return (
        0x2E80 <= o <= 0x9FFF
        or 0xF900 <= o <= 0xFAFF
        or 0xFF00 <= o <= 0xFFEF
        or 0x3000 <= o <= 0x303F
    )


def char_w(ch, mono=None, cjk=None):
    if is_cjk(ch):
        return (cjk or CJK_FONT).getlength(ch)
    return (mono or TERM_FONT).getlength(ch)


def draw_text(d, x, y, s, fill, mono=None, cjk=None, bold=False):
    mono = mono or TERM_FONT
    cjk = cjk or CJK_FONT
    if bold and mono is TERM_FONT:
        mono = TERM_FONT_B
    if not s:
        return x
    run, run_cjk = "", None
    for ch in s:
        c = is_cjk(ch)
        if run_cjk is None or c == run_cjk:
            run += ch
        else:
            d.text((x, y), run, font=(cjk if run_cjk else mono), fill=fill)
            for xch in run:
                x += char_w(xch, mono, cjk)
            run = ch
        run_cjk = c
    if run:
        d.text((x, y), run, font=(cjk if run_cjk else mono), fill=fill)
        for xch in run:
            x += char_w(xch, mono, cjk)
    return x


def text_w(s, mono=None, cjk=None):
    return sum(char_w(ch, mono, cjk) for ch in s)


def wrap_mono(s, width):
    out, cur = [], ""
    for ch in s:
        if text_w(cur + ch) > width:
            out.append(cur)
            cur = "    " + ch
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out or [""]


def wrap_cjk(s, width, font):
    out, cur = [], ""
    for ch in s:
        if font.getlength(cur + ch) > width:
            out.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


# ---------------------------------------------------------------- background
def make_base():
    img = Image.new("RGB", (W, H), BG_TOP)
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        c = tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t) for i in range(3))
        d.line([0, y, W, y], fill=c)
    # grid
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid)
    for x in range(0, W, 60):
        gd.line([x, 0, x, H], fill=(88, 166, 255, 8), width=1)
    for y in range(0, H, 60):
        gd.line([0, y, W, y], fill=(88, 166, 255, 8), width=1)
    img = Image.alpha_composite(img.convert("RGBA"), grid).convert("RGB")
    # soft glow
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([180, 60, 1740, 980], fill=(30, 90, 180, 26))
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    return Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")


BASE = None


def base_img():
    global BASE
    if BASE is None:
        BASE = make_base()
    return BASE


# ---------------------------------------------------------------- data
def log_lines(name, keep=None, drop_extra=()):
    path = os.path.join(ROOT, "2A", "logs", name)
    drop = (
        "Starting local process", "stopped with exit", "Arch:", "RELRO:",
        "Stack:", "NX:", "PIE:", "Stripped:", "Debuginfo:", "Loaded ",
        "SHSTK:", "IBT:", "Loading gadgets", "RWX:", "Stopped process", "Hello, World", "[*] '/", "[*] '~", "Process '",
    ) + tuple(drop_extra)
    out = []
    for ln in open(path, encoding="utf-8", errors="replace"):
        ln = ln.rstrip("\n")
        if any(s in ln for s in drop):
            continue
        if keep and not any(s in ln for s in keep):
            continue
        ln = ln.replace("\t", "        ").rstrip()
        ln = ln.replace(ROOT, "~/lab2a")
        ln = ln.replace("溢出偏移       = 112", "offset        = 112")
        if ln.strip():
            out.append(ln)
    return out


def file_lines(path, prefixes=None, contains=None):
    out = []
    for ln in open(os.path.join(ROOT, path), encoding="utf-8", errors="replace"):
        ln = ln.rstrip("\n").replace("\t", "        ").rstrip()
        if prefixes and not any(ln.strip().startswith(p) for p in prefixes):
            continue
        if contains and not any(c in ln for c in contains):
            continue
        if ln.strip():
            out.append(ln)
    return out


CHECK = file_lines("docs/logs/checksec_2a.txt", prefixes=("binary", "---", "ret2", "level5", "noteheap", "magicheap"))
OFFSET = file_lines("docs/logs/offset.txt", prefixes=("804", "0804"))
GADGETS = file_lines("docs/logs/ret2syscall_gadgets.txt", prefixes=("0x",))
SEGS_L = file_lines("docs/logs/ret2shellcode_seg.txt", prefixes=("LOAD", "GNU"))
CSU = file_lines("docs/logs/level5_csu.txt", prefixes=("0000", "4005", "4006"))

ID_OUT = ["uid=0(root) gid=0(root) groups=0(root)"]


def payload_block(path, pat="payload = flat"):
    out, on = [], False
    for ln in open(os.path.join(ROOT, path), encoding="utf-8"):
        ln = ln.rstrip("\n").replace("\t", "    ")
        if pat in ln:
            on = True
        if on:
            out.append(ln)
        if on and ln.strip() == ")":
            break
    return out

SEGMENTS = [
    {
        "id": "intro", "kind": "card", "label": "01 / 10　开场",
        "tts": "大家好，这是软件与系统安全实验 2A 的演示。本实验在三十二位 Linux 环境下，"
               "复现六种栈溢出与 ROP 利用，并完成 CTF-wiki 中级 ROP 的 ret2csu 题目。"
               "演示画面基于真实运行日志还原。",
        "sub": "大家好，这是《软件与系统安全》实验 2A 的演示。\n"
               "本实验在 32 位 Linux 下复现六种 ROP 利用，并完成 CTF-wiki 中级 ROP 的 ret2csu 题目。\n"
               "演示画面基于真实运行日志还原。",
        "title": "实验 2A",
        "subtitle": "基于栈溢出的 ROP 利用",
        "meta": ["潘政跃　292628015059014", "2026 年 12 月", "GitHub: joigy/lab2a"],
        "chips": ["ret2text", "ret2shellcode", "ret2syscall", "ret2libc1-3", "ret2csu"],
    },
    {
        "id": "env", "kind": "term", "label": "02 / 10　实验环境",
        "tts": "先看实验环境。宿主是 Apple Silicon，我用 Docker 的 linux 斜杠 386 镜像和 qemu-i386 "
               "提供完整的 i686 用户空间，glibc 版本是 2.31。checksec 表显示：ret2text 只开启 NX，"
               "ret2shellcode 关闭 NX，其余靶机都是非 PIE、Partial RELRO。"
               "ret2syscall 的 Canary 是静态链接导致的符号误报。",
        "sub": "实验环境：i686 用户空间 / glibc 2.31\n"
               "checksec：ret2text 仅 NX，ret2shellcode 关闭 NX，其余为非 PIE + Partial RELRO。",
        "screens": [
            {"cmd": "docker exec exp2 uname -m", "out": ["i686"]},
            {"cmd": "docker exec exp2 ldd --version | head -1",
             "out": ["ldd (Ubuntu GLIBC 2.31-0ubuntu9.18) 2.31"]},
            {"cmd": "python3 scripts/checksec_table.py", "out": CHECK},
        ],
    },
    {
        "id": "ret2text", "kind": "term", "label": "03 / 10　ret2text",
        "tts": "第一个是 ret2text。程序自带 secure 函数，执行 system 斜杠 bin 斜杠 sh。"
               "漏洞在 vuln 的 gets，缓冲区位于 ebp 减 0x6c，覆盖到返回地址需要 112 字节。"
               "payload 是 112 个 A，加上 secure 地址，再跟 exit 的 PLT 项，保证 shell 退出后进程干净结束。",
        "sub": "ret2text：程序自带 secure() → system(\"/bin/sh\")\n"
               "vuln() 的缓冲区在 ebp-0x6c，返回地址偏移 112。",
        "screens": [
            {"cmd": "docker exec exp2 objdump -d -M intel /work/2A/build/ret2text | sed -n '/<vuln>:/,/gets@plt/p'",
             "out": OFFSET},
            {"cmd": "sed -n '/payload = flat/,/^)/p' 2A/exploit/ret2text.py",
             "out": payload_block("2A/exploit/ret2text.py")},
            {"cmd": "python3 2A/exploit/ret2text.py",
             "out": log_lines("ret2text.log")},
        ],
    },
    {
        "id": "ret2shellcode", "kind": "term", "label": "04 / 10　ret2shellcode",
        "tts": "第二个是 ret2shellcode。程序用 mprotect 把 buf2 所在页设为 rwx，并把输入 strncpy 到 buf2。"
               "我构造了 30 字节的 execve shellcode，特意保证没有 0 字节，因为 strncpy 遇到 0 会截断。"
               "返回地址覆盖成 buf2，函数返回后直接执行 shellcode。",
        "sub": "ret2shellcode：mprotect(buf2, rwx) + strncpy\n"
               "30 字节 execve shellcode，不含 0x00，返回地址覆盖为 buf2。",
        "screens": [
            {"cmd": "docker exec exp2 readelf -lW /work/2A/build/ret2shellcode | grep -E 'LOAD|GNU_STACK'",
             "out": SEGS_L},
            {"cmd": "xxd -p 2A/build/shellcode.bin", "out": [
                "31c050682f2f7368682f62696e89e331c931d2b00bcd8031c04031dbcd80"]},
            {"cmd": "sed -n '/payload = flat/,/^)/p' 2A/exploit/ret2shellcode.py",
             "out": payload_block("2A/exploit/ret2shellcode.py")},
            {"cmd": "python3 2A/exploit/ret2shellcode.py",
             "out": log_lines("ret2shellcode.log")},
        ],
    },
    {
        "id": "ret2syscall", "kind": "term", "label": "05 / 10　ret2syscall",
        "tts": "第三个是 ret2syscall。程序静态链接，没有 system，但数据段有斜杠 bin 斜杠 sh。"
               "目标是 execve：eax 等于 11，ebx 指向字符串，ecx 和 edx 为 0，然后执行 int 0x80。"
               "这个二进制没有干净的 pop ecx 和 pop edx，所以我用了两个带副作用的组合 gadget，最后再设置 eax。",
        "sub": "ret2syscall：静态链接，无 system，有 \"/bin/sh\"\n"
               "eax=0xb, ebx=&sh, ecx=edx=0, int 0x80；组合 gadget 解决 pop ecx/edx 缺失。",
        "screens": [
            {"cmd": "ROPgadget --binary 2A/build/ret2syscall | grep -E 'pop eax ; ret$|pop ebx ; ret$|pop edx|int 0x80$|xor ecx, ecx ; pop ebx'",
             "out": GADGETS},
            {"cmd": "sed -n '/payload = flat/,/^)/p' 2A/exploit/ret2syscall.py",
             "out": payload_block("2A/exploit/ret2syscall.py")},
            {"cmd": "python3 2A/exploit/ret2syscall.py",
             "out": log_lines("ret2syscall.log")},
        ],
    },
    {
        "id": "ret2libc1", "kind": "term", "label": "06 / 10　ret2libc1",
        "tts": "ret2libc1 要素齐全：有 system 的 PLT 项，也有斜杠 bin 斜杠 sh，只是后门函数的参数不对。"
               "我们直接返回到 system 的 PLT 项，按 cdecl 约定在栈上放返回地址和参数，system 从 esp 加 4 取参数。",
        "sub": "ret2libc1：system@plt + \"/bin/sh\"\n"
               "payload：112 + system@plt + exit@plt + &sh + 0（cdecl 栈帧）。",
        "screens": [
            {"cmd": "sed -n '/payload = flat/,/^)/p' 2A/exploit/ret2libc1.py",
             "out": payload_block("2A/exploit/ret2libc1.py")},
            {"cmd": "python3 2A/exploit/ret2libc1.py",
             "out": log_lines("ret2libc1.log")},
        ],
    },
    {
        "id": "ret2libc2", "kind": "term", "label": "07 / 10　ret2libc2",
        "tts": "ret2libc2 删掉了字符串，但保留了 gets。先用 gets 把斜杠 bin 斜杠 sh 写进全局 buf2，"
               "再调用 system。关键在栈平衡：gets 返回后 esp 还指着参数槽，所以用 pop ebx 加 ret "
               "把参数槽弹掉，再进入 system。",
        "sub": "ret2libc2：无 \"/bin/sh\"，用 gets 写入 buf2\n"
               "gets(buf2) → pop ebx; ret → system(buf2)，注意栈平衡。",
        "screens": [
            {"cmd": "sed -n '/payload = flat/,/^)/p' 2A/exploit/ret2libc2.py",
             "out": payload_block("2A/exploit/ret2libc2.py")},
            {"cmd": "python3 2A/exploit/ret2libc2.py",
             "out": log_lines("ret2libc2.log")},
        ],
    },
    {
        "id": "ret2libc3", "kind": "term", "label": "08 / 10　ret2libc3",
        "tts": "ret2libc3 既没有 system，也没有字符串，但给了两次输入机会。第一次调用 puts 打印 puts 的 GOT 地址，"
               "取前 4 字节，减去偏移得到 libc 基址，再加上 system 的偏移。第二次用 gets 写入字符串，再调用 system。",
        "sub": "ret2libc3：puts(puts@got) 泄露 libc → 二次劫持\n"
               "libc_base = leak - puts_offset；stage2 用 gets + system。",
        "screens": [
            {"cmd": "grep 'stage1 = flat' 2A/exploit/ret2libc3.py",
             "out": payload_block("2A/exploit/ret2libc3.py", "stage1 = flat")[:1]},
            {"cmd": "sed -n '/stage2 = flat/,/^)/p' 2A/exploit/ret2libc3.py",
             "out": payload_block("2A/exploit/ret2libc3.py", "stage2 = flat")},
            {"cmd": "python3 2A/exploit/ret2libc3.py",
             "out": log_lines("ret2libc3.log")},
        ],
    },
    {
        "id": "level5", "kind": "term", "label": "09 / 10　ret2csu",
        "tts": "最后是 CTF-wiki 中级 ROP 的经典题，HITCON 2015 level5。六十四位程序，只有一次 read 溢出，"
               "二进制里没有 pop rdi、pop rsi、pop rdx。用 libc_csu_init 的通用 gadget：先弹出六个寄存器，"
               "再把 r13 给 rdx、r14 给 rsi、r15d 给 edi，然后 call r12 指向的函数。"
               "r12 是二级指针，rbx 设 0、rbp 设 1，循环只执行一次。第一阶段用 write 泄露 libc，返回 main；"
               "第二阶段用 libc 的 pop rdi 调用 system。",
        "sub": "ret2csu（HITCON 2015 level5）：64 位，仅 read 溢出\n"
               "csu gadget 设置 rdx/rsi/edi → write 泄露 → system(\"/bin/sh\")。",
        "screens": [
            {"cmd": "python3 scripts/checksec_table.py | grep level5",
             "out": ["level5         amd64     Partial       No      Enabled  No"]},
            {"cmd": "docker exec exp2 objdump -d -M intel /work/2A/medium-rop/hitcon-level5/level5 | sed -n '/4005f6/,/400625/p'",
             "out": [ln for ln in CSU if ln.strip().startswith(("4005f6", "4005f8", "4005ff", "400600", "400603",
                                                               "400606", "400609", "40060d", "400611", "400614",
                                                               "400616", "40061a", "40061b", "40061c", "40061e",
                                                               "400620", "400622", "400624"))]},
            {"cmd": "sed -n '/payload1 = flat/,/^)/p' 2A/exploit/level5_ret2csu.py",
             "out": payload_block("2A/exploit/level5_ret2csu.py", "payload1 = flat")},
            {"cmd": "sed -n '/payload2 = flat/,/^)/p' 2A/exploit/level5_ret2csu.py",
             "out": payload_block("2A/exploit/level5_ret2csu.py", "payload2 = flat")},
            {"cmd": "python3 2A/exploit/level5_ret2csu.py",
             "out": log_lines("level5_ret2csu.log")},
        ],
    },
    {
        "id": "outro", "kind": "card", "label": "10 / 10　谢谢观看",
        "tts": "以上就是实验 2A 的全部内容：从 ret2text，到需要泄露 libc 的 ret2libc3，"
               "再到六十四位下没有参数 gadget 时的 ret2csu。完整代码、日志和报告都在 GitHub 仓库 "
               "joigy 斜杠 lab2a 中，谢谢观看。",
        "sub": "完整代码 / 日志 / 报告：github.com/joigy/lab2a\n"
               "实验 2A：ret2text → ret2libc3 → ret2csu",
        "title": "谢谢观看",
        "subtitle": "实验 2A：从 ret2text 到 ret2csu",
        "meta": ["潘政跃　292628015059014", "GitHub: joigy/lab2a"],
        "chips": ["真实运行日志", "1080p", "TTS + 字幕"],
    },
]


# ---------------------------------------------------------------- render
def color_for(ln):
    if ln.startswith("[+]"):
        return GREEN
    if ln.startswith("[*]"):
        return BLUE
    if ln.startswith("[x]"):
        return ORANGE
    if ln.startswith("[!]"):
        return RED
    if "PWNED" in ln or "flag{" in ln or "Congrt" in ln or ln.startswith("uid="):
        return GREEN
    if ln.startswith("0x") and " : " in ln:
        return (210, 168, 255)
    return FG


def draw_window(img, label, lines, cursor=False):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([WIN_X, WIN_Y, WIN_X + WIN_W, WIN_Y + WIN_H],
                        radius=14, fill=WIN, outline=BORDER, width=1)
    d.rounded_rectangle([WIN_X, WIN_Y, WIN_X + WIN_W, WIN_Y + 54], radius=14, fill=BAR)
    d.rectangle([WIN_X, WIN_Y + 42, WIN_X + WIN_W, WIN_Y + 54], fill=BAR)
    d.line([WIN_X, WIN_Y + 54, WIN_X + WIN_W, WIN_Y + 54], fill=BORDER, width=1)
    for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        x = WIN_X + 22 + i * 22
        d.ellipse([x, WIN_Y + 17, x + 13, WIN_Y + 30], fill=c)
    title = "exp2 — bash — 120×32"
    draw_text(d, WIN_X + WIN_W / 2 - text_w(title) / 2, WIN_Y + 15, title, DIM,
              mono=UI_SMALL, cjk=UI_SMALL)

    y = TERM_Y
    for ln in lines[-MAX_LINES:]:
        if ln.startswith("$ "):
            draw_text(d, TERM_X, y, "$", GREEN, mono=TERM_FONT_B)
            draw_text(d, TERM_X + TERM_FONT.getlength("$ "), y, ln[2:], WHITE, mono=TERM_FONT)
        else:
            draw_text(d, TERM_X, y, ln, color_for(ln))
        y += LINE_H
    if cursor:
        last = next((x for x in reversed(lines) if x.strip()), "")
        if last.startswith("$ "):
            cx = TERM_X + TERM_FONT.getlength(last)
        else:
            cx = TERM_X + text_w(last)
        d.rectangle([cx + 2, y - LINE_H + 2, cx + 13, y - LINE_H + 19], fill=(180, 220, 255))


def render_term(label, lines, cursor, progress, seg_idx, total_seg):
    img = base_img().copy()
    d = ImageDraw.Draw(img)
    draw_text(d, 96, 58, "软件与系统安全 · 实验 2A", DIM, mono=UI_SMALL, cjk=UI_SMALL)
    draw_text(d, W - 96 - text_w(label, UI_SMALL, UI_SMALL), 58, label, ACCENT,
              mono=UI_SMALL, cjk=UI_SMALL)
    d.line([96, 96, W - 96, 96], fill=(38, 50, 68), width=1)
    draw_window(img, label, lines, cursor)
    # progress
    d.rectangle([90, H - 18, W - 90, H - 14], fill=(30, 41, 59))
    d.rectangle([90, H - 18, 90 + int((W - 180) * progress), H - 14], fill=ACCENT)
    draw_text(d, 90, H - 48, f"SEG {seg_idx:02d} / {total_seg:02d}", DIM,
              mono=UI_SMALL, cjk=UI_SMALL)
    draw_text(d, W - 90 - text_w("github.com/joigy/lab2a", UI_SMALL, UI_SMALL), H - 48,
              "github.com/joigy/lab2a", DIM, mono=UI_SMALL, cjk=UI_SMALL)
    return img


def render_card(seg, progress, seg_idx, total_seg):
    img = base_img().copy()
    d = ImageDraw.Draw(img)
    draw_text(d, 96, 58, "软件与系统安全 · 实验 2A", DIM, mono=UI_SMALL, cjk=UI_SMALL)
    draw_text(d, W - 96 - text_w(seg["label"], UI_SMALL, UI_SMALL), 58, seg["label"], ACCENT,
              mono=UI_SMALL, cjk=UI_SMALL)
    d.line([96, 96, W - 96, 96], fill=(38, 50, 68), width=1)

    cy = 330
    draw_text(d, 120, cy, seg["title"], WHITE, mono=UI_HUGE, cjk=UI_HUGE)
    draw_text(d, 124, cy + 118, seg["subtitle"], ACCENT, mono=UI, cjk=UI)
    y = cy + 220
    for m in seg.get("meta", []):
        draw_text(d, 124, y, m, DIM, mono=UI_SMALL, cjk=UI_SMALL)
        y += 38
    y += 26
    x = 124
    for ch in seg.get("chips", []):
        w = text_w(ch, UI_SMALL, UI_SMALL) + 28
        d.rounded_rectangle([x, y, x + w, y + 40], radius=20, outline=(60, 80, 110), width=1,
                            fill=(18, 26, 40))
        draw_text(d, x + 14, y + 7, ch, FG, mono=UI_SMALL, cjk=UI_SMALL)
        x += w + 14
    d.rectangle([90, H - 18, W - 90, H - 14], fill=(30, 41, 59))
    d.rectangle([90, H - 18, 90 + int((W - 180) * progress), H - 14], fill=ACCENT)
    draw_text(d, 90, H - 48, f"SEG {seg_idx:02d} / {total_seg:02d}", DIM,
              mono=UI_SMALL, cjk=UI_SMALL)
    return img


# ---------------------------------------------------------------- timeline
def build_events(seg, progress, idx, total):
    events = []  # (image, duration)
    if seg["kind"] == "card":
        events.append((render_card(seg, progress, idx, total), 0.1))
        return events

    lines = []
    def emit(dt, cursor=True):
        events.append((render_term(seg["label"], list(lines), cursor, progress, idx, total), dt))

    emit(0.1)
    for sc in seg["screens"]:
        cmd = sc["cmd"]
        # 换行后的命令行
        wrapped = wrap_mono("$ " + cmd, TERM_W)
        start_lines = len(lines)
        for i in range(1, len(cmd) + 1, 2):
            part = wrap_mono("$ " + cmd[:i], TERM_W)
            lines = lines[:start_lines] + part
            emit(0.045)
        lines = lines[:start_lines] + wrapped
        emit(0.18)
        for j, ln in enumerate(sc["out"]):
            for w in wrap_mono(ln, TERM_W):
                lines.append(w)
            if len(lines) > 400:
                lines = lines[-400:]
            emit(0.16, cursor=False)
            if (j + 1) % 6 == 0:
                emit(0.25, cursor=False)
        emit(0.55, cursor=False)
    return events


def tts_wav(seg, path):
    aiff = path + ".aiff"
    subprocess.run(["say", "-v", "Tingting", "-r", "172", "-o", aiff, seg["tts"]], check=True)
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-i", aiff, "-ar", "44100", "-ac", "2", path], check=True)
    os.remove(aiff)
    with wave.open(path, "rb") as w:
        return w.getnframes() / w.getframerate()


def srt_time(t):
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = int(t % 60)
    ms = int(round((t - int(t)) * 1000))
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def split_cues(text, max_len=30):
    parts = re.split(r"(?<=[。！？；])", text.replace("\n", ""))
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        while len(p) > max_len:
            cut = max(p.rfind("，", 0, max_len), p.rfind("、", 0, max_len), p.rfind(" ", 0, max_len))
            if cut <= 8:
                cut = max_len
            out.append(p[:cut + 1].strip())
            p = p[cut + 1:].strip()
        if p:
            out.append(p)
    return out


def wrap_sub(s, n=24):
    lines = wrap_cjk(s, n * 24, UI_SMALL) if False else [s[i:i + n] for i in range(0, len(s), n)]
    return "\n".join(lines[:2]) if len(lines) > 1 else s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    args = ap.parse_args()

    for d in (FRAMES, AUDIO, SEGS):
        os.makedirs(d, exist_ok=True)

    selected = [s for s in SEGMENTS if not args.only or s["id"] == args.only]
    total = len(SEGMENTS)
    srt = []
    cursor_time = 0.0
    seg_files = []

    for idx, seg in enumerate(SEGMENTS, 1):
        if args.only and seg["id"] != args.only:
            continue
        print(f"[*] segment {seg['id']}")
        wav = os.path.join(AUDIO, seg["id"] + ".wav")
        D = tts_wav(seg, wav)

        progress = (idx - 1) / total
        events = build_events(seg, progress, idx, total)
        A = sum(d for _, d in events)
        if D > A * 1.15:
            scale = min(2.8, (D * 0.82) / max(A, 0.1))
            events = [(im, d * scale) for im, d in events]
            A = sum(d for _, d in events)
        target = max(A + 1.0, D + 1.4)
        if target - A > 0:
            events.append((events[-1][0], target - A))

        # frames
        segdir = os.path.join(FRAMES, seg["id"])
        shutil.rmtree(segdir, ignore_errors=True)
        os.makedirs(segdir)
        concat = []
        t = 0.0
        for k, (im, dur) in enumerate(events):
            fn = os.path.join(segdir, f"{k:05d}.png")
            im.save(fn)
            concat.append(f"file '{fn}'\nduration {dur:.3f}\n")
            t += dur
        concat.append(f"file '{os.path.join(segdir, f'{len(events)-1:05d}.png')}'\n")
        txt = os.path.join(segdir, "list.txt")
        open(txt, "w").write("ffconcat version 1.0\n" + "".join(concat))

        # subtitles
        cues = split_cues(seg["sub"])
        weights = [max(1, len(c)) for c in cues]
        total_w = sum(weights)
        st = cursor_time + 0.15
        span = max(1.0, D - 0.2)
        for c, w in zip(cues, weights):
            d = span * w / total_w
            srt.append((st, st + d, wrap_sub(c)))
            st += d

        # audio padded to target
        padded = os.path.join(AUDIO, seg["id"] + "_pad.wav")
        subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                        "-i", wav, "-af", f"volume=1.15,apad=whole_dur={target:.3f}",
                        "-ar", "44100", "-ac", "2", padded], check=True)

        out = os.path.join(SEGS, seg["id"] + ".mp4")
        subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                        "-f", "concat", "-safe", "0", "-i", txt,
                        "-i", padded,
                        "-vf", "fps=24,format=yuv420p,fade=t=in:st=0:d=0.25",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                        "-c:a", "aac", "-b:a", "160k", "-t", f"{target:.3f}",
                        "-movflags", "+faststart", out], check=True)
        seg_files.append((out, target))
        cursor_time += target
        print(f"    TTS {D:.2f}s  anim {A:.2f}s  target {target:.2f}s")

    # SRT
    srt_path = os.path.join(VID, "2A_demo.srt")
    with open(srt_path, "w", encoding="utf-8") as f:
        for i, (a, b, txt) in enumerate(srt, 1):
            f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n")

    if args.only:
        print("partial build done:", seg_files[0][0])
        return

    # concat segments
    listfile = os.path.join(VID, "segments.txt")
    with open(listfile, "w") as f:
        for p, _ in seg_files:
            f.write(f"file '{p}'\n")
    nosub = os.path.join(VID, "2A_demo_nosub.mp4")
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-f", "concat", "-safe", "0", "-i", listfile,
                    "-c", "copy", nosub], check=True)

    final = os.path.join(VID, "2A_demo.mp4")
    style = ("FontName=PingFang SC,FontSize=30,PrimaryColour=&H00FFFFFF,"
             "OutlineColour=&H90000000,BorderStyle=1,Outline=2,Shadow=0,"
             "Alignment=2,MarginV=36")
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-i", "2A_demo_nosub.mp4",
                    "-vf", f"subtitles=2A_demo.srt:force_style='{style}'",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                    "-c:a", "copy", "-movflags", "+faststart", "2A_demo.mp4"],
                   cwd=VID, check=True)
    print("final:", final, f"{sum(t for _, t in seg_files)/60:.1f} min")


if __name__ == "__main__":
    main()
