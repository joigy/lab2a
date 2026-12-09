#!/usr/bin/env bash
# 真实屏幕录制用的 2A 演示脚本：逐字显示命令并真实执行
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

LOG="$ROOT/video/live_timeline.txt"
: > "$LOG"
echo "$(date +%s.%N)" > "$ROOT/video/live_start.txt"
rm -f "$ROOT/video/live_done.txt"

export TERM=xterm-256color
export CLICOLOR=1
export PYTHONUNBUFFERED=1

section() {
    clear
    printf '\033[1;36m============================================================\033[0m\n'
    printf '\033[1;36m  %s\033[0m\n' "$1"
    printf '\033[1;36m============================================================\033[0m\n\n'
    printf '%s\t%s\n' "$(date +%s.%N)" "$1" >> "$LOG"
    sleep 1.5
}

type_cmd() {
    local cmd="$1" i
    printf '\033[1;32m$\033[0m '
    for ((i = 0; i < ${#cmd}; i++)); do
        printf '%s' "${cmd:i:1}"
        sleep 0.028
    done
    printf '\n'
    sleep 0.4
    eval "$cmd"
    printf '\n'
    sleep 1.6
}

clear
printf '\033[1;36m'
cat <<'BANNER'
  ============================================================
       软件与系统安全 · 实验 2A 演示
       ret2text / ret2shellcode / ret2syscall
       ret2libc1 / ret2libc2 / ret2libc3
       + CTF-wiki 中级 ROP：ret2csu
  ============================================================
BANNER
printf '\033[0m'
sleep 2.2

section "01  实验环境"
type_cmd "docker exec exp2 uname -m"
type_cmd "docker exec exp2 ldd --version | head -1"
type_cmd "python3 scripts/checksec_table.py"

section "02  ret2text"
type_cmd "docker exec exp2 objdump -d -M intel /work/2A/build/ret2text | sed -n '/<vuln>:/,/gets@plt/p'"
type_cmd "sed -n '/payload = flat/,/^)/p' 2A/exploit/ret2text.py"
type_cmd "AUTO=1 python3 2A/exploit/ret2text.py"

section "03  ret2shellcode"
type_cmd "docker exec exp2 readelf -lW /work/2A/build/ret2shellcode | grep -E 'LOAD|GNU_STACK'"
type_cmd "xxd -p 2A/build/shellcode.bin"
type_cmd "AUTO=1 python3 2A/exploit/ret2shellcode.py"

section "04  ret2syscall"
type_cmd "ROPgadget --binary 2A/build/ret2syscall | grep -E 'pop eax ; ret$|pop ebx ; ret$|pop edx|int 0x80$'"
type_cmd "sed -n '/payload = flat/,/^)/p' 2A/exploit/ret2syscall.py"
type_cmd "AUTO=1 python3 2A/exploit/ret2syscall.py"

section "05  ret2libc1"
type_cmd "sed -n '/payload = flat/,/^)/p' 2A/exploit/ret2libc1.py"
type_cmd "AUTO=1 python3 2A/exploit/ret2libc1.py"

section "06  ret2libc2"
type_cmd "sed -n '/payload = flat/,/^)/p' 2A/exploit/ret2libc2.py"
type_cmd "AUTO=1 python3 2A/exploit/ret2libc2.py"

section "07  ret2libc3"
type_cmd "grep 'stage1 = flat' 2A/exploit/ret2libc3.py"
type_cmd "sed -n '/stage2 = flat/,/^)/p' 2A/exploit/ret2libc3.py"
type_cmd "AUTO=1 python3 2A/exploit/ret2libc3.py"

section "08  ret2csu（HITCON 2015 level5）"
type_cmd "docker exec exp2 objdump -d -M intel /work/2A/medium-rop/hitcon-level5/level5 | sed -n '/4005f6/,/400624/p'"
type_cmd "sed -n '/payload1 = flat/,/^)/p' 2A/exploit/level5_ret2csu.py"
type_cmd "sed -n '/payload2 = flat/,/^)/p' 2A/exploit/level5_ret2csu.py"
type_cmd "AUTO=1 python3 2A/exploit/level5_ret2csu.py"

clear
printf '\033[1;32m'
cat <<'END'
  ============================================================
       演示结束
       代码 / 日志 / 报告：github.com/joigy/lab2a
  ============================================================
END
printf '\033[0m'
echo "$(date +%s.%N)" > "$ROOT/video/live_done.txt"
sleep 3
