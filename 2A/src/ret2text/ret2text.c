/*
 * 实验2A - ret2text
 * 漏洞点：vuln() 中 gets(s) 无长度限制，可覆盖返回地址。
 * 可利用点：程序自身 secure() 中调用了 system("/bin/sh")，代码段要素齐全。
 * 编译：gcc -m32 -O0 -fno-pie -no-pie -fno-stack-protector -z noexecstack -o ret2text ret2text.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

void secure(void) {
    system("/bin/sh");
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
    puts("  Exp2A / ret2text");
    puts("========================================");

    vuln();
    exit(0);
}
