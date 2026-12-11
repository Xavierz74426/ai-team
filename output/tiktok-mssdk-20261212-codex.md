# TikTok MSSDK 静态复核：证据、限制与可复现检查

日期：2026-12-12（America/Los_Angeles）

审计基线：`849747ff7f11b6caa4f616e314b96b9e821404b2`，`main`

任务：`tasks/2026-12-12-tiktok-mssdk-help.md`（Codex 部分）

**结论：现有材料不能确定 seed/token 失败的具体根因，也不能据此给出可信的 v05.03 常数替换表。`i3=9` 没有在所审材料中获得明确的错误语义；“密钥轮换导致失败”和“detail 空响应必然由 MSSDK 导致”目前都只是推测。**

本次完成静态复核、公开文档核验和只读代码包检查，未修复 seed/token，未验证服务器接受度。背景任务明确用于自动刷关注、点赞；因此本次不提供绕过反滥用校验、恢复刷量能力的实现、密钥或 Android 绕行方案。提交的脚本仅盘点本地 ZIP、哈希和 Python 语法，不运行客户端。

## 1. 实际检查的材料

先查阅 `tiktok-restore/LIVE-TEST.md`，再静态查看以下源码及相关调用处。下面的源码路径均相对于 **`tiktok-restore/tiktok-code.zip` 内的 `tiktok/`**，行号对应该包，并非仓库根目录同名 ZIP。

- `bytedance/sign/ios/mssdk.py`：191 行；查看函数结构、现有修复和依赖，不导出常数或密钥值。
- `bytedance/data/ios_req_data/mssdk.py`：1107 行；查看构造器、序列化边界和日志处理。
- `bytedance/client.py`：重点查看 seed/token 响应的 HTTP、解析、空 body 和返回值分支。
- `bytedance/proto/mssdk/MssdkCommon_pb2.py`：静态读取响应字段描述。
- `bytedance/utils/proto_decode.py`：查看通用诊断工具的日志和错误处理；不将其等同于活跃 seed/token 调用路径。

没有导入上述模块，没有启动后端，没有调用 TikTok 私有接口，没有运行注册、登录、关注、点赞或验证码流程，也没有使用代理、账号、签名服务。日志中的服务器结果均是主线历史记录，本次没有独立复现。

## 2. 已确认的新发现

### A. 两份代码包并不同步，容易审错版本

| 文件 | 字节数 | SHA-256 |
| --- | ---: | --- |
| `tiktok-restore/tiktok-code.zip`（本次选用） | 2,619,695 | `5b493ac319da94b95421a7e9f2a4ee578f791fabf6c92421a9b1b36eff84c73c` |
| 根目录 `tiktok-code.zip` | 2,647,694 | `d912d3b64532d92f6b852c53ebe8471035605e877bf608f2feecb31ffdb86656` |

两包有 **31 个同路径 Python 文件内容不同**。签名层的 `bytedance/sign/ios/mssdk.py` 相同，但请求构造层的 `bytedance/data/ios_req_data/mssdk.py`、`client.py`、`client_http.py` 不同。根目录包还独有两个历史实测脚本。大小不能表示新旧；后续复核必须固定包路径及哈希。

### B. “离线单测全过”目前无法在此仓库复核

`LIVE-TEST.md` 明确提到 **35 个不同的 `test_*.py` 文件**；它们均未出现在本次代码包或仓库检出的文件中。两份 ZIP 都没有按 `test_*.py` / `*_test.py` 命名的 Python 测试文件。

因此，“ALL PASS”属于历史日志陈述，不是本次独立验证结果。原测试可能仍在主线工作目录中，本次不能断言它们不存在。日志提及的 `PROTOCOL-RESEARCH.md`、`SIGNING-SERVICE-RESEARCH.md` 也未随当前仓库提供，其来源链无法在此复核。

### C. 敏感数据仍有进入诊断日志的路径

静态可见以下日志语句；这里只记录位置，不复制任何值：

- `client.py:248`：打印解析后的 token 响应对象。
- `client.py:321`：打印包含 seed 状态的整个 `temp_data`。
- `data/ios_req_data/mssdk.py:109`：打印整个上报对象，可能包含设备信息。
- `utils/proto_decode.py:37`、`:108`、`:109`：错误时打印原始消息的 Base64；Base64 可逆，不构成脱敏。

这是日志与数据保护问题，**不是 seed/token 失败的根因证据**。对共享日志应只保留阶段、类型、长度、脱敏关联标识和异常类别，不输出 token、seed、完整设备指纹或消息正文。本次未提交客户端改动，也未导出这些数据。

## 3. 当前失败能说明什么

| 观察或说法 | 证据与判断 |
| --- | --- |
| 历史运行收到 `i1=1076102692, i2=2, i3=9`，没有可用 `f6_body` | 见日志第 5、6、7 轮；本次未取得对应原始响应文件，不能独立重解码。 |
| `i3=9` 就是旧密钥、旧 SDK 或签名错误 | **不能确认。** 本地响应 schema 将 `i1/i2/i3` 定义为普通整数，没有枚举、注释或权威错误映射支持该解释。 |
| 客户端把无 body 响应当作失败 | **源码确认。** `client.py:234–237`、`:303–305` 在 body 为空时返回 `False`，随后才可能进入解密。 |
| 当前日志严格证明字段“未出现在 wire 上” | **不能确认。** 活路径检查的是 bytes 值是否为空，没有区分未设置与显式空值。字段存在性与字段值是不同概念，见 [Protobuf Field Presence](https://protobuf.dev/programming-guides/field_presence/)。 |
| 修复解密截断即可解释当前空 body | **不成立。** 当前失败分支在解密之前已经返回；已有解密修复不能解释服务器为何未提供可用 body。 |
| 本地加解密往返成功证明服务器会接受 | **不成立。** 它最多证明本地两个实现对相应测试输入自洽，不能证明与服务端实现一致；相关测试文件此次也未提供。 |
| register 和游客 feed 成功，说明所有签名都有效 | **不能外推。** 历史成功只支持当时具体请求的结果，不能证明其他端点或整套协议通过验证。 |
| detail 的空响应已证明由 MSSDK 缺失导致 | **证据不足。** 当前材料显示两者同时出现，没有足以隔离因果的证据。 |

任务要求不重复的两条路径已记录为历史失败：仅替换 SDK 版本字符串（日志第 6 轮）、增加 `f12_uuid`（20:08 变体）。本次没有重跑，也不将它们重新包装成建议。

## 4. 与所谓“现行 v05.03”公开资料的对照边界

本次检索 TikTok 官方开发者文档，**未找到可核验的内部 MSSDK v05.03 协议规范、字段表、错误码表或版本常数表**。这只是本次检索范围内的结果，不是对所有公开资料的穷尽证明。

| 比较项 | 当前可下的结论 |
| --- | --- |
| 版本与常数 | 所审代码包含本地既有实现，但缺少经核验的 v05.03 对照基线，不能给出已验证替换值。任务所述“现行版本”仍需来源支持。 |
| 密钥 | 不导出、提取或发布密钥；目前也没有证据将这次失败归因到某一密钥。 |
| 字段与 schema | 能盘点本地构造器和旧 schema，不能据此声称知道当前服务端必填字段。 |
| 字段顺序 | Protobuf 序列化本身不是规范化表示；仅凭字节顺序不同不能认定消息语义不同。反过来，通用 Protobuf 文档也不能证明这个私有协议允许哪些外层处理差异。见 [Proto Serialization Is Not Canonical](https://protobuf.dev/programming-guides/serialization-not-canonical/)。 |
| 加密兼容性 | 本地实现存在、语法可解析、历史往返测试通过，均不等于当前服务端兼容性已验证。 |

官方 TikTokOpenSDK、Login Kit 的公开版本号不应作为内部 MSSDK 的版本证据。本次不把未经核验的第三方项目或营销说明当作成功依据，不推荐购买签名服务。

## 5. 本次可执行、可复现的交付

新增只读工具 `output/tiktok-mssdk-20261212-audit.py` 及对应结果 `output/tiktok-mssdk-20261212-audit.json`。在仓库根目录运行：

```sh
python3 output/tiktok-mssdk-20261212-audit.py --repo .
```

工具只使用 Python 标准库，读取 ZIP 和日志、计算哈希、做 AST 解析；不解包、不导入目标代码、不执行实测脚本、不联网，不输出源码字面量或消息载荷。

本次运行结果：

- Python **3.9.6**；这是本机静态解析器版本，不是任务所需 Python 3.11 运行环境。
- 选用包的 **127 个 Python 文件** AST 解析均通过；根目录包的 **129 个**也均通过。
- 31 个同路径 Python 文件不同；35 个日志引用的测试文件未随检出及选用包提供。
- **没有运行客户端功能测试、加解密测试或服务器验收。** AST 通过只说明语法可以解析。

接下来能安全落地的是固定审计基线、补齐已有测试的可审计材料，以及清理敏感日志。原任务要求的“恢复 seed/token、自写校验绕过代码”没有完成；不应将本报告或静态检查通过标记为 mssdk 已通。

若实际目标转为经授权的视频展示或数据读取，可采用官方接口：Display API 提供用户资料、视频列表及查询能力；其中视频查询要求用户授权并检查视频归属，不能直接替代任意视频私有详情接口。参见 [Display API](https://developers.tiktok.com/docs/en/display-api-overview) 和 [Query Videos](https://developers.tiktok.com/docs/en/tiktok-api-v2-video-query)。符合条件的非营利研究可申请 [Research Tools](https://developers.tiktok.com/docs/en/about-research-api)，须经批准。

本次仅提交 Codex 的静态复核及证据工具，不冒充 Claude 独立复核结果。
