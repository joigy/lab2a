# 实验 2A 演示视频脚本

> 目标时长：12～18 分钟。建议 1080p、终端字号 18～20、窗口 120×40。
> 录制前先执行 `docker start exp2 exp64`，并确认 `docker ps` 能看到两个容器。
> 视频里不要出现个人隐私信息；报告封面的学号可以保留，桌面通知请关闭。

## 0. 录制准备清单

| 项目 | 命令 / 操作 |
|---|---|
| 启动容器 | `docker start exp2 exp64` |
| 确认环境 | `docker exec exp2 uname -m` → `i686` |
| 终端布局 | 左：终端；右：可选，显示报告或源码 |
| 录屏工具 | macOS QuickTime（文件→新建屏幕录制）或 OBS |
| 演示目录 | `cd lab2a` |

---

## 1. 开场与环境（约 1.5 分钟）

**画面**：终端，当前目录 `lab2a`。

**旁白**：

> 大家好，这是《软件与系统安全》实验 2A 的演示。本实验在 32 位 Linux 环境下复现 6 种 ROP 利用，并完成 CTF-wiki 中级 ROP 的 ret2csu 题目。由于宿主是 Apple Silicon，我用 Docker 的 linux/386 镜像和 qemu-i386 提供完整的 i686 用户空间。

**输入**：

```bash
docker ps
docker exec exp2 uname -m
docker exec exp2 ldd --version | head -1
python3 scripts/checksec_table.py
```

**讲解要点**：

- 指出 `i686` 和 `glibc 2.31`；
- 在 checksec 表中强调：ret2text 仅 NX、ret2shellcode NX 关闭、ret2syscall 的 Canary 是静态链接误报、其余为 Partial RELRO + 非 PIE。

---

## 2. ret2text（约 2 分钟）

**输入**：

```bash
sed -n '1,80p' 2A/src/ret2text/ret2text.c
docker exec exp2 objdump -d -M intel /work/2A/build/ret2text | sed -n '/<vuln>:/,/gets@plt/p'
python3 2A/exploit/ret2text.py
```

**旁白**：

> 第一个是 ret2text。程序自己有一个 secure 函数，里面执行 system("/bin/sh")。
> 漏洞在 vuln 的 gets：缓冲区在 ebp-0x6c，覆盖到返回地址需要 0x6c 加 4，也就是 112 字节。
> payload 是 112 个 A，加上 secure 的地址，再跟 exit@plt 和 0，保证 shell 退出后进程干净结束。

**演示动作**：

- 运行脚本后出现 shell；
- 输入 `id`、`pwd`，展示 `uid=0`；
- 输入 `exit` 退出。

**预期输出**：`PWNED_RET2TEXT` 与 `uid=0(root)`。

---

## 3. ret2shellcode（约 2 分钟）

**输入**：

```bash
docker exec exp2 readelf -lW /work/2A/build/ret2shellcode | grep -E 'LOAD|GNU_STACK'
xxd -p 2A/build/shellcode.bin
python3 2A/exploit/ret2shellcode.py
```

**旁白**：

> 第二个是 ret2shellcode。程序用 mprotect 把全局 buf2 所在页设成 rwx，并且把 gets 的输入 strncpy 到 buf2。
> 我构造了 30 字节的 execve("/bin/sh") shellcode，特意保证没有 0x00，因为 strncpy 遇到 0 会截断。
> 返回地址被覆盖成 buf2 的地址，函数返回后直接执行 shellcode。

**演示动作**：

- 在 shell 里执行 `id`；
- 说明 `readelf` 中 `GNU_STACK RWE` 表示栈可执行，buf2 页在运行时被 mprotect 为 rwx。

---

## 4. ret2syscall（约 2.5 分钟）

**输入**：

```bash
ROPgadget --binary 2A/build/ret2syscall | grep -E 'pop eax ; ret$|pop ebx ; ret$|pop edx|int 0x80$|xor ecx, ecx ; pop ebx'
python3 2A/exploit/ret2syscall.py
```

**旁白**：

> 第三个是 ret2syscall。程序是静态链接，没有 system，但数据段有 /bin/sh。
> 目标是 execve：eax 等于 0xb，ebx 指向 /bin/sh，ecx 和 edx 为 0，然后 int 0x80。
> 这个二进制里没有干净的 pop ecx 和 pop edx，所以我用了两个带副作用的组合 gadget：一个清零 ecx、一个清零 edx，同时设置 ebx。最后再设置 eax，避免被前面的 gadget 清零。
> 这里也顺便说明：静态链接下 checksec 报 Canary 是符号误报，源码其实是 -fno-stack-protector。

**演示动作**：

- 展示 gadget 地址；
- 运行后 `id`。

---

## 5. ret2libc1（约 1.5 分钟）

**输入**：

```bash
python3 2A/exploit/ret2libc1.py
```

**旁白**：

> ret2libc1 要素齐全：有 system@plt，也有 /bin/sh，只是后门函数的参数不是 /bin/sh。
> 我们直接 return 到 system@plt，按 cdecl 约定在栈上放返回地址和参数：system 从 [esp+4] 取参数，所以 payload 是 112 字节 + system@plt + exit@plt + /bin/sh 地址 + 0。

---

## 6. ret2libc2（约 1.5 分钟）

**输入**：

```bash
python3 2A/exploit/ret2libc2.py
```

**旁白**：

> ret2libc2 把 /bin/sh 字符串删掉了，但保留了 gets。所以先用 gets 把 /bin/sh 写进全局 buf2，再调用 system(buf2)。
> 关键在栈平衡：gets 返回后 esp 还指着它的参数槽，所以用 pop ebx; ret 把这个槽弹掉，再进入 system。

---

## 7. ret2libc3（约 3 分钟）

**输入**：

```bash
python3 2A/exploit/ret2libc3.py
```

**旁白**：

> ret2libc3 既没有 system，也没有 /bin/sh。程序给了两次输入机会。
> 第一次溢出调用 puts(puts@got)，把 puts 的真实地址打印出来；puts 会一直输出到 0 字节，所以我们取前 4 字节。
> 用 puts 地址减去它在 libc 中的偏移，就得到 libc 基址，再加上 system 的偏移。
> 第二次溢出用 gets 把 /bin/sh 写进 buf2，再调用 system。

**演示动作**：

- 指着日志里的 `leak puts`、`libc base`、`system` 三行；
- 说明本环境是 qemu 用户态，加载地址稳定；真实机器的基址每次不同，但脚本不用改。

---

## 8. 扩展题 ret2csu（约 5 分钟）

**输入**：

```bash
sed -n '1,40p' 2A/medium-rop/hitcon-level5/level5.c
python3 scripts/checksec_table.py | grep level5
docker exec exp2 objdump -d -M intel /work/2A/medium-rop/hitcon-level5/level5 | sed -n '/<__libc_csu_init>:/,/400625/p'
python3 2A/exploit/level5_ret2csu.py
```

**旁白**：

> 最后是 CTF-wiki 中级 ROP 的经典题 HITCON 2015 level5。它是一个 64 位程序，只有一次 read 溢出，二进制里没有 pop rdi、pop rsi、pop rdx。
> 这时要用 __libc_csu_init 里的通用 gadget。0x40061a 连续弹出 rbx、rbp、r12 到 r15；0x400600 把 r13 给 rdx、r14 给 rsi、r15d 给 edi，然后 call [r12+rbx*8]。
> 注意 r12 是二级指针，必须指向 GOT 里的函数指针；rbx 设 0、rbp 设 1，循环只执行一次。
> 第一阶段调用 write(1, write@got, 8)，泄露 write 的真实地址；返回 main，获得第二次 read。
> 第二阶段用 libc 里的 pop rdi; ret 调 system("/bin/sh")。这里前面多放一个 ret 做 16 字节对齐，否则 system 里的 movaps 会崩。

**演示动作**：

- 逐行解释 csu 反汇编（用鼠标或高亮）；
- 运行后出现 shell，执行 `id`、`echo ret2csu_ok`；
- 输入 `exit`，说明进程会回到 main 并正常结束。

---

## 9. 收尾（约 30 秒）

**旁白**：

> 以上就是实验 2A 的全部内容：从最基础的 ret2text，到需要泄露 libc 的 ret2libc3，再到 64 位下没有参数 gadget 时的 ret2csu。完整代码、日志和报告都在 GitHub 仓库 joigy/lab2a 中，谢谢观看。

**画面**：回到终端，显示 `ls 2A/exploit` 与仓库地址。

---

## 附：常见录制问题

| 问题 | 处理 |
|---|---|
| 终端里中文变成方块 | 终端字体换成 Menlo + 苹方，或视频中只用英文路径 |
| 输入命令太长 | 提前把命令写进 `scripts/`，视频里用 `!!` 或复制粘贴 |
| shell 里提示符不明显 | 先执行 `export PS1='\[\e[32m\]\u@exp2\[\e[0m\]:\w\$ '` |
| 运行脚本卡住 | 确认 `AUTO` 未设置时会进入交互；录制交互演示时不要加 `AUTO=1` |
| Docker 未启动 | 先 `open -a Docker`，等鲸鱼图标稳定后再开始录制 |
