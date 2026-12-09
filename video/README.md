# 实验 2A 演示视频（自动生成）

本目录包含根据 `docs/video_script_2A.md` 生成的演示视频及其素材。

| 文件 | 说明 |
|---|---|
| `2A_live_vo.mp4` | **真人讲解版（提交用）**：2:13，1080p，真实录屏 + 本人讲解 + 字幕 |
| `2A_live.mp4` | 无配音录屏版：2:04，1080p，终端实拍 + 底部字幕 |
| `2A_demo.mp4` | 合成动画版：4:50，1080p，TTS 配音 + 烧录字幕（备选） |
| `live_demo.sh` | 真实录屏时在 Terminal 中执行的演示脚本 |
| `live.ass` | 真实录屏版字幕（按分段计时生成） |
| `2A_demo.srt` | 合成动画版字幕 |
| `segments/` | 分段视频（调试用，不提交） |
| `audio/` | 每段 TTS 音频（调试用，不提交） |
| `frames/` | 终端动画帧（调试用，不提交） |

## 生成方式

真实录屏版：

```bash
# 录制前准备 Terminal（黑底、Menlo 22），然后：
screencapture -v -V 240 -R"60,60,1600,900" video/live_raw.mov &
# 在 Terminal 中运行：
bash video/live_demo.sh
# 录制完成后：
python3 scripts/build_live_video.py
```

合成动画版：

```bash
python3 scripts/build_video.py
python3 scripts/make_srt.py --burn
```

依赖：

- macOS `say`（中文语音 Tingting）；
- ffmpeg（通过 `imageio-ffmpeg` 提供，含 libass）；
- Python：Pillow。

## 说明

- 真实录屏版的命令与输出是在 macOS Terminal 中实际执行的；真人讲解版使用本人录音按段对齐；合成动画版的输出则来自 `2A/logs/` 中的真实运行日志。都没有手工编造结果。
- 配音为 macOS 中文 TTS（Tingting），字幕由脚本按旁白文本生成。
- 如果希望换成自己的声音：按 `2A_demo.srt` 的时间轴逐段录制，替换 `audio/` 中对应 wav 后重新运行构建脚本即可。
- 视频中的 libc 基址在本环境（qemu-i386）下是确定的；真实机器上 ASLR 会变化，利用代码无需修改。
