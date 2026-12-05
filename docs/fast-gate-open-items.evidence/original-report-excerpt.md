# Original operator report — full text (non-authoritative)

Provenance: chat-pasted operator session output (`pasted_content` id b7a2,
pasted twice in the driving session 2026-12-03; second paste labeled 非权威
by the user). The report is an operator-side session evaluation, not a repo
artifact. FULL TEXT vendored verbatim (zh-CN, original formatting) so no
pending item depends on the session transcript: the fast-gate-landing
adjudicated categories 一/二/五's subjects (ADR #76/#77; the trio tracking
policy; the hooks granularity ruling); categories 三/四 (operations limits,
CLI friction) and the residuals remain QUEUED — see the locator notes below.

用户报告以下内容：

```


<pasted_content id="b7a2">
⏺ 本会话共发现 Solidforge
  五类问题：核心是一条已破案的工具链缺陷（fast-gate hook 的
  ruff 判定与仓库工具链系统性不一致），另有一条设计缺口、两项
  运营限制、一组 CLI 界面摩擦和一个过程产物治理空档。
  以下逐类客观陈述，附证据与现状。

  一、已证实的缺陷（影响过本会话运行）

  1. fast-gate hook 的 ruff 判定与仓库工具链系统性不一致

  机制链（每一环都有实证）：

✻ -rhooke经fdetect_toolchain.resolve_tool 只认
    PATH，解析到家酿 ruff 0.17.6；仓库门走 uv run ruff
    0.15.20。
  - ruff 0.16.0（2026-07-23，官方 changelog Breaking
    change）把默认规则集从 59 条扩到 413
    条，BLE001、S110、I001 等 zero-config 即启用。
  - 用 hook 的精确 argv 在当前文件上复现出 32
    项发现；--isolated（排除一切配置）照报——证明与配置发现无关
    ，是二进制默认行为；uvx 版本二分把边界锁定在 0.16.0。

  后果：并行开发收敛环把这些发现当「幻影」打包给外环裁决，消耗
  了一轮裁决成本；根因直到跨 harness 评审才破案。hook
  的破断器输入（thrashing fingerprint
  feed）也吃进了这些失真指纹。

  现状：lint 半边按 advisory 处理；format
  半边在四个文件纯格式化后双版本判定一致，噪音已消除。修复归属
  solidforge 仓库，本会话未执行。

  2. hook 会对编辑中途状态报瞬态发现

  PostToolUse 逐编辑触发。多步编辑序列中，import
  先于使用落盘，hook 便报 F401——该发现在 HEAD
  不存在（parent_death.py 的 select/argparse 在两个版本的 ruff
  下均干净）。瞬态指纹同样进入破断器的输入，可能助推误升级（s
  purious breaker trip）。

  二、设计缺口

  - 安全姿态使设计内的选项失效：resolve_tool 是 PATH
    必胜（2026-09
    安全修复的刻意选择），SF_PROJECT_VENV_TOOLS=1 只在 PATH
    上找不到该工具时才生效。在装有系统级 ruff
    的机器上，这个按文档设计的项目级 opt-in 无法达成其目的。已
    给出修复方向：显式的用户设置绝对路径覆盖（SF_RUFF_BIN
    类环境变量）先于 PATH 检查——用户显式路径与 PATH
    同属用户信任级，不削弱防仓库植入二进制的原姿态。
  - 缓解粒度粗：hooks.json 是插件级整体，项目设置无法单独停用
    fast-gate；/plugin 停用则三个
    hook（blueprint_guard、counters、fast_gate）一并失效。

  后果：并行开发收敛环把这些发现当「幻影」打包给外环裁决，消耗了一轮裁决成本；根因直到跨 harness 评审才破案。hook 的破断器输入（thrashing
  fingerprint feed）也吃进了这些失真指纹。

  现状：lint 半边按 advisory 处理；format 半边在四个文件纯格式化后双版本判定一致，噪音已消除。修复归属 solidforge 仓库，本会话未执行。

  2. hook 会对编辑中途状态报瞬态发现

  PostToolUse 逐编辑触发。多步编辑序列中，import 先于使用落盘，hook 便报 F401——该发现在 HEAD 不存在（parent_death.py 的 select/argparse
  在两个版本的 ruff 下均干净）。瞬态指纹同样进入破断器的输入，可能助推误升级（spurious breaker trip）。

  二、设计缺口

  - 安全姿态使设计内的选项失效：resolve_tool 是 PATH 必胜（2026-09 安全修复的刻意选择），SF_PROJECT_VENV_TOOLS=1 只在 PATH
    上找不到该工具时才生效。在装有系统级 ruff 的机器上，这个按文档设计的项目级 opt-in
    无法达成其目的。已给出修复方向：显式的用户设置绝对路径覆盖（SF_RUFF_BIN 类环境变量）先于 PATH 检查——用户显式路径与 PATH
    同属用户信任级，不削弱防仓库植入二进制的原姿态。
  - 缓解粒度粗：hooks.json 是插件级整体，项目设置无法单独停用 fast-gate；/plugin 停用则三个
    hook（blueprint_guard、counters、fast_gate）一并失效。
  - 潜在风险（本会话未观察到误判）：format
    半边同样只看单一二进制，格式器跨版本可能漂移。本会话两个版本对四个文件判定完全一致，故此条是风险陈述，不是已证缺陷。

  三、运营限制

  - 异源腿从未达到非降级覆盖：opendesign 腿先后撞上三次子进程墙钟超时（900 / 1800 / 1500 秒）与一次流上限（67.1 MB 大于 64 MiB 上限），最终 csr
    以 honestly degraded 记录收敛。收敛语义本身按设计工作（诚实披露），但「异源全保真评审」在本会话的目标未能达成。
  - 旗标压过环境变量的优先级锐边：显式 --timeout 覆盖 .env.solidforge 的墙钟帽，与「shell 大于 env
    文件」的环境变量优先级直觉相反。属用法模型的锐边，经纠正后按环境变量帽运行。
  - hetero 腿的 USD cost-cap 是结构性虚构（install.md ADR #42 自认）：API 只回 token，非 Anthropic
    腿的真实开销不可用美元衡量。此条为已知设计边界，非新发现。

  四、CLI 界面摩擦（首调即败的实例，均有恢复路径，无静默错误）

  - plan_queue.py complete 需先 record-outer 才放行；set-status 在 loop_state.py 而非 plan_queue.py；claim 收位置参数而非 --item-id。
  - loop_state init --upstream bc 被拒收（要求 JSON 对象）。
  - produce.py --outer 要求 {"findings": [...]} 包裹对象；heredoc 方式的 stdout 重定向会覆盖已生成的 plan-model.json。

  影响是重试周期成本，未造成状态损坏。

  五、过程产物治理空档

  plan-driven 模式产出三件套（.plan.md / .queue.md / .run-record.json），solidforge 未内建其追踪或忽略策略。本仓库现状为未跟踪；fork-pr-check.sh
  无 denylist；已提交的设计文档引用了 gitignored 的 workspace/cross-source-review 路径，在 pr/* 分支上会悬空（Cursor 评审指出，纯观感级）。

  边界澄清（客观性要求）

  以下本会话发现的问题不属于 Solidforge：七个测试失败是仓库测试自身的 /proc 语义问题；Cursor shell 调用全拒是 Cursor harness plan
  模式的限制。另记一句平衡事实：solidforge 的确定性门全程 fail-loud，未观察到任何静默绿（silent green）。

  严重度排序：工具链不一致（待修复）大于 F401 瞬态，大于 opt-in 失效的设计缺口，大于异源降级，其余为摩擦级。
</pasted_content id="b7a2">

```
