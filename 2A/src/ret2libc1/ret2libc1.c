/*
 * 实验2A - ret2libc1
 * 漏洞点：vuln() 中 gets(s) 无长度限制，可覆盖返回地址。
 * 可利用点：程序 secure() 调用了 system()（参数不是 /bin/sh），
 *           rodata 段中另有 "/bin/sh" 字符串。
 *           攻击者只需 ret 到 system@plt，并按 cdecl 约定布置参数。
 * 编译：gcc -m32 -O0 -fno-pie -no-pie -fno-stack-protector -z noexecstack -o ret2libc1 ret2libc1.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

const char binsh[] __attribute__((used)) = "/bin/sh";

void secure(void) {
    system("/bin/echo [secure] you still need to find the shell string");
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
    puts("  Exp2A / ret2libc1");
    puts("========================================");

    vuln();
    exit(0);
}
