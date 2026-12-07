#!/usr/bin/env python3
"""生成 checksec 汇总表（实际读取 ELF 文件头/段表）。"""
import os
import sys

from pwn import ELF, context

context.log_level = "error"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = [
    ("2A/build/ret2text", "ret2text"),
    ("2A/build/ret2shellcode", "ret2shellcode"),
    ("2A/build/ret2syscall", "ret2syscall"),
    ("2A/build/ret2libc1", "ret2libc1"),
    ("2A/build/ret2libc2", "ret2libc2"),
    ("2A/build/ret2libc3", "ret2libc3"),
    ("2A/medium-rop/hitcon-level5/level5", "level5"),
    ("2B/noteheap/noteheap", "noteheap"),
    ("2B/magicheap/magicheap", "magicheap"),
]


def yn(v):
    return {True: "Yes", False: "No", None: "No"}[v]


def nx(v):
    return "Disabled" if not v else "Enabled"


def main():
    print("$ python3 scripts/checksec_table.py")
    print(f"{'binary':<15}{'arch':<10}{'RELRO':<14}{'Canary':<8}{'NX':<9}{'PIE':<6}")
    print("-" * 60)
    for path, name in FILES:
        e = ELF(os.path.join(ROOT, path))
        print(
            f"{name:<15}{e.arch:<10}{str(e.relro):<14}{yn(e.canary):<8}"
            f"{nx(e.nx):<9}{yn(e.pie):<6}"
        )


if __name__ == "__main__":
    main()
