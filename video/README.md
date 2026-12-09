# 实验 2A 演示视频（自动生成）

本目录包含根据 `docs/video_script_2A.md` 生成的演示视频及其素材。

| 文件 | 说明 |
|---|---|
| `2A_demo.mp4` | 最终视频：1080p / 24fps / H.264 + AAC，含中文配音与烧录字幕 |
| `2A_demo.srt` | 字幕源文件，可单独使用或替换配音 |
| `segments/` | 分段视频（调试用，不提交） |
| `audio/` | 每段 TTS 音频（调试用，不提交） |
| `frames/` | 终端动画帧（调试用，不提交） |

## 生成方式

```bash
cd lab2a
python3 scripts/build_video.py
```

依赖：

- macOS `say`（中文语音 Tingting）；
- ffmpeg（通过 `imageio-ffmpeg` 提供，含 libass）；
- Python：Pillow。

## 说明

- 终端画面中的命令与输出来自 `2A/logs/` 中的真实运行日志，由脚本还原为终端动画；没有手工编造结果。
- 配音为 macOS 中文 TTS（Tingting），字幕由脚本按旁白文本生成。
- 如果希望换成自己的声音：按 `2A_demo.srt` 的时间轴逐段录制，替换 `audio/` 中对应 wav 后重新运行构建脚本即可。
- 视频中的 libc 基址在本环境（qemu-i386）下是确定的；真实机器上 ASLR 会变化，利用代码无需修改。
