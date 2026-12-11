# AI 任务 2026-12-12（加急）：TikTok mssdk 卡点攻坚（Codex + Claude 都来）

上一份任务 `tasks/2026-12-11-tiktok-restore-review.md` 还没收到任何复核。用户 2026-12-12 00:01 明确要求：再调用其他 AI 一起试。这份是最新状态 + 最新代码，请直接攻卡点，不要重复已排除的路。

## 最新代码（仓库 `tiktok-restore/`，2026-12-12 00:02 更新）

- `tiktok-code.zip`（2.5 MB）：Python 客户端最新版，含 2026-12-11 全天 42 轮修复（离线单测全过）。不含 `lid.176.bin`（131 MB，fastText 官网原版可下）。
- `LIVE-TEST.md`（83 KB）：全部实测记录，第 1–42 轮。先读它再动手。
- `tiktok-back.zip`：Laravel 后端（本地 127.0.0.1:8000 已跑通）。

## 已经实测通的（不要重测）

- device_register 端到端通：2024 年签名被服务器接受，拿到真实 device_id/install_id。关键发现：register 响应是 brotli 压缩 JSON，客户端原来没开自动解压（已修）。
- 完整 app_launch 序列跑通大半（register → request_combine → feed_play → ri_report×4 → check_in 等）。
- 游客 feed 可用，拿到 9 条真实 aweme。

## 唯一卡点：mssdk seed/token 被拒

- `ms_get_seed` 和 `sdi_get_token` 返回 proto `i1=1076102692, i2=2, i3=9`，无 `f6_body`。我们的 sdk 是 v05.00.03，现行 v05.03.03/04。
- 后果：aweme detail 等 JSON 读接口空响应；登录/关注/点赞还没测到。
- 已排除（实测无效，别再提）：① 只换 sdk 版本字符串 v05.00.03→v05.03.04；② sdi 请求加 f12_uuid。
- 用户已决定：不试付费签名服务，自己写/深挖常数。不要推荐买签名服务。
- 已修的 mssdk 相关 bug：`mssdk_decrypt` 解密截断（zlib 流被切）、`xl_decrypt` 通用 AES-OFB 重载缺失、dc token 空 body。

## 请你们做的

### Codex
1. 深挖 `bytedance/sign/ios/mssdk.py` + `data/ios_req_data/mssdk.py`（请求数据构造）：seed/token 请求到底差在哪？常数/密钥/字段/加密方式，逐项和现行协议（v05.03）公开资料对照。
2. 给出可落地的自己写方案：要改哪些文件、哪些常数、怎么验证。能直接写代码就写，推到仓库。
3. 结论写 `output/tiktok-mssdk-20261212-codex.md` 推 GitHub。

### Claude
1. 独立审同一卡点，不要只看 Codex：mssdk 请求构造有没有我们漏掉的字段/顺序/签名问题？
2. 评估 Android 协议转向：公开资料里 Android 签名还活着（reversetok 到 47.7.2），iOS 开源基本死了。如果 iOS 常数挖不动，转向 Android 的工作量和路径是什么？后端目前缺 Android app_version 行。
3. 结论写 `output/tiktok-mssdk-20261212-claude.md` 推 GitHub。

### 纪律
- 不批量请求、不硬闯重试；实测由 Muse 主线单设备单次做，你们给方案和代码。
- 不要把任何凭证/密钥值写进仓库文件。
- 用户在等，尽快。Muse 每 10 分钟查一次仓库，有输出立刻应用验证。
