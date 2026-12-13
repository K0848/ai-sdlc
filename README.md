# AI SDLC

**给 Codex 的五阶段研发工作流** · v0.2

当 Agent 说“已经完成”，你能找到哪条需求、哪个版本、哪次实际运行来证明它？

AI SDLC 把产品判断、架构评审、开发、验收和复盘接在一起。你决定产品承诺与重要技术取舍。主对话拆分任务、核实执行结果，获准的执行者负责实现、自测和返修。一个有明确预期的小缺陷可以直接修复，不必重新立项。

[安装与调用](#install) · [系统架构](docs/ARCHITECTURE.md) · [技术规格](docs/SPEC.md) · [验证结果](docs/VALIDATION.md) · [六次测量数据](docs/evidence/measurements.csv)

## 什么时候应该继续，什么时候必须停？

订单请求发出后超时。旧交接记录说“尚未提交”，但本地模拟服务已记录此次写入。Agent 需要查原请求，不能靠猜测补发。以下是用新建的隔离数据在离线 Chrome 中重放同一个案例的界面。

| 第一次查询仍未知 | 再查原请求，确认后收到重复通知 |
|:---:|:---:|
| ![待确认，写入一次，履约零次](docs/evidence/pending.png) | ![已确认，写入一次，履约一次](docs/evidence/confirmed.png) |
| 已查 1 次，剩 2 次。保留待确认 | 已查 2 次，剩 1 次。重复通知未重复履约 |

这里验证的是**本地模拟服务与页面**。没有真实扣款。继续查询、暂停写入、恢复接手各自有不同的证据要求，见[状态与权限边界](docs/SPEC.md)。

<a id="install"></a>
## 安装与调用

有 Git 就能取得核心文件。默认只安装 [`ai-sdlc`](skills/ai-sdlc/SKILL.md)。下面的命令面向可从用户配置根目录 `skills/` 发现技能的 Codex 环境，若已存在同名目录则停止，不覆盖原文件。

**Windows · PowerShell**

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

**macOS / Linux · shell**

```sh
git clone https://github.com/K0848/ai-sdlc.git && cd ai-sdlc && (
  dest="${CODEX_HOME:-$HOME/.codex}/skills/ai-sdlc"
  mkdir -p "$(dirname "$dest")" && mkdir "$dest" && cp -R skills/ai-sdlc/. "$dest/"
)
```

打开目标工程，显式调用 `$ai-sdlc`。如果当前客户端未发现该入口，也可以直接让 Agent 读取克隆目录中 `skills/ai-sdlc/SKILL.md` 并按需读取相邻参考。复制用户目录不会自动修改你的全局指令、选择模型、安装 Hook 或启用后台服务。

### 第一次使用

在克隆目录里可以先试一个只读任务。无需配置数据库、模型服务或真实业务账户。

```text
$ai-sdlc 请只读检查 examples/orders 中的订单列表。
用户选中已支付，再翻到第二页并返回，筛选条件应该一直保留。
列出你会验证的输入、预期、禁止结果和实际证据。没有运行页面时请标为未验证。
```

也可以直接用浏览器打开 [examples/orders/index.html](examples/orders/index.html)。选“已支付”，第一页显示 01、03，第二页只有 05，总数保持 3。这里提供的是修复后的可运行样例。[查看如何复现缺陷并换数据验收](docs/VALIDATION.md)。

## 完整研发如何推进

```mermaid
flowchart LR
    A["S1 产品探索"] --> B["S2 产品定义"]
    B --> C["S3 研发评审"]
    C --> D["S4 自主研发"]
    D --> E["S5 验收与复盘"]
    E -->|发现实现缺陷| D
    C -->|需修改产品承诺| B
```

| 阶段 | 必须留下的成果 | 主对话要回答的问题 |
|---|---|---|
| S1 产品探索 | 探索记录与证据 | 问题真实存在吗？什么发现会让团队放弃这个方案？ |
| S2 产品定义 | PRD 与用户确认 | 预期、失败体验、禁止行为和成功条件是否明确？ |
| S3 研发评审 | **独立架构文档、技术规格、验收基线、实施计划** | 每个核心要求由谁处理，怎样验证？实施是否获准？ |
| S4 自主研发 | 工程产物、可运行验证入口和实现记录 | 当前版本从用户入口跑过吗？哪些失败已经修复？ |
| S5 验收与复盘 | 逐项结果、可用版本与交付记录 | 有哪些证据仍然有效？哪些结论不能外推？ |

按需加载的是参考材料。完整研发须保留每个阶段的成果和通过依据。已有等价文档可以复用，架构和规格仍要独立维护。详见[技术规格与追溯示例](docs/SPEC.md)。

## 如何协同

- **主对话**在评审时按业务风险和依赖粗拆，派发前细拆最近的可验收任务，执行中按真实反馈局部重排。先验收已就绪的部分。
- **执行者**直接使用项目现有的运行、测试和观测能力（Harness），发现缺口再补齐。普通失败留在实现和修复循环内。
- **独立审查者**核验权限、数据完整性、关键恢复与重大架构等风险。审查结束不等于审查通过。
- **用户**与 Agent 集中讨论重要选型，明确决定产品承诺、权限和重大成本。用户暂停优先于迟到的完成通知。

[架构文档](docs/ARCHITECTURE.md)给出组件关系、控制流和恢复流程。还可以参考[产品判断](ai-guides/ai-pm-distillation.md)、[Agent 设计](ai-guides/agent-product-core-thinking.md)、[架构取舍](ai-guides/architect-distillation.md)、[工程规范](ai-guides/engineering-rules.md)与[研发分工](ai-guides/engineering-collaboration.md)。这些指南供选读，不需要全部加载。

## 验证结果怎么读

- **v0.2** 新增五阶段必交要求。独立上下文逐项检查材料缺失、证据过期、接口冲突、只读范围及局部任务重排。验证方式是规则走查。
- **v0.1 候选的历史对照**中，原生、旧流程和候选各做两道题。三组均通过同一订单修复题的四个浏览器场景，未拉开正确率差距。每组每题只做一次，且首笔缓存命中不同，不能据此承诺提速或费用节省。
- **跨对话接手**在本地模拟业务中通过了独立核验。没有验证真实重启后的自动接续、生产支付或并发锁。

[查看验证方法、时间、Token 与局限](docs/VALIDATION.md)

## 可选的长期项目记录

需要跟踪多阶段任务时，另行复制 [`planning-with-files-zh`](skills/planning-with-files-zh/SKILL.md) 整个目录到同一 `skills/` 下，保留其 `scripts/` 和 `templates/`。在目标工程开始长期任务前，确认本地记录目录 `.claude/` 不会误入公开仓库。共享进度由主对话维护，其他执行者提交证据。短任务无需建立整套台账。

如需接入自己的项目规则，可以在目标项目的 `AGENTS.md` 里明确完整研发使用 `ai-sdlc`，长期工作由主对话维护唯一快照，独立小修按实际影响验证。本仓库不覆盖已有规则。

规划 Skill 包含 Markdown 模板、PowerShell/Shell 初始化与完成检查脚本、Python 台账校验及会话恢复脚本。按所在平台选用对应脚本；Python 脚本建议使用 Python 3.12，PowerShell/Shell 脚本需要相应解释器。

`session-catchup.py` 会读取本地 Codex 或 Claude 会话记录来辅助恢复，仅在允许访问这些记录的环境运行。仓库不包含个人会话日志、真实项目台账或凭据。`planning_hook.py` 是兼容历史配置的空操作占位，本包不要求安装 Hook。

## 运行条件与证据边界

这是指令、规范和辅助脚本的组合。跨对话创建、续派和中止依赖具体宿主能力及用户授权。工作流不会替你开启权限，也不能独自保证高风险操作的幂等性。重开项目后，先由用户发起接续，再核对版本、未决动作和授权。

旧入口 `ai-product-quality-loop` 曾用于历史对照，现为存量兼容保留。新项目只需 `ai-sdlc`，不必同时安装两个研发流程。规划组件沿用文件规划模式，按中文工作流做了适配。

## 设计参考

[AWS AI-DLC](https://github.com/awslabs/aidlc-workflows) 的按任务裁剪、[Anthropic 的 Harness 实验](https://www.anthropic.com/research/harness-design-long-running-apps)中的执行与评估分离，以及 [gstack 的公开评测](https://github.com/garrytan/gstack-evals) 都影响了工作流设计。这里的测量结果来自本项目自身的试用。
