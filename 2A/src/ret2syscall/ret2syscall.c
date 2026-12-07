/*
 * 实验2A - ret2syscall
 * 漏洞点：vuln() 中 gets(s) 无长度限制，可覆盖返回地址。
 * 可利用点：程序中没有 system() 函数，但 data 段存在 "/bin/sh" 字符串。
 *           攻击者通过 ROP 布置 eax/ebx/ecx/edx 并执行 int 0x80，
 *           直接发起 execve("/bin/sh", NULL, NULL) 系统调用。
 * 编译：gcc -m32 -O0 -fno-pie -no-pie -fno-stack-protector -z noexecstack -static -o ret2syscall ret2syscall.c
 */
#include <stdio.h>
#include <unistd.h>

char sh[] = "/bin/sh";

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
    puts("  Exp2A / ret2syscall");
    puts("========================================");

    vuln();
    exit(0);
}
