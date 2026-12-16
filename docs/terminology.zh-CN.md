# 术语对照表（English ↔ 中文）

Interaction-layer terminology standard. The docs stay English (repo convention); THIS table governs Chinese output — chat narration, Chinese-language docs (`.zh-CN.md`), and any translation of English doc terms into Chinese prose.

- Authority: the maintainer's corrections override any row instantly; a correction settled in chat becomes a row in the same session
- Discipline: before rendering an English doc term into Chinese narration, check this table first; novel compounds calque FORBIDDEN (the 「电池」 incident, corrected three times 2026-09-20/21)
- Scope: terms that actually appear in this workspace's docs and conversations; one row per concept (rule 10)

## Convergence loop (csr / pd / bc)

| English | 中文 | 禁用 / 备注 |
| --- | --- | --- |
| same-family / different-family | 同源 / 异源 | English 正文与 trigger 描述用英文原词（bilingual on trigger descriptions，commit 5db8968: "parallel-dev: terminology — 同源/异源 → same-family/different-family in reader-facing docs"）；`.zh-CN.md` 正文用中文对（首次出现括注英文——新写与修订文本遵守；存量不符处不追溯改写，遇修订时顺手补括注）——按文档类型划界，不按时间 |
| leg | 腿 | 同源腿 / 异源腿 |
| in flight / mid-flight（腿状态） | 进行中 / 在跑 | 已启动、尚未完成（"no leg is running" / "freeze the artifact while a leg is in flight" / "killed mid-flight" 的状态义）。禁用裸用「在飞」——in flight 的逐字借译，离开双语上下文不成立；确需保留航空隐喻写作「在飞（in flight，未落地）」带英文注。in flight ≠ on the fly：后者是「临场即兴 / 运行时动态」（方式义），译作「正在运行」即错 |
| substantive convergence | 实质收敛 | 收敛 ≠「零发现」（允许残留警告级发现）；判据 = 核心主张覆盖验证 + 连续 ≥2 个 clean 轮（streak ≥ 2） |
| clean round | clean 轮 | 无新 Blocker 的轮；warning 不重置 streak（rule 4） |
| streak | streak（保留英文）/ 连续 clean 轮数 | 收敛判据的计数单位（≥2）；中文行文可用「连续 clean 轮数」，表格与判据表述保留英文 |
| Blocker / warning / coverage | Blocker / 警告 / 覆盖档 | severity 三档；coverage 档是诚实披露不是缺陷（与 coverage note「覆盖披露」、coverage-gap「覆盖缺口」种类区分） |
| decision packet | 决策包 | bc ADR #22；用户裁决时刻的建议先行呈现层（presentation-layer，非 plan-model 字段、非门禁）；首现括注英文 |
| finding kind 六值 | 矛盾 / 权威链断裂 / 越界 / 结构缺口 / 引用错误 / 覆盖缺口 | contradiction / authority-chain-break / scope-creep / structural-gap / citation-error / coverage-gap；注意 KIND（工件的缺陷种类）≠ SEVERITY 的 coverage 档（评审腿自己的诚实披露）——schema 自注明文；blocker/warning 档是真实/疑似缺陷，非披露 |
| stalemate（record 字段） | 触顶未收敛 | 机械判定：未实质收敛且轮数达 cap（无人类动作参与） |
| adversarial-stalemate（终态） | 对抗僵局 | 终态 outcome：触顶后人拒绝拆分，升级裁定后的记录 |
| verdict（轮判定） | pass / rewrite | 有新 Blocker → rewrite；无 → pass（converge.py 逐轮判定，保留英文） |
| degraded（异源腿） | 腿降级 | wrapper 的 hetero-leg-end outcome 三值之一（ok/degraded/malformed）；DEGRADABLE 集合五类：预算上限 / 轮数上限 / provider 过载 / 会话过期 / 会话丢失（invalid-args、auth 类不可降级——直接 malformed）；同源腿主张不受影响 |
| size tier | 篇幅档 | record 字段 enum：short/long（ADR #6 后 cap 由 intake 诊断定，档位仅存档） |
| 降级（多义词，按域消歧） | —— | ①evidence gate 降级：Blocker→warning（机械）；②诚实降级：rule 3 的覆盖披露；③阶梯降级：外部参照系里 frame→gate 的降档（external-reference-candidates 的降级纪律）；④腿降级：见 degraded 行——四义不可互换 |
| reconcile | 调和 / reconcile | 动词用「调和」也行，名词场合直接用英文 |
| disposition | 处置 | fixed / rejected / escalated = 已修 / 拒绝（附理由）/ 升级给人 |
| escalate | 升级 | 唯一具名升级目标 = 人 |
| outcome-axis / process-axis | 结果轴 / 过程轴 | 结果轴永不 `converged`，只 `human_confirm_required` |
| seat checkpoint（席位式异源确认） | 检查点 | 席位 = 同源环实质收敛后的显式调用加性 advisory pass（双钉、分诊折叠、去锚确认轮）；blocker 级异源发现经重开规则回流同源环。禁用「跨 harness 双环 / 内外双 harness 环」描述席位体系——「双环」专指确定性分环（内环/外环，住同源技能内）；异源参与收敛停止条件的唯一合法形态 = csr 腿式计入 streak（一个环、多种腿）；跨 harness iterate-to-zero 禁止（台账 Rulings 2026-11-05，暂定） |
| outer ring / inner ring | 外环 / 内环 | |
| record | record / 记录 | 指落盘 JSON 时用英文原词 |
| run | run / 整场评审（csr·bc）/ 一次收敛任务（pd） | 按域消歧：csr·bc 的收敛 run =「整场评审」；pd 的 loop run / plan-queue run =「一次收敛任务」（不是评审）。record 字段、命令、ID 与复合词（run 目录 / run record / run-start）保留 run；round = 轮（轮次只指 round，不指 run）。动词 run（运行/跑）不归本行 |
| cap | cap / 上限 | 「解除 cap」= 人解除轮次上限；cap-hit = 触顶 → 升级给人（split-or-escalate） |
| wave（plan queue 的 parallel_group） | 第 X 批 / 并行组 | 禁用「波」——wave 的逐字借译，中文口语不成立（2026-09-23 会话纠正）；叙述用「第一批并行任务 / 第二批」，表格字段值保留英文 wave-1 |
| sidecar | sidecar（保留英文）/ 伴生进程 | 禁用「侧车」「边车」——calque（隐喻源对象的本土名是挎斗/边三轮，硬译既还原不出画面也传不出「伴生、从属、共生命周期」语义）；「边车」为 Istio/Azure 中文既定译名，仅随第三方原文使用。gloss 泛指「伴生进程」，不预置职能与形态——中心语随实例换（容器形态作「伴生容器」），职能定语现场加（本仓实例 run-progress sidecar = 「进度伴生进程」） |

## This workspace's meta-rules and gates

| English | 中文 | 禁用 / 备注 |
| --- | --- | --- |
| gate | 门 | 四义消歧：① self-gate 语境 = 自检（门/条目，"adding a gate = add script + add REGISTRY entry"）；② arch-contract 语境 = 架构契约门（对目标项目）；③ 目标项目的门工具链（hook shell 拥有：fast_gate/blueprint_guard，"Deterministic Gate Toolchain" 的 uv sync 装工具即此类）；④ stc-prose-zh 语境 = 中文措辞门（vendored STC 检查器，见下行）——依上下文判 |
| stc-prose-zh（gate）/ Simplified Technical Chinese（STC） | 中文措辞门 / 简明技术中文 | Vale（英文措辞门）的中文对位；查受控中文之形（一词一义、句长、易借译句式），不查术语选择（归本表）；咨询级（advisory），必须/建议折叠为 warning；检查器 vendored 于 infra/vendor/stc/（上游草案 0.1，阈值未校准）。边界裁定（2026-11-05 首轮分诊）：checker 的 1.1 词形映射与 1.6 写法一致规则，遇本表既定渲染（如「呈现」）与逐字引文/代码标识符（如 REGISTRY、stc-prose-zh）时让位——本表与标识符优先，拒绝记录在案；旧文本存量按普查不改（同 citation_lint 先例），门守新增与修订行 |
| self-gates / self-checks | 自检门 / 自检 | rule-1 层面的 DoD 术语 |
| battery | 整套自检（成员集合） | 禁用「电池」——指自检成员的集合（battery entries / membership）；「跑绿」语义只在 battery green 一行（出处：维护者 2026-09-20/21 会话三次纠正；会话史无仓内锚点，本行即其固化） |
| battery green | 全量自检跑绿 | 运行语义；仓内英文锚点：skills/parallel-development/references/design-decisions.md:485 "the full rule-1 battery green" |
| battery lines | 自检命令行 | 禁用「电池行」 |
| battery membership | 自检成员 | 禁用「电池成员」 |
| battery list / self-check list | 自检清单 | |
| the battery has no invocation registry | 整套自检没有调用注册表 | 与「在场注册表」（REQUIRED_FILES）相对——在场的已有、调用的没有；禁用丢限定词的硬译 |
| definition of done (DoD) | 完成定义 / DoD | |
| deterministic inner ring | 确定性内环 | extending.md 的架构层说法 |
| registry | 注册表 | |
| presence registry (REQUIRED_FILES) | 在场注册表 | 只查在场、非调用面 |
| invocation-membership rule | 调用成员规则 | 「被 live 站点以自检调用 ⇒ 自检成员」 |
| admission criterion | 准入判据 | proposal §3.1 所造术语（描述 pd 现状的设计词汇）；必要非充分 |
| straddler | 跨界文件 | proposal §2 所造术语（描述 pd 现状）：未被 CLAUDE.md §1 清单当作成员、却被 live 站点当自检调用的自检成员（4 个；其中 3 个 docstring 看似内测，violation_log_schema.py 是 schema+validator） |
| inner test | 内部测试（内测） | |
| helper | 辅助模块 | |
| drift | 漂移 | |
| collapse | 塌缩 | prose 枚举 → self_check.py 形式的改写 |
| prose-pinning | 文本钉扎 | 门禁断言文档字面量 |
| enumeration | 枚举 | rule-5 ripple = 规则 5 波及（能力蔓延 ~9+ 文件） |
| ripple (rule-5 propagation) | 波及（面） | 禁用「涟漪」——水面隐喻 calque（与 电池/侧车/在飞 同类）；「涟漪效应」仅属经济/管理译籍的固定外来语、义为 effect，不覆盖本仓「改动传播集」义；变体：蔓延 / 连锁改动（2026-09-23 会话纠正，本行即其固化） |
| silent green / fails loudly | 假绿 / 响亮失败 | rule 3: never silently green |
| evidence gate | 证据门 | converge.py 对 Blocker 证据的逐字引文核验；gate 生效时，降级判据 = 证据中不存在与 artifact/authority 文本匹配的 ≥30 个（空白归一化后）字符窗口，且无 http(s) 链接标记（短于 30 归一化字符的中文引文同样会被降级——中文无词间空格，窗口按字符计）；artifact/authority 双方文本均不可读时 gate 不降级任何东西（inoperative 分支，rule 4），只在 coverage 披露 |
| spawn contract | spawn 契约 | 评审腿派生时的输入枚举（context-governance ADR）；spawn 保留英文 |
| advisory | 咨询级 | rule 4：启发式/路径扫描类发现永不 Blocker |
| noise band | 噪声带 | 评估方法论：重测同一 harness/候选所得分数差的零假设分布宽度（bootstrap 或重复基线评估估计，δ = z·sd）；带内 delta 报「within noise」不报胜（C18，RRSI calibrate.py 参考实现）。禁「噪音带」（noise=噪声 为本仓既定渲染）；统计义的 significance/置信区间 若入中文叙述再另立行 |
| hot loop | 热循环 | 收敛热循环须廉价确定性；LLM/web 工具不进热循环 |
| dogfood | dogfood / 自举 | 正文与命令场合用 dogfood；「自举」仅口语叙述 |
| coverage note | 覆盖披露 | rule 3 的诚实降级说明 |
| rollback / revert | 回滚 / 还原 | arm_revert 的 --revert 语境用「还原」 |
| rollout | rollout / 推广 | 名词保留英文 rollout；动词场合「推广」；per-skill rollout = 按 skill 落地 |
| mirror commit | 镜像提交 | 四 skill 的一次性机械复制 |

## Flow patterns (catalog, ADR #84)

| English | 中文 | 禁用 / 备注 |
| --- | --- | --- |
| flow pattern | 流程模式 | 维护者原词「循环收敛模式」作别名；与 design pattern 设计模式对仗；目录在 skills/parallel-development/references/flow-patterns.md；路由咨询级（advisory，rule 4） |
| FP1-FP7 | 全流程·带人审 / 一键直通 / 文档实质收敛 / 高引文文档双轴 / 按既有计划实现 / ODP 深研自决 / 研究后成文 | 固定中文别名集（目录与 USER_GUIDE 已随 landing 落盘）；FP 编号与英文名保留原形 |
| node instance | 节点实例 | 拓扑单元：一个 skill 在流程里可出现多次，每次出现是一个实例（label + entry condition + decision-rights） |
| decision-rights map | 决策权映射 | 四值：gate / research-then-AI / human / gate+AI；rights=权（非 permission 权限） |
| gate+AI | 门+AI | 决策权复合值：门定准入 + 属主 skill 收敛环定出口；禁用作「第四种决策权」的表述——是复合体不是新权威 |
| substrate-anchored | 基座锚定 | 字段耐久性标签：只在维护者裁定（ADR）时变 |
| snapshot | 快照 | 字段耐久性标签：时点事实、预期漂移；过期就地更新（带日期）、不退役模式 |
| admission evidence | 准入证据 | 模式入 landed 目录的门槛：≥2 个观察实例 + worked exemplar；执法点 = 外环纪律（advisory，已声明） |
| dispatch moment | 派发时刻 | 会话模型读目录做选型的时刻；显式调用（/solidforge:advance 或具名 skill）仍是可靠路径 |
| worked exemplar | 实例锚 | 可解析的落地实例锚点（run/doc）；与锚族（文本钉扎、@Agent-Golden-Ref）同词根 |

## Proposal-specific (gate-dispatcher)

| English | 中文 | 禁用 / 备注 |
| --- | --- | --- |
| dispatcher | 调度器 | |
| undercount | 计数不足 | 首选「计数不足」；「欠账」仅口语；14 ⊂ 18 的包含关系，不是 mismatch（不双向冲突） |
| containment / superset | 包含 / 超集 | 14 ⊂ 18 |
| bare run | 裸调用 | `self_check.py` 无参数 = 全量自检 |
| fail-loud | fail-loud（定语，保留英文） | 未知名字的处置约定：近邻候选 + 非零退出；谓语用法见 fails loudly（响亮失败）一行 |
| census | 普查 | grep 口径的文件清点 |
| authoring-session measurement | 会话内实测 | 不可事后复跑的数字要带此标记 |
| REGISTRY（proposal §3.1 常量） | 自检注册表 | 代码语境保留 `REGISTRY` 原文；自检成员的单一真源（ordered (name, script, purpose)），与「在场注册表」（REQUIRED_FILES）相对 |
| EXEMPT list | 豁免清单 | registry_check（proposal §3.2，规划中）的非成员白名单：按文件分类现实（helpers + 内部测试），绝不按命名模式；原「landing 时裁决姊妹评估分歧」义务（proposal §7 R2，锚点 docs/self-evolution-rule-system-assessment.md:47）已了结——该评估经自身 csr 收敛后撤销原主张，现与调用成员规则一致（2026-09-21 引用刷新） |
| forward declaration | 前向声明 | 先声明后落盘的指针写法；锚点：gate-dispatcher 增量复核 record（oq-record-missing 处置） |

## 交互层专用（无英文文档对应）

| 说中文 | 对应英文 | 备注 |
| --- | --- | --- |
| 落盘 / 入库 | write to disk / commit | 提交≠push（提交了不等于推了） |
| 拍板 | human decision | 你的决策点 |
| 挂账 | ledger / open item | 待办余额 |
| 收口 / 收尾 | wrap up | |

## Docs 词干（evaluation 文档族）

| English | 中文 | 禁用 / 备注 |
| --- | --- | --- |
| programmability evaluation | 可编程性评估 | 五份 `docs/*-programmability-evaluation.md` 的词干（psv / prior-art-search / bc / pd / csr，2026-09-22 落盘）；「哪些环节可从会话编排下沉为本地确定性代码」这一评估概念，行文用「可编程性」 |

---

维护规则：新术语在交互中被纠正或敲定 → 当场加行；行被纠正 → 当场改行。此表已经 csr 收敛（2026-09-21，4 轮，clean r3+r4；record: [terminology.zh-CN.convergence-record.json](terminology.zh-CN.convergence-record.json)；过程件 run dir `workspace/cross-source-review/runs/20260921-145951-terminology-table/`，gitignored）。cap 5 为声明值，偏离 ADR #6 的 narrow→7 默认——依据：预期 1-3 轮的窄交互层表格，实际 4 轮收敛，落在两个预算之内。psv 按 rule 13 的跳过依据是低引文条款（M=0，无外部源），short 档不划算的论断只属于 gate 档经济学，不是 psv 整体的跳过理由。
