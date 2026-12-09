# 讲解录音目录

请把录音放在 `voice/raw/`，按段落分文件，文件名如下（`.wav` 或 `.m4a` 都可以）：

```
voice/raw/00_intro.wav
voice/raw/01_env.wav
voice/raw/02_ret2text.wav
voice/raw/03_ret2shellcode.wav
voice/raw/04_ret2syscall.wav
voice/raw/05_ret2libc1.wav
voice/raw/06_ret2libc2.wav
voice/raw/07_ret2libc3.wav
voice/raw/08_ret2csu.wav
voice/raw/09_outro.wav
```

对应文字在 `docs/voiceover_2A.md`，时间轴在 `docs/voiceover_2A.srt`。

## 方案 B：一镜到底（你选的方式）

也可以只录一条完整音频：

```
voice/raw/full.m4a
```

读可读版稿子（任选）：

- 打印/PDF：`docs/voiceover_2A_readable.pdf`（大字，5 页）
- 屏幕大字：浏览器打开 `docs/voiceover_2A_readable.html`（深色）
- 纯文本：`docs/voiceover_2A_readable.md`

**每段之间停 2 秒**，开头/结尾各留 2 秒空白。
停顿清楚我就能按静音点切成 10 段；如果停顿不明显，我会用波形辅助切分。

## 录制建议

- 安静房间，手机/耳机麦克风即可；不要背景音乐。
- 每段开头、结尾各留 0.3–0.5 秒空白。
- 先录 `00_intro`，确认音量正常后，再录其余段落。
- 读快了/慢了都没关系，我会用 ±5% 变速和静音补齐对齐；如果某段明显超时，告诉我即可。
- 如果习惯一口气录完，也可以保存为 `voice/raw/full.m4a`，但分段录对齐更稳。

## 我会做的后期

1. 统一音量、轻度降噪、去除爆音；
2. 按视频段落起点对齐；
3. 用这份讲解稿替换当前视频中的“要点字幕”，保证声画字幕一致；
4. 输出 `video/2A_live_vo.mp4`，并更新提交包里的 `..._ex2A_play.mp4`。
