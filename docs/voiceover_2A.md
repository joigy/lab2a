# 实验 2A 讲解配音稿（对应 `video/2A_live.mp4`）

> 视频总长 2:04。下面按 10 段给出**画面时间、建议时长、讲解词**。
> 你可以按段分别录音，我后期逐段对齐、降噪、混音。
> 时间是“建议”，读快了/慢了都没关系，我会用轻微变速和静音补齐来对齐。

## 录音文件与段落对应

| 文件 | 段落 | 画面时间 | 建议时长 | 讲解词 |
|---|---|---|---|---|
| `00_intro` | 片头 | 0:00–0:04 | 3.5–4 s | 大家好，这是软件与系统安全实验 2A 的演示。 |
| `01_env` | 实验环境 | 0:06–0:18 | 11–12 s | 先看实验环境：i686 用户空间、glibc 2.31。checksec 显示六个课堂靶机，加上扩展题 level5。 |
| `02_ret2text` | ret2text | 0:18–0:33 | 14–15 s | ret2text 的漏洞在 vuln 的 gets。缓冲区距离 ebp 是 0x6c，覆盖到返回地址需要 112 字节。把返回地址改成 secure，就能执行 system。 |
| `03_ret2shellcode` | ret2shellcode | 0:33–0:47 | 13–14 s | ret2shellcode 用 mprotect 把 buf2 设为可读写可执行。三十字节的 shellcode 不含零字节，返回地址覆盖成 buf2。 |
| `04_ret2syscall` | ret2syscall | 0:47–1:03 | 15–16 s | ret2syscall 没有 system，但有 bin sh。我们用 gadget 设置 eax、ebx、ecx、edx，然后执行 int 0x80，发起 execve。 |
| `05_ret2libc1` | ret2libc1 | 1:03–1:12 | 9–10 s | ret2libc1 有 system 的 PLT 和 bin sh，只要按 cdecl 约定构造 system 的栈帧。 |
| `06_ret2libc2` | ret2libc2 | 1:12–1:22 | 9–10 s | ret2libc2 没有 bin sh，先用 gets 写入 buf2，再用 pop ebx 平衡栈，最后调用 system。 |
| `07_ret2libc3` | ret2libc3 | 1:22–1:35 | 13–14 s | ret2libc3 既没有 system 也没有字符串。第一次用 puts 泄露 libc 基址，第二次用 gets 写入 bin sh，再调用 system。 |
| `08_ret2csu` | ret2csu | 1:35–1:57 | 21–23 s | 最后是 level5。六十四位程序没有 pop rdi 这些参数 gadget，我们用 libc csu init 的通用 gadget：先设置 rdx、rsi、edi，再 call write 泄露 libc；然后用 libc 里的 pop rdi 调用 system。 |
| `09_outro` | 片尾 | 1:57–2:04 | 6–7 s | 实验 2A 演示结束。代码和报告在 GitHub 的 joigy lab2a，谢谢观看。 |

## 发音提示

- `ret2text` / `ret2shellcode` / `ret2syscall` / `ret2libc` / `ret2csu`：可以读成 “ret to text / ret to shellcode / ret to syscall / ret to libc / ret to csu”，也可以直接读字母。
- `0x6c`：读“零 x 六 c”或“0x6c”都可以。
- `/bin/sh`：稿子里写成“bin sh”，读“bin sh”即可。
- `cdecl`：读 “C decl”。
- `__libc_csu_init`：稿子里写成 “libc csu init”，读“libc csu init”。
- `joigy/lab2a`：读 “joigy slash lab2a”。

## 录音要求

1. 建议**按段分文件录**，文件名严格用上表第一列，扩展名 `.wav` 或 `.m4a`：
   ```
   voice/raw/00_intro.wav
   voice/raw/01_env.wav
   ...
   voice/raw/09_outro.wav
   ```
2. 安静环境，不要背景音乐；手机录音也可以，尽量靠近麦克风。
3. 每段开头和结尾各留 0.3–0.5 秒空白，方便我对齐。
4. 先录 `00_intro` 发我试听，确认音量/噪声没问题后再录其余段落。
5. 如果某段读得比建议时长多 2 秒以上，不用重录，告诉我即可；我会用轻微变速（±5%）和静音补齐处理。
6. 如果希望一遍连续录完也可以，但分段录对齐最稳。

## 后期我会做什么

- 统一音量（约 -16 LUFS）、轻度降噪、去除爆音；
- 按画面段落起点对齐，必要时 ±5% 变速；
- 把视频里原来的“要点字幕”替换成这份讲解稿的字幕，保证声画字幕一致；
- 输出 `video/2A_live_vo.mp4`，再更新提交包里的 `..._ex2A_play.mp4`。
