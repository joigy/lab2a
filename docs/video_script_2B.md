# 实验 2B 演示视频脚本

> 目标时长：10～15 分钟。建议 1080p、终端字号 18～20。
> 录制前执行 `docker start exp2 exp16`，确认两个容器都在运行。
> 复现题使用 glibc 2.23（Ubuntu 16.04），自命题使用 glibc 2.31（Ubuntu 20.04 i386），视频中要明确区分。

## 0. 录制准备清单

| 项目 | 命令 / 操作 |
|---|---|
| 启动容器 | `docker start exp2 exp16` |
| 确认 glibc | `docker exec exp16 ldd --version \| head -1`、`docker exec exp2 ldd --version \| head -1` |
| 演示目录 | `cd lab2a` |
| 录屏 | QuickTime 或 OBS |

---

## 1. 开场与堆基础（约 2 分钟）

**画面**：终端。

**旁白**：

> 大家好，这是实验 2B 的演示。2B 关注 glibc ptmalloc2 的堆利用。我会先复现 CTF-wiki 的 Unsorted Bin Attack 经典题 magic heap，再演示我自己设计的一道 UAF 题 NoteHeap。

**输入**：

```bash
docker ps
docker exec exp16 ldd --version | head -1
docker exec exp2 ldd --version | head -1
python3 scripts/checksec_table.py
```

**讲解要点**：

- 2.23 没有 tcache，2.31 有 tcache；
- Unsorted Bin Attack 在 2.29 之后被检查阻断，所以复现题必须用 2.23；
- 自命题用 2.31，走 tcache poisoning + __free_hook。

---

## 2. Unsorted Bin Attack 原理（约 2 分钟）

**输入**：

```bash
sed -n '1,80p' 2B/magicheap/unsorted_demo.c
docker exec exp16 bash -lc 'cd /work/2B/magicheap && ./unsorted_demo'
```

**旁白**：

> 先用一个最小程序验证原语。申请 400 字节的 chunk p，再申请 500 字节的 guard，free(p) 后 p 进入 unsorted bin，fd 和 bk 都指向 main_arena 里的 unsorted bin 头。
> 我们模拟漏洞，把 p 的 bk 改成 target 减 0x10。下一次 malloc 时，glibc 会执行 bck->fd = unsorted_chunks，也就是把 unsorted bin 头地址写到 target。
> 注意 target 从 0x11111111 变成了 0x7fffff...，这就是 attack 的效果：往任意地址写一个大数。

**演示动作**：

- 指着输出里的 `target before` / `target after`；
- 强调 `-0x10` 是因为 fd 在 chunk 的 +0x10 处。

---

## 3. 复现题 magic heap（约 3 分钟）

**输入**：

```bash
sed -n '1,120p' 2B/magicheap/magicheap.c
python3 2B/exploit/magicheap.py
```

**旁白**：

> magic heap 是一个自己管理堆的小程序，目标是让全局变量 magic 大于 4869，然后输入菜单 4869，就会执行 cat flag。
> 漏洞在 edit：长度完全由用户输入，不检查原 chunk 大小，所以可以从 chunk0 溢出到相邻的 chunk1。
> 申请 0x20、0x80、0x20 三块，释放中间的 chunk1，它进入 unsorted bin。然后用 chunk0 溢出 0x40 字节，改写 chunk1 的 size 保持 0x91，并把 bk 改成 magic - 0x10。
> 再 create(0x80) 触发 malloc，magic 就被写成 unsorted bin 头地址。

**演示动作**：

- 运行脚本，出现 `Congrt !` 和 flag；
- 说明这里用的是 2.23 容器，因为 2.31 会检查 bck->fd 是否等于 victim。

**预期输出**：

```text
Congrt !
flag{unsorted_bin_attack}
```

---

## 4. 自命题 NoteHeap：漏洞与泄露（约 3 分钟）

**输入**：

```bash
sed -n '1,160p' 2B/noteheap/noteheap.c
python3 2B/exploit/noteheap.py
```

**旁白**：

> NoteHeap 是我自己出的题。菜单有 add、delete、show、edit。漏洞在 delete：free 之后没有把指针置空，而 show 和 edit 只检查指针非空，所以可以对已释放的 chunk 继续读写，这是 UAF。
> 利用分三步。第一步，申请一个 0x500 的 chunk，超过 tcache 上限 0x410，释放后进入 unsorted bin；再用 show 读出 fd，泄露 libc 基址。偏移 0x1eb778 是我在目标 libc 上标定出来的。
> 第二步，释放两个 0x20 的 chunk，用 UAF 的 edit 改最后释放的那个头节点的 fd，指向 __free_hook；然后连续两次 add，第二次就会返回 __free_hook，把 system 写进去。
> 第三步，申请一块内容为 /bin/sh 的 chunk 并 delete，free 会调用 __free_hook，也就是 system("/bin/sh")。

**演示动作**：

- 运行脚本，指着 `leak fd`、`libc base`、`tcache head poisoned`、`__free_hook = system`；
- 出现 shell 后执行 `id`、`cat flag`；
- 说明为什么改头节点而不是尾节点：tcache 的 counts 减到 0 后就不会再取。

---

## 5. 题目设计说明（约 2 分钟）

**画面**：可以切到报告 2B 的第 4 章，或者直接讲。

**旁白**：

> 这道题的考察点有四个：第一，发现 delete 未置空导致的 UAF；第二，知道 tcache 上限，选择 0x500 的 chunk 进入 unsorted bin；第三，理解 tcache 的 LIFO 和 counts，正确选择头节点做 poisoning；第四，知道 __free_hook 的触发时机和参数。
> 非预期解法方面，double free 在 2.31 会被 tcache 的 key 检查和链表扫描检测到，所以预期解法不需要 double free，只用一次 free 加 UAF 写。
> 防御建议是把 delete 后的指针置空，或者在 show/edit 里增加已释放状态检查。

---

## 6. 收尾（约 30 秒）

**旁白**：

> 实验 2B 演示到这里。复现题展示了 unsorted bin 的核心机制，自命题把 UAF、tcache poisoning 和 __free_hook 串成了一条完整的利用链。代码、日志和报告都在 GitHub 仓库 joigy/lab2a，谢谢观看。

---

## 附：时间不够时的精简方案

如果希望控制在 8 分钟内，可以：

1. 跳过第 2 节的原理验证，直接讲 magic heap；
2. NoteHeap 只演示最终 exp，不逐行讲源码；
3. 保留第 4 节的三步讲解，这是评分最关心的部分。
