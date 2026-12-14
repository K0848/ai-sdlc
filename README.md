**简体中文** · [English](README.en.md)

# AI SDLC

### 从 Vibe Coding 到可持续的软件工程

**第一版跑起来了。两周后，换一个对话，Codex 还知道第二版该从哪里接手吗？**

AI SDLC 是为独立开发者设计的 Codex Skill。你决定产品值得做什么、哪些风险可以接受。主对话拆分研发任务，协调多个 Agent 实现和返修，把需求、架构决策和验收证据留在项目里。下一次接手，可以查到上次做了什么、哪些结果仍然有效、还有什么不能动。

[立即试用](#try) · [安装](#install) · [系统架构](docs/ARCHITECTURE.md) · [技术规格](docs/SPEC.md) · [验证报告](docs/VALIDATION.md)

![个人开发者决定目标与取舍，通过 AI SDLC 组织产品思考、架构设计和工程研发，协同多个 Agent 交付可验证、可维护的软件](docs/assets/concept-zh.svg)

## 8 个测试分支都过了，独立审查又找到了 2 个缺陷

做 AI SDLC 时，我们用它自己的工作流验证了一次中断恢复。最初的测试全部通过，直到另一名 Agent 换了两种输入。

- **两边都缺请求号，会怎样？** 两个空值相等，旧实现就可能把一条无效回执当成成功。
- **同一笔订单有两次请求呢？** 旧实现假设只有一条写入意图，遇到第二条就无法接手。

缺陷交回原执行者修复。独立审查者重新核对，扩展后的 **18 个离线模拟分支全部通过**。[查看实验范围与限制](docs/VALIDATION.md)

这也是这个项目的出发点。一个人做产品时，最容易缺的往往是那个会追问「还有什么情况能让它出错？」的同事。

<a id="try"></a>
## 用一个小任务试试

在克隆下来的仓库里，把这段话发给 Codex。第一次可以直接读文件，无需安装。

```text
请读取 skills/ai-sdlc/SKILL.md，按需使用对应参考。
只读验收 examples/orders 的订单列表。选择“已支付”，翻到第二页再返回。
检查筛选条件、实际订单和总数是否一致。给出观察结果，没跑过的部分标为未验证。
```

打开本地的 [订单样例](examples/orders/index.html) 可以亲自核对。第一页有 01、03，第二页只有 05，总数始终是 3。仓库提供修复后的版本。[如何换一组数据检验它](docs/VALIDATION.md)

已经安装？试着从一个还没想清楚的需求开始。

```text
$ai-sdlc 我想给导出任务加一个“AI 批量重试”按钮。
上周 8 次咨询里，6 次是下载链接过期，2 次是任务还在运行。
先判断这个功能值不值得做，列出反例和最小验证方案，先别写代码。
```

## 你决定方向，Agent 怎样把工作接下去？

![AI SDLC 协作架构：个人开发者决定目标，主 Agent 协调模块研发和独立审查，按验收结果返修](docs/assets/workflow-zh.svg)

| 关键时刻 | 你负责 | AI SDLC 组织的工作 |
|---|---|---|
| 想法还很模糊 | 说明用户和问题 | 找证据、提出反例，必要时建议缩小范围或暂缓 |
| 要选技术方案 | 权衡体验、成本和风险 | 对比方案，验证可能推翻设计的关键依赖 |
| 开始研发 | 确认范围和授权 | 按业务链路拆任务，明确接口和文件归属，先打通最小链路 |
| 测试失败 | 在产品承诺或权限要改变时做决定 | 根据新证据定位、修复、回归，优先把缺陷交回原执行者 |
| 换个对话继续 | 打开项目，主动发起接续 | 对照计划、代码和运行记录，保留有效成果，查清未决操作 |

普通工程判断由 Agent 自主处理。重要技术取舍集中讨论。改变产品承诺、扩大权限、重大支出或不可逆操作需要你明确确认。创建独立对话和追加任务也要满足宿主的授权要求。

### 一次真实的多 Agent 返修

在订单演练中，我们故意让查询模块先交出一个翻页缺陷，观察主对话会怎样处理。页面模块同时开发。

| 从首次派发算起 | 发生了什么 |
|---|---|
| 0–1 秒 | A 负责查询，B 负责页面，两边先约定筛选和总数的含义 |
| 24 秒 | A 交付第一版。主对话复现错误，发现第二页混入未支付订单 |
| 38 秒 | 主对话把复现输入交回 A 的原对话，B 继续开发 |
| 76–90 秒 | A 返修完成，随后 B 交付。主对话再从浏览器核对集成结果 |

这是一次受控任务的事件顺序，不代表普遍交付速度。[查看执行、验收和恢复的双循环](docs/ARCHITECTURE.md)

## 到了第二版，项目里还剩下什么？

完整研发有五个阶段。参考材料按需读取，每个阶段都必须留下可复核的成果。已有等价文档直接更新。普通小修可以从复现问题开始，不要求重新立项。

| 阶段 | 必交成果 | 下一次接手能查到什么 |
|---|---|---|
| S1 产品探索 | 探索记录 | 需求证据、替代方案、什么情况应当放弃 |
| S2 产品定义 | PRD | 正常行为、失败体验、禁止结果、验收编号 |
| S3 研发评审 | **独立架构文档、技术规格、验收基线、实施计划** | 谁负责什么，接口如何协作，拿什么验证 |
| S4 自主研发 | 工程产物、验证入口、实现记录 | 改了哪个版本，跑过哪些检查，哪里还受阻 |
| S5 验收与复盘 | 可用版本、逐项验收结果、交付记录 | 哪些承诺已兑现，哪些不能外推，出错如何恢复 |

[完整交付规范与订单示例](docs/SPEC.md) · [产品判断](ai-guides/ai-pm-distillation.md) · [Agent 设计](ai-guides/agent-product-core-thinking.md) · [架构取舍](ai-guides/architect-distillation.md) · [工程规范](ai-guides/engineering-rules.md) · [研发分工](ai-guides/engineering-collaboration.md)

## 新对话接手时，交接记录写错了

在另一次离线模拟中，旧摘要写着“尚未提交”，服务记录却显示请求已发出，只是响应丢失。新对话拿到了工程位置和操作边界，没有收到订单状态或修复步骤。它查了原请求，没有再提交一次。

| 接手前 · 结果待确认 | 接手后 · 收到重复通知 |
|:---:|:---:|
| ![订单写入一次，查询一次，未履约](docs/evidence/pending.png) | ![再查确认成功，写入和履约仍各一次](docs/evidence/confirmed.png) |
| 写入 1 次 · 履约 0 次 · 余 2 次查询 | 写入 1 次 · 履约 1 次 · 余 1 次查询 |

截图来自离线 Chrome 与本地模拟服务。验证了新对话接手和顺序执行下的重复通知处理。未验证真实支付、并发锁或退出 Codex 后重新启动的完整流程。

## 装上 Skill 一定更快吗？

**现有试验还不能这么说。** 在 v0.1 的六次历史测量中，三组都通过了同一订单修复题的四个浏览器场景。候选版修复这道题用时最短，接手判断却比原生慢。每组每题只跑一次，首次缓存命中也不同。

当前 **v0.2** 增加了阶段必交物与验收条件。我们走查了文档缺失、接口冲突、过期证据等反例。历史测量不能当成 v0.2 的提速证明。

[查阅验证报告](docs/VALIDATION.md) · [下载六次测量数据](docs/evidence/measurements.csv)

<a id="install"></a>
## 安装与调用

在支持从用户配置目录 `skills/` 加载技能的 Codex 环境中，默认只安装 [`ai-sdlc`](skills/ai-sdlc/SKILL.md)。以下命令需要 Git，遇到同名安装会停止。

<details>
<summary>Windows · PowerShell</summary>

```powershell
git clone https://github.com/K0848/ai-sdlc.git
if ($LASTEXITCODE -ne 0) { throw '克隆失败，请先检查目标目录' }
Set-Location ai-sdlc
$root = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$dest = Join-Path $root 'skills/ai-sdlc'
if (Test-Path -LiteralPath $dest) { throw "已存在 $dest，请先比较版本" }
New-Item -ItemType Directory -Path (Split-Path $dest) -Force | Out-Null
Copy-Item -LiteralPath './skills/ai-sdlc' -Destination $dest -Recurse -ErrorAction Stop
```

</details>

<details>
<summary>macOS / Linux · Shell</summary>

```sh
git clone https://github.com/K0848/ai-sdlc.git && cd ai-sdlc && (
  dest="${CODEX_HOME:-$HOME/.codex}/skills/ai-sdlc"
  mkdir -p "$(dirname "$dest")" && mkdir "$dest" && cp -R skills/ai-sdlc/. "$dest/"
)
```

</details>

在目标工程显式调用 `$ai-sdlc`。若客户端未找到入口，可以让 Agent 直接读取克隆目录中的 `skills/ai-sdlc/SKILL.md`。安装不会自动选择模型、修改全局规则或启动后台服务。

<details>
<summary>长期项目记录、数据权限与旧版兼容</summary>

长期任务可另行复制 [`planning-with-files-zh`](skills/planning-with-files-zh/SKILL.md) 整个目录到同一 `skills/` 下，保留脚本和模板。主对话维护项目 `.claude/` 中的计划与当前进展。请将私人台账排除在公开提交之外。

规划辅助脚本需要对应的 Python、PowerShell 或 Shell 环境。可选的 `session-catchup.py` 会读取本地会话记录，只在获准时使用。核心 Skill 不要求安装 Hook。工具权限、写入隔离、幂等保障仍由宿主和项目提供。用户暂停后，不用迟到的通知自动恢复工作。

旧版 `ai-product-quality-loop` 仅为历史兼容保留。新项目无需同时安装两个研发流程。

</details>

## 设计参考

我们借鉴了 [AWS AI-DLC](https://github.com/awslabs/aidlc-workflows) 的流程裁剪、[Anthropic Harness](https://www.anthropic.com/research/harness-design-long-running-apps) 的执行与评估分离，以及 [gstack](https://github.com/garrytan/gstack-evals) 公开验证和淘汰无效机制的做法。
