# 软件与系统安全 实验 2（2A / 2B）

中国科学院大学《软件与系统安全》实验 2A、2B 的完整代码、日志与报告。

- 姓名：潘政跃
- 学号：292628015059014
- 报告：`docs/report_2A.pdf`、`docs/report_2B.pdf`
- 视频脚本：`docs/video_script_2A.md`、`docs/video_script_2B.md`

## 实验内容

### 2A：栈溢出与 ROP（Linux / IA-32）

| 目录 | 内容 |
|---|---|
| `2A/src/ret2text` | 覆盖返回地址跳转到 `system("/bin/sh")` |
| `2A/src/ret2shellcode` | 向 rwx 缓冲区写入 shellcode 并跳转 |
| `2A/src/ret2syscall` | ROP 布置寄存器，`int 0x80` 发起 execve |
| `2A/src/ret2libc1` | 构造 `system("/bin/sh")` 的 cdecl 栈帧 |
| `2A/src/ret2libc2` | `gets` 写入 `"/bin/sh"` 后再调用 `system` |
| `2A/src/ret2libc3` | 泄露 libc 基址后二次劫持 |
| `2A/medium-rop/hitcon-level5` | CTF-wiki 中级 ROP：ret2csu（HITCON 2015 level5） |
| `2A/exploit` | 以上题目的 pwntools 利用脚本 |
| `2A/logs` | 真实运行日志（报告截图来源） |

### 2B：堆内存溢出（glibc ptmalloc2）

| 目录 | 内容 |
|---|---|
| `2B/magicheap` | 复现题：HITCON Training lab14 magic heap（Unsorted Bin Attack） |
| `2B/magicheap/unsorted_demo.c` | Unsorted Bin Attack 原理验证程序 |
| `2B/noteheap` | 自命题：NoteHeap（UAF + tcache poisoning + `__free_hook`） |
| `2B/exploit` | 两道题的利用脚本 |
| `2B/logs` | 真实运行日志 |

## 环境

- 2A / NoteHeap：Ubuntu 20.04 i386，glibc 2.31，gcc 9.4.0
- magic heap：Ubuntu 16.04 amd64，glibc 2.23
- 宿主为 Apple Silicon macOS，通过 Docker `linux/386`、`linux/amd64` 运行

```bash
docker run -d --name exp2  --platform linux/386 \
  -v "$PWD:/work" i386/ubuntu:20.04 sleep infinity
docker run -d --name exp64 --platform linux/amd64 \
  -v "$PWD:/work" ubuntu:20.04 sleep infinity
docker run -d --name exp16 --platform linux/amd64 \
  -v "$PWD:/work" ubuntu:16.04 sleep infinity
```

## 复现

```bash
# 编译 2A 靶机
docker exec exp2 bash -lc 'cd /work/2A/src && make'

# 运行 2A 利用（AUTO=1 自动执行 id 并打印结果；不加则进入交互）
cd 2A/exploit
AUTO=1 python3 ret2text.py
AUTO=1 python3 ret2libc3.py
AUTO=1 python3 level5_ret2csu.py

# 2B
cd 2B/exploit
AUTO=1 python3 magicheap.py
AUTO=1 python3 noteheap.py
```

## 演示视频

2A 演示视频由脚本自动生成（终端动画 + TTS 配音 + 烧录字幕）：

- 成片：`video/2A_demo.mp4`（提交时复制为 `docs/play_2A.mp4`）
- 字幕：`video/2A_demo.srt`
- 生成脚本：`scripts/build_video.py`
- 说明：`video/README.md`

```bash
python3 scripts/build_video.py
```

## 文档与图

```bash
# 重新生成 checksec 表、分析日志、终端截图
bash scripts/collect_analysis.sh
python3 scripts/make_screenshots.py

# Markdown -> PDF（Chrome headless）
python3 scripts/build_report.py
```

## 第三方题目来源

- HITCON 2015 level5（ret2csu）：<https://github.com/ctf-wiki/ctf-challenges>
- HITCON Training lab14 magic heap：<https://github.com/ctf-wiki/ctf-challenges>
- 参考：<https://ctf-wiki.org/pwn/linux/user-mode/stackoverflow/x86/medium-rop/>
- 参考：<https://ctf-wiki.org/pwn/linux/user-mode/heap/ptmalloc2/unsorted-bin-attack/>

其余靶机源码、NoteHeap、利用脚本、报告与视频脚本均为本人编写。
