# 实验 2A 讲解稿（录音版）

开头留 2 秒空白，结尾留 2 秒；每段之间停 2 秒，不要说话。  
灰色标签不用读，只读正文。语速自然，读长了后期可以补静止帧或轻微变速。

## 片头

大家好，这是软件与系统安全实验 2A 的演示。

（停 2 秒）

## 01　实验环境

先看实验环境：
i686 用户空间，glibc 2.31。
checksec 显示六个课堂靶机，加上扩展题 level5。

（停 2 秒）

## 02　ret2text

ret2text 的漏洞在 vuln 的 gets。
缓冲区距离 ebp 是 0x6c，覆盖到返回地址需要 112 字节。
把返回地址改成 secure，就能执行 system。

（停 2 秒）

## 03　ret2shellcode

ret2shellcode 用 mprotect 把 buf2 设为可读写可执行。
三十字节的 shellcode 不含零字节，返回地址覆盖成 buf2。

（停 2 秒）

## 04　ret2syscall

ret2syscall 没有 system，但有 bin sh。
我们用 gadget 设置 eax、ebx、ecx、edx，然后执行 int 0x80，发起 execve。

（停 2 秒）

## 05　ret2libc1

ret2libc1 有 system 的 PLT 和 bin sh，只要按 cdecl 约定构造 system 的栈帧。

（停 2 秒）

## 06　ret2libc2

ret2libc2 没有 bin sh，先用 gets 写入 buf2，再用 pop ebx 平衡栈，最后调用 system。

（停 2 秒）

## 07　ret2libc3

ret2libc3 既没有 system 也没有字符串。
第一次用 puts 泄露 libc 基址，第二次用 gets 写入 bin sh，再调用 system。

（停 2 秒）

## 08　ret2csu（level5）

最后是 level5。六十四位程序没有 pop rdi 这些参数 gadget。
我们用 libc csu init 的通用 gadget：先设置 rdx、rsi、edi，再 call write 泄露 libc；然后用 libc 里的 pop rdi 调用 system。

（停 2 秒）

## 片尾

实验 2A 演示结束。代码和报告在 GitHub 的 joigy lab2a，谢谢观看。

---

## 读音提示（不用读出来）

- `0x6c` 读“零 x 六 c”
- `bin sh` 即 `/bin/sh`
- `cdecl` 读“C decl”
- `__libc_csu_init` 读“libc csu init”
- `joigy/lab2a` 读“joigy lab2a”
- `ret2text` / `ret2shellcode` / `ret2syscall` / `ret2libc` / `ret2csu` 可读“ret to text”等

打印版：`docs/voiceover_2A_readable.pdf`  
深色大字版：用浏览器打开 `docs/voiceover_2A_readable.html`
