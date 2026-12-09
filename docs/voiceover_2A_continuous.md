# 实验 2A 讲解稿（一镜到底版）

> 用法：从头到尾读一遍，**每段之间停 2 秒**，开头和结尾各留 2 秒空白。
> 不用报“第几段”，只要停顿清楚，我会按静音点切开。
> 建议先静音播放一遍 `video/2A_live.mp4`，熟悉每段画面，再开始录。

---

【开头留 2 秒空白】

大家好，这是软件与系统安全实验 2A 的演示。

（停 2 秒）

先看实验环境：i686 用户空间、glibc 2.31。checksec 显示六个课堂靶机，加上扩展题 level5。

（停 2 秒）

ret2text 的漏洞在 vuln 的 gets。缓冲区距离 ebp 是 0x6c，覆盖到返回地址需要 112 字节。把返回地址改成 secure，就能执行 system。

（停 2 秒）

ret2shellcode 用 mprotect 把 buf2 设为可读写可执行。三十字节的 shellcode 不含零字节，返回地址覆盖成 buf2。

（停 2 秒）

ret2syscall 没有 system，但有 bin sh。我们用 gadget 设置 eax、ebx、ecx、edx，然后执行 int 0x80，发起 execve。

（停 2 秒）

ret2libc1 有 system 的 PLT 和 bin sh，只要按 cdecl 约定构造 system 的栈帧。

（停 2 秒）

ret2libc2 没有 bin sh，先用 gets 写入 buf2，再用 pop ebx 平衡栈，最后调用 system。

（停 2 秒）

ret2libc3 既没有 system 也没有字符串。第一次用 puts 泄露 libc 基址，第二次用 gets 写入 bin sh，再调用 system。

（停 2 秒）

最后是 level5。六十四位程序没有 pop rdi 这些参数 gadget，我们用 libc csu init 的通用 gadget：先设置 rdx、rsi、edi，再 call write 泄露 libc；然后用 libc 里的 pop rdi 调用 system。

（停 2 秒）

实验 2A 演示结束。代码和报告在 GitHub 的 joigy lab2a，谢谢观看。

【结尾留 2 秒空白】

---

## 录音要求

- 文件保存为 `voice/raw/full.m4a` 或 `voice/raw/full.wav`；
- 安静环境，不要背景音乐；
- 每段之间的 2 秒停顿尽量干净，不要说话、不要有键盘声；
- 读快一点/慢一点都没关系；如果某段读得明显长，我会在画面切换处补静止帧或轻微变速；
- 录完告诉我文件位置即可。

## 我会怎么剪

1. 用静音检测找出 9 个段间停顿，切成 10 段；
2. 按 `docs/voiceover_2A.md` 的段落顺序逐段核对；
3. 统一音量、轻度降噪，按画面段落起点对齐；
4. 用讲解稿字幕替换当前视频的要点字幕，输出 `video/2A_live_vo.mp4`；
5. 更新提交包里的 `..._ex2A_play.mp4`。

如果某两个段之间的停顿不够明显，我会用波形和文本长度辅助切分；必要时再请你补录那一小段。
