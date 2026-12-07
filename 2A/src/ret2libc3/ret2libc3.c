/*
 * 实验2A - ret2libc3
 * 漏洞点：main() 中循环调用 vuln()，vuln() 里 gets(s) 无长度限制。
 * 可利用点：程序既没有 system()，也没有 "/bin/sh"；但存在 gets()/puts()。
 *           第一次溢出：调用 puts(puts@got) 泄露 libc 地址，再返回 main()；
 *           第二次溢出：调用 gets(buf2) 写入 "/bin/sh"，再调用 system(buf2)。
 * 编译：gcc -m32 -O0 -fno-pie -no-pie -fno-stack-protector -z noexecstack -o ret2libc3 ret2libc3.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

char buf2[0x100];

void vuln(void) {
    char s[100];
    puts("Show me your payload:");
    gets(s);
}

int main(void) {
    setvbuf(stdin, NULL, _IONBF, 0);
    setvbuf(stdout, NULL, _IONBF, 0);

    puts("========================================");
    puts("  Exp2A / ret2libc3");
    puts("========================================");

    /* 连续两次机会：第一次泄露 libc，第二次拿到 shell */
    vuln();
    vuln();

    puts("Bye!");
    exit(0);
}
