#!/usr/bin/env bash
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/docs/logs"
mkdir -p "$OUT"

{
  echo "\$ docker exec exp2 uname -m"
  docker exec exp2 uname -m
  echo "\$ docker exec exp2 ldd --version | head -1"
  docker exec exp2 ldd --version | head -1
  echo "\$ docker exec exp2 gcc --version | head -1"
  docker exec exp2 gcc --version | head -1
} > "$OUT/env_2a.txt"

{
  echo "\$ docker exec exp2 objdump -d -M intel build/ret2text | sed -n '/<vuln>:/,/gets@plt/p'"
  docker exec exp2 objdump -d -M intel /work/2A/build/ret2text | sed -n '/<vuln>:/,/gets@plt/p'
  echo
  echo "\$ docker exec exp2 objdump -d -M intel build/ret2text | sed -n '/<vuln>:/,/^\$/p' | tail -5"
  docker exec exp2 objdump -d -M intel /work/2A/build/ret2text | sed -n '/<vuln>:/,/^$/p' | tail -5
} > "$OUT/offset.txt"

{
  echo "\$ readelf -lW build/ret2shellcode | grep -E 'LOAD|GNU_STACK'"
  docker exec exp2 readelf -lW /work/2A/build/ret2shellcode | grep -E 'LOAD|GNU_STACK'
} > "$OUT/ret2shellcode_seg.txt"

{
  echo "\$ ROPgadget --binary build/ret2syscall | grep -E 'pop eax ; ret$|pop ebx ; ret$|pop edx|int 0x80$|xor ecx, ecx ; pop ebx'"
  awk '/: pop eax ; ret$|: pop ebx ; ret$|: pop edx ; pop ebx ; ret$|: int 0x80$|: xor ecx, ecx ; pop ebx|: xor edx, edx ; pop ebx/' "$ROOT/../lab2a/2A/logs/../gadgets.txt" 2>/dev/null || true
} > "$OUT/ret2syscall_gadgets.txt"

{
  echo "\$ objdump -d -M intel level5 | sed -n '/<__libc_csu_init>:/,/ret/p'"
  docker exec exp2 objdump -d -M intel /work/2A/medium-rop/hitcon-level5/level5 | sed -n '/<__libc_csu_init>:/,/400625/p'
} > "$OUT/level5_csu.txt"

{
  echo "\$ docker exec exp2 ldd --version | head -1"
  docker exec exp2 ldd --version | head -1
  echo "\$ docker exec exp16 ldd --version | head -1"
  docker exec exp16 ldd --version | head -1
} > "$OUT/env_2b.txt"

{
  echo "\$ gcc unsorted_demo.c -o unsorted_demo && ./unsorted_demo"
  docker exec exp16 bash -lc 'cd /work/2B/magicheap && gcc unsorted_demo.c -o unsorted_demo && ./unsorted_demo'
} > "$OUT/unsorted_demo.txt"
echo "done"
