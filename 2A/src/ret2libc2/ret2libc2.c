/*
 * 实验2A - ret2libc2
 * 漏洞点：vuln() 中 gets(s) 无长度限制，可覆盖返回地址。
 * 可利用点：程序有 system@plt 与 gets@plt，但二进制中没有任何 "/bin/sh" 字符串。
 *           攻击者先用 gets() 把 "/bin/sh" 写入可写的 buf2，
 *           再调用 system(buf2)，即"重复 ROP"。
 * 编译：gcc -m32 -O0 -fno-pie -no-pie -fno-stack-protector -z noexecstack -o ret2libc2 ret2libc2.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

char buf2[0x100];

void secure(void) {
    system("/bin/echo [secure] no shell string here");
}

void vuln(void) {
    char s[100];

    puts("Show me your payload:");
    gets(s);
    puts("Bye!");
}

int main(void) {
    setvbuf(stdin, NULL, _IONBF, 0);
    setvbuf(stdout, NULL, _IONBF, 0);

    puts("========================================");
    puts("  Exp2A / ret2libc2");
    puts("========================================");

    vuln();
    exit(0);
}
