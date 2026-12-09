# 软件与系统安全 实验 2A

中国科学院大学《软件与系统安全》实验 2A 的完整代码、日志、报告与演示视频。

- 姓名：潘政跃
- 学号：292628015059014
- 报告：`docs/report_2A.pdf`
- 视频：`video/2A_demo.mp4`（提交包中为 `..._ex2A_play.mp4`）
- 视频脚本：`docs/video_script_2A.md`

## 实验内容

### 课堂案例：栈溢出与 ROP（Linux / IA-32）

| 目录 | 内容 |
|---|---|
| `2A/src/ret2text` | 覆盖返回地址跳转到 `system("/bin/sh")` |
| `2A/src/ret2shellcode` | 向 rwx 缓冲区写入 shellcode 并跳转 |
| `2A/src/ret2syscall` | ROP 布置寄存器，`int 0x80` 发起 execve |
| `2A/src/ret2libc1` | 构造 `system("/bin/sh")` 的 cdecl 栈帧 |
| `2A/src/ret2libc2` | `gets` 写入 `"/bin/sh"` 后再调用 `system` |
| `2A/src/ret2libc3` | 泄露 libc 基址后二次劫持 |

### 扩展题（作业要求：CTF-wiki 中级 ROP）

| 目录 | 内容 |
|---|---|
| `2A/medium-rop/hitcon-level5` | HITCON 2015 level5：ret2csu |
| `2A/exploit` | 以上题目的 pwntools 利用脚本 |
| `2A/logs` | 真实运行日志（报告截图来源） |
| `2A/gadgets.txt` | ret2syscall 的 gadget 搜索结果 |

## 环境

- Ubuntu 20.04 i386，glibc 2.31，gcc 9.4.0
- 扩展题 level5 为 64 位程序，使用 Ubuntu 20.04 amd64 容器
- 宿主为 Apple Silicon macOS，通过 Docker `linux/386`、`linux/amd64` 运行

```bash
docker run -d --name exp2  --platform linux/386 \
  -v "$PWD:/work" i386/ubuntu:20.04 sleep infinity
docker run -d --name exp64 --platform linux/amd64 \
  -v "$PWD:/work" ubuntu:20.04 sleep infinity
```

## 复现

```bash
# 编译 2A 六个靶机
docker exec exp2 bash -lc 'cd /work/2A/src && make'

# 运行利用（AUTO=1 自动执行 id 并打印结果；不加则进入交互）
cd 2A/exploit
AUTO=1 python3 ret2text.py
AUTO=1 python3 ret2libc3.py
AUTO=1 python3 level5_ret2csu.py
```

## 演示视频

本仓库提供三版 2A 演示视频：

- **真人讲解版（提交用）**：`video/2A_live_vo.mp4`
  - 2 分 13 秒，1920×1080，真实终端录屏 + 本人讲解 + 字幕
  - 配音稿：`docs/voiceover_2A_readable.pdf`
  - 后期脚本：`scripts/build_vo_video.py`
- **无配音录屏版**：`video/2A_live.mp4`
  - 2 分 04 秒，终端实拍 + 字幕
  - 录制脚本：`video/live_demo.sh`，后期：`scripts/build_live_video.py`
- **合成动画版（备选）**：`video/2A_demo.mp4`
  - 4 分 50 秒，终端动画 + TTS 配音 + 字幕
  - 生成脚本：`scripts/build_video.py`、`scripts/make_srt.py`

提交时把 `video/2A_live_vo.mp4` 复制为 `docs/play_2A.mp4`，再运行 `scripts/package.sh`。

```bash
# 真人配音版：需要 voice/work/chunks 下的分段音频
python3 scripts/build_vo_video.py

# 无配音录屏后期
python3 scripts/build_live_video.py

# 合成动画版
python3 scripts/build_video.py
python3 scripts/make_srt.py --burn
```

## 文档与图

```bash
# 重新生成 checksec 表、分析日志、终端截图
bash scripts/collect_analysis.sh
python3 scripts/make_screenshots.py

# Markdown -> PDF（Chrome headless）
python3 scripts/build_report.py
```

## 提交包

```bash
bash scripts/package.sh
```

生成 `submit/潘政跃_292628015059014_EX2A.zip`，包含源码、报告与视频。

## 第三方题目来源

- HITCON 2015 level5（ret2csu）：<https://github.com/ctf-wiki/ctf-challenges>
- 参考：<https://ctf-wiki.org/pwn/linux/user-mode/stackoverflow/x86/medium-rop/>

其余靶机源码、利用脚本、报告与视频脚本均为本人编写。
