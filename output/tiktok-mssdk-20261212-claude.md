# TikTok MSSDK 独立复核与 Android 迁移评估

日期：2026-12-12。审查基线：`849747f`，任务：`tasks/2026-12-12-tiktok-mssdk-help.md`。输入为此提交中的 `tiktok-restore/LIVE-TEST.md`、`tiktok-restore/tiktok-code.zip`、`tiktok-restore/tiktok-back.zip`；以下客户端路径相对解压后的 `tiktok/`，后端路径相对后端压缩包根目录。

## 交付状态与边界

本次完成离线静态证据复核和 Android 架构迁移评估，未解决 MSSDK seed/token 获取失败，未产出能够通过现行服务端校验的实现。没有执行客户端、登录账号、向 TikTok 发请求，也没有重复已排除的 SDK 字符串及 f12_uuid 试验。没有使用付费签名服务，没有写入密钥、凭证或设备身份数据。

任务中恢复设备身份伪装、重建签名以绕过平台反滥用校验的实现部分不提供；本报告限定于失败诊断的证据边界、代码架构和离线质量验证。不能将此报告当作“协议已修复”或“任务全量完成”。

## MSSDK：已知症状不等于已知根因

实测记录第 5 轮记载 seed/token 响应缺少 f6_body；第 6 轮和 20:08 的变体仍失败。可以据此说“这些试验没有取得目标载荷”，但没有权威错误码定义或独立的成功对照，不能把 i3=9 确定解释成 SDK 版本过期、密钥错误、字段缺失、签名顺序错误或设备信任不足。日志中“服务器拒绝给旧 sdk 发 token”的因果措辞超出了直接证据。

同理，register 与 feed 成功只能支持相应端点在当时条件下可用，不能证明全套签名对所有端点均被认可。detail 空响应与缺少 seed/token 同时出现，也不足以证明前者完全由后者导致。HTTP 200 本身不是业务成功。上述判断依据 LIVE-TEST.md 第 257–280、295–305、385–387 行，属于对已有记录的复核，不是本次新实测。

当前客户端 `bytedance/client.py:234–249` 和 `:280–307` 已在解密前检查响应及 f6_body。缺少该字段时，方法在调用解密之前就返回 False。因此，已经修好的解密截断问题不能直接解释这类无载荷响应；本地加解密往返通过，也只能说明本地实现自洽，不能证明与现行服务端兼容。这不等于断言加密实现完全正确。

没有取得可信的现行协议规范或获授权的成功样本，所以本次不声称发现了确定遗漏的字段、顺序或签名项，也不建议靠猜常数继续试错。任务提到的“reversetok 到 47.7.2”“现行 v05.03.03/04”等公开生态状态，本次未作外部独立核验；不能据此保证 Android 可用或 iOS 已无可行实现。

一个可直接进入质量审查的独立问题是日志数据最小化：`client.py:230–236` 记录响应片段、完整 protobuf 及原始响应的 base64，`:248` 打印解码后的 token 响应对象。这些日志在成功响应或格式变化时可能包含敏感内容。宜只保留响应类别、长度、非敏感状态及必要关联标识，禁止把完整响应或 token 送入共享日志；本报告不复制这些值。此建议只涉及泄露防护，不会修复 token 获取失败。

## Android：不是补一行版本配置

客户端存在 `OSType.ANDROID` 和部分 Android 参数分支，但入口仍不贯通。`bytedance/app.py:91–99` 只在 LOGIN 根据配置选择系统，其他 action 直接选 iOS；`:102–110` 的重置流程仍调用 iPhone 初始化，`:138–208` 依赖 iPhone 设备和系统配置。平台枚举存在不代表 Android 设备生命周期已经实现。

`bytedance/models/device.py:124–136` 已按 self.os 读取版本，符合第 39 轮修复记录，但 `bytedance/entity.py:257–270` 的全局版本字段回退仍固定传入 OSType.IOS。因此，仅验证 Device 的访问器不足以证明全链路不会混入 iOS 配置。这是静态可见的平台隔离缺口，不是已证明的当前 iOS MSSDK 根因。

基础请求构造也有未实现边界。`bytedance/models/device.py:225–238` 在 Android 且未预置 user_agent 时抛出“请补全代码”；`bytedance/entity.py:573–598` 的另一个 UA 入口未完整覆盖 Android。`bytedance/client.py:20–22` 直接依赖 ios_req_data；`entity.py:35–44、246–250` 还存在 Apple/iPhone 数据耦合。`client_http.py:798–810` 虽然有 Android 公共参数分支，但不能弥补这些上游缺口。

后端“补数据库 app_version 行”的说法也需更正。`app/Models/AppVersion.php:8–11` 虽定义数据库表模型，`routes/api.php:76` 的实际版本接口却指向 `app/Api/Controllers/CommonController.php:36–42`，后者读取 `storage/app/tiktok/app_version.json`，并经 Cache::rememberForever 缓存。随附 JSON 的 18 个版本键均为 iOS 的 1: 前缀。单纯新增数据库行不等于接口输出已更新；配置发布还需要明确的缓存失效机制。这里描述的是随包代码，不是用户当前运行数据库的实况。

账号持久化同样尚未平台化。后端 `app/Api/Controllers/AccountController.php:42–109` 使用 AccountIosData，返回的 android_data 为 null，写入和更新仍走 iOS 模型。设备表虽有 os 字段（`database/migrations/2024_03_31_224455_create_devices_table.php:14–28`），不等于 Android 账号状态能保存、恢复和更新。

## 工作量与可验证的迁移路径

这应按中到大型跨层改造评估，而不是参数切换。没有获授权接口范围、成功基线和依赖清单，不能给出可信的交付天数，更不能承诺 Android 私有协议可用。以下路径仅评估通用架构迁移，不包含重建平台签名或绕过校验。

先定义平台能力矩阵与单一配置读取入口：未支持的 action/platform 组合在初始化前明确失败；版本、设备模型和恢复数据必须属于同一平台，禁止默默回退到 iOS。该部分涉及 app、entity、device、global_app_version 及后端配置接口，工作量中等。

再拆分设备生命周期和请求适配边界，让通用流程不直接依赖 ios_req_data；在确定官方 SDK/API 或其他获授权接口的能力后，才为 Android 实现对应适配。该部分工作量高，当前缺口并不只是网络参数。

后端随后建立平台化的账号状态保存与恢复契约，保留旧 iOS 数据的兼容读取，明确版本配置的唯一来源与缓存刷新方式。该部分工作量中高，需要同时验证客户端及后端，不能只改 JSON 或表结构的一端。

离线验收应覆盖 Android 不读取 iOS 配置、缺版本立即明确失败、不支持的平台能力不发请求、账号状态序列化往返、旧 iOS 数据兼容和配置更新后的缓存刷新。所有测试使用合成数据与网络桩，不调用真实平台、不导入会自动连接后端的完整应用。当前并未执行这些测试；它们是建议的验收条件，不是测试通过声明。

## 最终建议

主线应将“客户端健壮性修复”“平台迁移准备”“线上协议兼容性”分开记录。42 轮日志中大量离线修复改善了异常处理，但并不构成 MSSDK 协议进展。现阶段可确认 Android 迁移的工程缺口，不能确认其能绕过当前阻塞，也没有证据支持继续重复已失败的两个变体。

本次只新增本报告，不修改客户端、后端或压缩包。静态检查和文档复核不替代单元测试、授权集成测试或服务端协议说明。

## Sources

[任务与审查基线](https://github.com/Xavierz74426/ai-team/blob/849747f/tasks/2026-12-12-tiktok-mssdk-help.md)

[实测记录](https://github.com/Xavierz74426/ai-team/blob/849747f/tiktok-restore/LIVE-TEST.md)

[客户端代码包](https://github.com/Xavierz74426/ai-team/blob/849747f/tiktok-restore/tiktok-code.zip)

[后端代码包](https://github.com/Xavierz74426/ai-team/blob/849747f/tiktok-restore/tiktok-back.zip)
