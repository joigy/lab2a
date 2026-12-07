/*
 * 实验2A - ret2shellcode
 * 漏洞点：vuln() 中 gets(s) 无长度限制，可覆盖返回地址。
 * 可利用点：程序在启动时把全局缓冲区 buf2 所在页设置为 rwx，
 *           并且 vuln() 用 strncpy() 把 gets() 读入的内容复制到 buf2。
 *           攻击者可以把 shellcode 写入 buf2，再劫持返回地址跳转到 buf2。
 * 编译：gcc -m32 -O0 -fno-pie -no-pie -fno-stack-protector -z execstack -o ret2shellcode ret2shellcode.c
 */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/mman.h>

#define BUF2_SIZE 0x100

char buf2[BUF2_SIZE];

/* 把 buf2 所在的内存页标记为可读、可写、可执行 */
static void make_buf2_executable(void) {
    unsigned long page = (unsigned long)buf2 & ~0xfffUL;
    if (mprotect((void *)page, 0x1000, PROT_READ | PROT_WRITE | PROT_EXEC) != 0) {
        perror("mprotect");
        exit(1);
    }
}

void vuln(void) {
    char s[100];

    puts("Show me your shellcode:");
    gets(s);

    /* 把输入复制到 rwx 缓冲区，存在明显的栈溢出 */
    strncpy(buf2, s, BUF2_SIZE - 1);
    buf2[BUF2_SIZE - 1] = '\0';

    puts("Copied to buf2, bye!");
}

int main(void) {
    setvbuf(stdin, NULL, _IONBF, 0);
    setvbuf(stdout, NULL, _IONBF, 0);

    make_buf2_executable();

    puts("========================================");
    puts("  Exp2A / ret2shellcode");
    puts("========================================");

    vuln();
    exit(0);
}
