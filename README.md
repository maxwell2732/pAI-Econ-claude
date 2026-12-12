<a href="https://doi.org/10.5281/zenodo.20686025"><img src="https://zenodo.org/badge/1268830527.svg" alt="DOI"></a>
# pAI-Econ-claude

<p align="center">
  <a href="https://doi.org/10.48550/arXiv.2607.21268"><img alt="arXiv" src="https://img.shields.io/badge/arXiv-2607.21268-b31b1b"></a>
  <img alt="Status" src="https://img.shields.io/badge/status-theory--harness-blue">
  <img alt="Claude Code" src="https://img.shields.io/badge/Claude_Code-skill-blueviolet">
  <img alt="Domain" src="https://img.shields.io/badge/domain-theoretical--economics-0A66C2">
  <img alt="Human in the Loop" src="https://img.shields.io/badge/human--in--the--loop-required-orange">
  <img alt="Lean" src="https://img.shields.io/badge/Lean_4_%2B_Mathlib-optional-2C3E50">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-lightgrey">
</p>

<p align="center">
  <b>一个连接经济学实证发现与理论建模的 Claude Code Skill</b><br>
  pAI-Econ-claude 并不试图替代理论经济学家的原创工作，而是帮助实证研究者把经验现象、机制直觉和实证发现转化为更清晰的理论问题、经典模型参照、可检验命题和可审计的研究框架。
</p>

<p align="center">
  <a href="./README_EN.md">English Version</a> ·
  <a href="#快速开始">快速开始</a> ·
  <a href="#运行模式">运行模式</a> ·
  <a href="#使用场景">使用场景</a> ·
  <a href="#理论模型库">理论模型库</a> ·
  <a href="#工作流">工作流</a>
</p>

> pAI stands for principal Agentic Investigator (Abdelmoneum, Beneventano, & Poggio, 2026).
>
<p align="center">
<a href="https://trendshift.io/repositories/227359?utm_source=trendshift-badge&amp;utm_medium=badge&amp;utm_campaign=badge-trendshift-227359" target="_blank" rel="noopener noreferrer"><img src="https://trendshift.io/api/badge/trendshift/repositories/227359/daily?language=TeX" alt="maxwell2732%2FpAI-Econ-claude | Trendshift" width="250" height="55"/></a>
<a href="https://trendshift.io/repositories/227359?utm_source=trendshift-badge&amp;utm_medium=badge&amp;utm_campaign=badge-trendshift-227359" target="_blank" rel="noopener noreferrer"><img src="https://trendshift.io/api/badge/trendshift/repositories/227359/weekly?language=TeX" alt="maxwell2732%2FpAI-Econ-claude | Trendshift" width="250" height="55"/></a>
</p>

## 作者与更新

**作者：** 

Chen Zhu / 朱晨（China Agricultural University | 遗传社科研究） 

Xiaolu Wang / 王晓璐（China Agricultural University） 

Weilong Zhang / 章维龙（University of Cambridge）  

**最后更新：** 2026 年 12 月 10 日

**v1.6.0 — 新增 Lean 形式化验证（Stage 7a，可选）。** 在证明草图与反例搜索之间新增一个可选阶段：Claude Code 做形式化、找引理、改证明，Lean 内核判定证明是否成立。四项设计：Mathlib 优先检索、命题锁定、有界证明搜索、独立审计。命题锁定用类型系统实现，偶换命题会变成编译错误；`sorry` 靠 `#print axioms` 的传递公理闭包捕获，不靠字符串搜索；超时与进程树终止由代码强制。Agent 自批准的形式化无法达到 `VERIFIED`。**该阶段默认关闭，启用需要自行安装 Lean + elan + Lake + Mathlib**（约 7 GB 磁盘，首次准备数十分钟起），请先读[可选扩展](#可选扩展lean-形式化验证stage-7a)。详见 [CHANGELOG](./CHANGELOG.md)。

**v1.5.0 — 可靠性 bug 修复。** 修复流水线只校验推导、不校验「断言是否由推导推出」的缺陷。新增三个共享检查模块（蕴含检查、逐命题验证记录、证明—代码独立规则）和一道 Gate 4R（修订后重新过门），为各 Gate 增加 12 条客观 FAIL 触发条件与 5 类不可降级发现，要求 Stage 8 对每条 CORE 声明做一次可执行反例搜索，在三个人类检查点显示逐命题证据，并补上 `settings.json` 中已注册却缺失的产物保护 hook。详见 [CHANGELOG](./CHANGELOG.md)。

---

## 致谢与来源

本项目受 **pAI/MSc** 启发，并基于其 research pipeline 思想改造为理论经济学方向的 Claude Code Skill。

Original pAI/MSc:
- Mahmoud Abdelmoneum
- Pierfrancesco Beneventano
- Tomaso Poggio
- MIT + Perseus Labs

Reference:
- [pAI/MSc: ML Theory Research with Humans on the Loop](https://arxiv.org/abs/2604.20622)
- [PoggioAI_MSc GitHub Repository](https://github.com/PoggioAI/PoggioAI_MSc-claude)


**反馈与优化:  Gin，Luo Zijun**

**模型库贡献: [hayeszhou](https://github.com/hayeszhou)**（空间动态一般均衡与贸易-劳动力动态模型条目，PR #3）

---

## 项目简介

**pAI-Econ-claude** 是一个面向实证经济学家的 **human-in-the-loop Claude Code Skill**，旨在帮助研究者从经验现象、机制直觉和实证发现出发，补齐研究中的理论版图。

它并不试图替代理论经济学家的原创工作，也不声称能够自动发现新的理论前沿。相反，它的定位是作为理论与实证之间的桥梁：帮助实证研究者识别合适的经典模型家族，澄清核心经济机制，明确模型扩展相对于既有理论的新增部分，并将经验问题转化为更规范的理论表述。

很多实证研究并不缺少数据、识别策略或估计结果，真正薄弱的地方往往是理论机制不够清楚：为什么这个现象应该成立？它对应哪个经典模型？新增变量改变了什么？命题是否只是由假设直接推出？福利含义是否超过了估计结果本身？

pAI-Econ-claude 试图为这些问题提供一个结构化工作流。它通过典范模型匹配、理论谱系检查、模型原语生成、假设审计、候选命题、证明草图和反例检查，帮助研究者把一个 empirical puzzle 转化为可讨论、可审查、可进一步合作发展的理论框架。

换句话说，它不是 AI 理论经济学家，而是一个面向实证研究者的理论建模脚手架：

> 帮助你知道自己的经验发现可以放进哪个理论传统里、还缺少哪一块机制、应该向理论合作者提出什么样的问题。

---

## 它解决什么问题？

经济学研究里的理论分析部分常常不是卡在"不会写"，而是卡在更早的阶段：

- 研究问题是否真的清楚？
- 这个想法应该放在哪个经典模型传统里？
- 新机制相对于经典模型到底新增了什么？
- 假设是否过强，是否只是为了推出想要的结论？
- 命题是否非平凡，还是由假设直接推出？
- 证明草图有哪些缺口？
- 是否存在简单反例？
- 经济学解释是否超过了形式结果本身？

**pAI-Econ-claude 的定位是帮助研究者把理论建模过程显性化、文档化、可回溯化，并在关键节点保留人类判断。**  

---

## 目标用户与使用责任

### 目标用户

本 Skill 的设计目标用户是**具备经济学理论基础的初级研究者**，包括：

- 经济学、管理学等相关方向的研究生（硕士、博士）
- 以实证研究为主、希望补齐理论机制的助理教授或博士后
- 熟悉微观经济学基础（效用最大化、均衡概念、信息结构）的研究者

使用本 Skill 要求用户具备以下基本能力：

- 能够独立判断一个均衡概念（如 BNE、SPE、竞争均衡）是否适合当前研究设定
- 能够识别一个命题是否非平凡，或仅由假设直接推出
- 能够评估一个理论机制是否与实证识别策略存在有意义的对应关系

**本 Skill 不面向对经济学理论建模完全陌生的研究者。** 如果用户无法独立判断 AI 生成的模型结构和命题的质量，则无法对输出结果承担应有的学术责任。

### 使用责任

> **使用者对最终发表成果负完全责任。**

本 Skill 是一个辅助工具，其输出（包括模型原语、命题、证明草图、论文框架和参考文献）均须经过使用者独立审核，方可用于任何学术写作和发表目的。

具体而言：

- **Proof sketch 不是正式证明**：标注为 `GAP` 或 `FALSE_RISK` 的步骤须由研究者自行推导和验证，不得在未经核实的情况下写入论文
- **文献引用须独立核查**：虽然 Stage 2 和 PDF 生成前均设有联网验证节点，但研究者仍须对最终发表的引用列表的准确性负责
- **理论贡献须研究者判断**：AI 无法最终裁定一个命题是否具有足够的创新性以满足期刊要求，这一判断须由研究者和合作者在充分理解领域文献的基础上做出
- **模型选择须研究者评估**：Canonical Model Matching 的建议仅供参考，研究者须根据自身对相关文献传统的理解做出最终选择

本项目及其作者不对使用本 Skill 生成的任何内容在学术发表中的准确性、原创性或充分性承担责任。

---

## 快速开始

### 安装

```bash
git clone https://github.com/maxwell2732/pAI-Econ-claude.git
cd pAI-Econ-claude
```

在该目录下打开 Claude Code，slash command 即自动可用：

```text
/theoretical-economics-claude-skill "你的理论经济学研究想法"
```

不需要安装任何其他东西。数值模拟（Stage 7b）用到 Python 的 numpy / scipy / matplotlib，在需要时才用。

**一个例外：** Lean 形式化验证（Stage 7a）默认关闭，启用它需要你自己另外安装 Lean + elan + Lake + Mathlib（约 7 GB 磁盘，首次准备数十分钟起）。先读[可选扩展：Lean 形式化验证](#可选扩展lean-形式化验证stage-7a)再决定要不要装。

---

## 运行模式

pAI-Econ-claude 提供两种理论构建模式，共用同一套典范模型匹配、假设审计、证明完整性检查和人类在环机制。

### 1. Theory Development（默认）

开放式理论开发：拓展参数空间、寻找特殊情形、分析结论反转、增加机制、主动搜索反例，追求较广泛的理论贡献。适合独立理论研究。

不指定模式时运行的就是这个模式，行为与 v1.3.0 完全一致。

### 2. Empirical Companion

> **From empirical results to the smallest theory that can explain them.**

面向实证论文的受约束理论构建模式：锁定研究者已经提出的 empirical story，用最少的 primitives 将其形式化，推出与实证设计一一对应的 hypotheses。

核心原则：

> **Constrain scope, not rigor.**

这个模式缩小理论搜索空间。它不降低证明标准，也不会为了配合回归系数制造结论。

| 维度 | Theory Development | Empirical Companion |
|---|---|---|
| 研究问题 | 可以拓宽、重构、一般化 | 锁定研究者的实证问题 |
| 模型规模 | 理论需要多少就多少 | 能推出目标 hypotheses 的最小连贯模型 |
| 命题 | 六种必需类型（E/U/C/W/M/B） | 每个 target hypothesis 一条，其余延后 |
| 反例搜索 | 全参数空间广泛搜索 | 优先检查声明的实证域，域外结果记入 scope notes |
| 数值模拟 | 按自身价值提供 | 仅在三个特定触发条件下建议 |
| 新颖性要求 | 模型本身应构成理论贡献 | 模型可以只是实证分析的组织框架 |
| 额外发现 | 进入主线 | 记入 `scope_notes.md` |

保持不变的部分：典范模型匹配（Stage 3b、Gate 2b/2c）、假设审计（Stage 5）、证明完整性（Gate 4）、反例检验（Stage 8）、数学审查（Gate 6）、引用核验规则，以及全部人类在环停点。

### 调用方式

```text
/mode empirical-companion

我的实证论文发现：

Baseline:
政策 X 显著提高 Y。

Mechanism:
X 通过降低融资约束 M 影响 Y。

Heterogeneity:
效果主要集中在初始融资约束较高的企业。

请构建一个最小理论模型，为 baseline、mechanism 和 heterogeneity results
分别推出对应 hypotheses。
```

等价写法：

```text
/mode empirical-companion --task path/to/empirical-brief.txt

/theoretical-economics-claude-skill "
mode: empirical-companion
...
"
```

### Empirical Companion 工作流

```text
Empirical scope lock
        ↓
Canonical matching
        ↓
Minimal model
        ↓
Empirical–theory mapping
        ↓
Propositions
        ↓
Proof / consistency check
        ↓
Empirical Alignment Gate
        ↓
Theory section
```

Stage 0-EC 会解析以下字段并写入 `outputs/empirical_scope.md`（scope contract）：

```text
Empirical question:
Baseline result:
Proposed mechanism:
Mechanism test:
Heterogeneity results:
Key hypotheses to rationalize:
Preferred theoretical tradition, if any:
Scope exclusions:
```

前三项中的 empirical question、baseline result 和 key hypotheses 为必填。缺失字段最多追问三个问题，且合并在一条消息中。

### 该模式独有的产出

| 文件 | 生成阶段 | 内容 |
|---|---|---|
| `outputs/empirical_scope.md` | Stage 0-EC | scope contract，后续所有阶段在其范围内工作 |
| `outputs/minimality_check.md` | Stage 4／6 | 每个模型元素对应的实证功能；无实证角色的元素直接删除 |
| `outputs/empirical_theory_map.md` | Stage 4／6 | empirical result → mechanism → primitive → proposition → hypothesis |
| `outputs/scope_notes.md` | Stage 4–8 | 域外反转、边界情形、替代机制、可能扩展、额外命题 |
| `gates/gate-ec-empirical-alignment.md` | Stage 6 之后 | Gate EC 判定 |

`scope_notes.md` 中的内容仍然被检查和记录，默认不进入主线命题、hypotheses 和正文。仅在三种情况下可以进入正文：推翻某个 target hypothesis、对识别有关键影响、研究者明确要求。

### Gate EC — Empirical–Theory Alignment

在 Stage 6 和 Gate 3 之后、HiL-5 之前运行，共六项检查：

| 检查 | 内容 |
|---|---|
| EC1 | 每个主要 proposition 是否对应至少一个 empirical result |
| EC2 | 每个 target hypothesis 是否能从模型推出 |
| EC3 | 是否存在未服务于实证分析的额外机制 |
| EC4 | 模型是否引入超出实证论文所需的假设 |
| EC5 | heterogeneity proposition 是否对应实证的 interaction／subgroup 分析 |
| EC6 | mechanism proposition 与 mechanism test 测量的是否是同一个经济对象 |

判定沿用 pipeline 标准词汇 PASS / CONDITIONAL PASS / FAIL。EC6 是唯一不可降级的检查：如果论文声称某个实证结果检验机制 M，而模型中的 M 是另一个 latent object，该门必须 FAIL。

### 严谨性约束

**目标 hypothesis 只是待推导的靶子。** 如果研究者期望 `X 提高 Y`，而模型只能推出 `符号取决于参数取值`，系统会如实报告，并给出最小充分条件：

```text
TARGET HYPOTHESIS NOT DERIVED — H2

What the model actually yields: sign depends on theta
Minimal sufficient condition:   theta > theta*
Economic meaning:               ...
Support:                        EMPIRICAL / THEORETICAL / NONE FOUND

  ACCEPT CONDITIONAL   ADD ASSUMPTION   REVISE EMPIRICS
```

由研究者决定采纳哪一条。系统不会自行采纳该条件继续推进。

**No assumption laundering.** 系统不能通过悄悄增加单调性、凸性、single-crossing、参数范围、函数形式或分布假设来制造与回归方向一致的结果。scope lock 之后引入的任何假设都会在 `assumption_audit.md` 中标记为 `ADDED-FOR-TARGET`，必须给出独立于目标结论的经济学理由，并接受 Gate EC 检查。

### 论文输出

Stage 10 产出适合实证论文的理论章节：

```text
3. Conceptual Framework

3.1 Economic Environment
3.2 Model
3.3 Predictions

Hypothesis 1: Baseline effect
Hypothesis 2: Mechanism
Hypothesis 3: Heterogeneity
```

目标长度 3–5 页，证明放入附录，不生成边界情形专节，实证论文未提出福利主张时不生成福利分析。

完整说明见 `docs/mode-empirical-companion.md`；pipeline 实际执行的规范见 `prompts/mode-empirical-companion.md`。

---

## 使用场景

pAI-Econ-claude 支持不同成熟度的理论想法。你不必每次都跑完整 pipeline，可以根据任务选择合适入口。

下面五个入口都在默认的 **Theory Development** 模式下运行。实证论文的理论章节请使用上一节的 **Empirical Companion** 模式。

### 1. Model Extension Mode：从经典模型出发做机制扩展

当你已经知道大致模型家族，希望加入一个新机制时，可以使用这个模式。

例如：

```text
/theoretical-economics-claude-skill "
mode: model_extension

Extend a search model by adding product healthfulness and costly attention to nutrition labels.
Can a front-of-package label increase the probability that consumers choose healthier food?
"
```

Skill 会帮助你回答：

- 这个想法继承了哪个经典 search model？
- 新增的 healthfulness 机制改变了什么？
- 消费者什么时候会主动查看营养标签？
- 降低信息成本是否一定提高健康食品购买概率？
- 是否存在反例或边界情形？
- 这个扩展是否有足够理论贡献？

---

### 2. Phenomenon-to-Model Mode：从经济现象匹配理论模型

当你有一个现象或机制直觉，但不确定该用什么理论模型时，可以使用这个模式。

例如：

```text
/theoretical-economics-claude-skill "
mode: phenomenon_to_model

I want to incorporate genetic endowment into a health capital framework.
Genetic endowment affects productivity through childhood environment, health investment,
and human capital formation. Which theoretical model is most suitable?
"
```

Skill 会比较多个候选模型家族，例如：

- Grossman health capital model
- Becker / Ben-Porath human capital investment model
- Cunha-Heckman skill formation framework
- Roy model of comparative advantage
- lifecycle investment model
- intergenerational human capital model

然后推荐一个 baseline model，并解释其他模型为什么适合或不适合。

---

### 3. Model Critique Mode：审查已有理论模型

如果你已经有模型原语、假设或命题，可以让 Skill 像理论经济学 referee 一样进行审查。

```text
/theoretical-economics-claude-skill "
mode: model_critique

Here is my model setup:
[粘贴模型原语、时序、效用函数、均衡定义和命题]

Please audit model coherence, assumptions, non-triviality, proof gaps, and possible counterexamples.
"
```

它会重点检查：

- 模型是否闭合？
- 时序是否清楚？
- 信息结构是否完整？
- 均衡概念是否合适？
- 假设是否只是为了推出想要的结论？
- 命题是否非平凡？
- 证明草图是否存在跳步？
- 是否存在 2-agent、2-period、binary-action 的简单反例？

---

### 4. Full Pipeline Mode：从研究想法跑完整理论工作流

当你只有一个早期想法，希望从 intuition 一直推进到论文框架时，可以使用完整流程。

```text
/theoretical-economics-claude-skill "
mode: full_pipeline

Investigate whether a principal facing a privately informed agent can achieve first-best efficiency
through a forcing contract when the agent's outside option is type-dependent.
"
```

完整输出包括：

- refined research puzzle
- literature positioning plan
- canonical model match
- model primitives
- assumption audit
- candidate propositions
- proof sketches
- counterexamples
- economic interpretation
- manuscript skeleton（含 LaTeX 源文件和学术格式 PDF，pdflatex 编译）

---

### 5. Manuscript Skeleton Only：只生成论文框架

当模型、命题和主要结论已经比较清楚，只需要整理成 working paper 结构时，可以使用这个模式。

```text
/theoretical-economics-claude-skill "
mode: manuscript_skeleton_only

Here are my model, propositions, and proof sketches:
[粘贴已有内容]

Please organize them into a theoretical economics working paper skeleton.
"
```

---

## 工作流

pAI-Econ-claude 使用一个分阶段、可回溯的人机协作流程。

**关于 Stage 2a — Empirical Reality Check（现实背景校验）：**

在文献定位完成后、进入理论建模之前，pipeline 会先执行一次最小必要的现实背景校验（Stage 2a），并通过 **Gate 1b（Reality Fit Gate）** 进行把关。

这一步的目的是：在模型结构确定之前，检查用户描述的市场结构、制度情境或群体差异，是否与拟采用的理论模型家族的事实性假设相匹配。具体包括：

- 市场集中度是否支持"单一主导企业 + 原子化 fringe"结构，还是实际上是寡头市场？
- 是否有重要的战略竞争者被忽视？
- 产品是否被错误地当成同质品？
- 约束条件是否被错误识别（如分销渠道约束被写成生产产能约束）？
- 城乡、地区或群体差异的声明是否有公开数据支持？

Gate 1b 的三种结果：
- **PASS**：事实性假设与现实证据匹配，直接进入 Stage 3。
- **CONDITIONAL PASS (REFRAME)**：部分假设无法验证，但模型仍可继续，前提是论文明确将研究情境描述为"风格化假想市场"，而非声称描述具体现实市场。
- **FAIL (REROUTE)**：核心假设与现实数据矛盾，须先回到 Stage 1 修正研究问题，或重新在 Stage 3b 选择更合适的典范模型家族。

**关于 Stage 7b — Numerical Simulation（数值模拟与计算示例，可选模块）：**

> Numerical simulation is optional and runs only after explicit user approval. When selected, the workflow produces reproducible code, machine-readable results, and figures in both PNG and PDF formats. Numerical evidence is used for verification, counterexample search, and illustration, not as a substitute for formal proof.
>
> 数值模拟是完全可选的，只有在用户明确批准后才会运行。一旦选择运行，工作流会产出可复现代码、机器可读结果，以及 PNG 和 PDF 双格式图形。数值证据用于公式核验、反例搜索和机制示例，**不能替代形式化证明**。

Stage 7（Proof Sketch）完成后，pipeline 一定会在 **HiL-N1** 停下来询问用户是否进行数值模拟。完整分支逻辑：

```text
Stage 7 — Proof Sketch (+ Gate 4)
  → 询问用户是否进行数值模拟（HiL-N1）
      NO        → 不创建任何数值产物，直接进入 Stage 8
      PLAN ONLY → 只生成 numerical_simulation_plan.md，不执行任何代码，暂停等待
      CUSTOM    → 先收集用户的模拟需求（命题、变量、基准参数、参数范围、
                  坐标轴、模拟类型、图形格式）→ 生成计划
      YES       → 生成计划
  → 用户批准计划（HiL-N2 —— 未选择 APPROVE PLAN 前禁止执行任何代码）
  → 生成代码 → 运行模拟 → 保存机器可读 CSV 结果
  → 生成 PNG 和 PDF 图形
  → Gate 4b — Numerical Integrity Gate（数值完整性门）
  → 人工审阅数值结果（HiL-N3）
  → Stage 8 — Counterexample Finder（带数值交接信息）
```

每个参数都必须分类（理论归一化 / 有实证依据 / 示例性 / 用户指定）；每个数值结果都必须带认识论标签（如 `NUMERICALLY VERIFIED FOR SPECIFIED PARAMETERS`、`COUNTEREXAMPLE FOUND`、`NOT A PROOF`）；图形只有在用户于 HiL-N3 明确选择 `USE FIGURES IN MANUSCRIPT` 后才能进入论文（授权后默认在正文加入 1–2 张示例图：核心机制/福利图 + 至多一张参数扫描/regime 图，其余图形保留在工作区或附录）。如果数值模拟发现核心命题的反例，原始未修改命题将被禁止进入 Stage 10，直到在 Stage 8 / HiL-6 得到解决。

**关于两种运行模式（v1.4.0 新增）：**

pipeline 支持两种理论构建模式，共用同一套典范模型匹配、假设审计和证明完整性检查。默认的 **Theory Development** 模式行为与既往版本一致。**Empirical Companion** 模式面向实证论文：Stage 0 之后先执行 Stage 0-EC 锁定实证范围，Stage 4 启用 Minimal Model Principle，Stage 6 之后加入 Gate EC 检查实证与理论的对应关系，HiL-5 改为 EMPIRICAL COMPANION CHECKPOINT。上图中的 Stage 0-EC 与 Gate EC 仅在该模式下运行。详见上文的 [运行模式](#运行模式) 一节。

**关于 Gate 6 — Mathematical Review（数学审查门，v1.3.0 新增）：**

`manuscript.tex` 写完之后、编译 PDF 之前，pipeline 会强制运行一次全文数学审查。这个门的动机来自实际观察到的失误模式：均衡方程、一阶条件被包进 `proposition` 环境，当成研究结果呈现。五项检查：

- **陈述分类** — 每个定理类环境（definition / assumption / lemma / proposition / corollary / remark）的标签必须与内容匹配；均衡条件、FOC、恒等式属于模型设定部分，绝不允许标成 Proposition
- **独立重推导** — 每条展示推导（FOC、闭式解、比较静态符号）都先从模型原语独立推一遍，再与稿件逐项对照，避免审查者顺着稿件的错误代数往下读
- **符号一致性** — 符号先定义后使用，一个符号不得指代两个对象
- **命题与证明匹配** — 证明的结论必须恰好是命题的断言，量词必须对得上（"对所有参数成立"的断言只在基准点验证过即判不合格）
- **定义域与边界** — 除零、对非正数取对数、缺失内点条件等

低级错误（误标、不改变任何结论方向的代数笔误）直接改正并回写到上游文件（`candidate_propositions.md`、`proof_sketches.md` 等），全部记录在 `gates/gate-06-math-review.md` 的错误表中；实质性错误（重推导得出相反符号、证明未证得所声称的命题）会暂停 pipeline，按标准 gate 失败协议交研究者决定。审查未通过前禁止编译 PDF。

上游同时增加了两道对应检查：Gate 3 新增陈述分类检查（Check E，在命题生成源头拦截误标），Gate 4 新增证明草图关键代数的独立重推导检查（Check 7）。

**关于声明验证 — Entailment Ledger、验证记录与 Gate 4R（v1.5.0 新增）：**

Gate 4 的 Check 7 与 Gate 6 的 Check M2 都从模型原语独立重推导展示公式，两者都做得称职。从一条已验证的公式，到写在它上面那句带量词的断言，这一步此前没有任何检查。一次实际运行中，外部评审找到的四处数学缺陷，代数全部正确。

v1.5.0 把"验证推导"和"验证声明"拆成两件事，并补上后者：

- **Entailment Ledger**（`prompts/entailment-ledger.md`）— 每条声明跑九条链：L1 必要性、L2 充分性、L3 严格性、L4 符号算术、L5 因子正性、L6 局部到整体、L7 量词顺序、L8 角点覆盖、L9 定义同一性。外加九项支撑与分布清单（密度正性、支撑连通性、门槛内点性、乘积支撑、有限矩、正方差、条件集测度、原子、政策不变性）、十二行按模型家族划分的正则性条件，以及在边界、极限或完备点处取值的声明的可满足性程序。L3、L4、L5 与可满足性都是机械检查，每条声明几分钟，上述四处缺陷全部在这一层被抓住。
- **逐命题验证记录**（`verification_record.json`）— 五种状态：`VERIFIED`、`CONDITIONALLY VALID`、`INVALID`、`NOT VERIFIED`、`NUMERICALLY SUPPORTED`，每种状态写明最低证据要求。声明创建时一律 `NOT VERIFIED`，只有 gate 能提升状态；声明文本一经改动，`claim_text_sha256` 对不上，状态即重置。同一文件内还有 obligation ledger，记录每条未结事项的解除条件与是否阻塞稿件。
- **证明—代码独立**（`prompts/proof-code-independence.md`）— 验证代码不得继承作者实现的分类器和可行域边界；I0–I4 证据分级；每个模型变体各自推导最优性系统与每个约束的绑定条件；网格可用率（usability ratio）与 regime 测试矩阵。
- **Gate 4R（Revision Re-gate）** — 位于 HiL-6 之后、Stage 9 之前，只对文本改过的声明运行 Gate 4 的 Check 1/3/7/8，外加一项检查：把原反例实例代入新假设，确认新假设确实排除了它。没有声明改动时记 `NOT RUN`，不产生成本。此前在 Stage 8 或 HiL-6 改写的声明，第一个读到新措辞的审查者是 Gate 6，也就是流水线的最后一道门。

Stage 8 另外要求对每条 CORE 声明做一次**可执行**反例搜索：数值脚本（实例化模型、逐条检验假设、算出结论）或写出来的符号构造，搜索方向由 Ledger 的 flag 机械映射得到。散文式的"想过了，应该没有反例"不再算完成；`SEARCH NOT PERFORMED` 是允许且必须记录的结果，它把该声明的上限封在 `CONDITIONALLY VALID`。

HiL-5、HiL-N3、HiL-6 三个检查点都显示逐命题状态表、独立性等级、entailment 摘要与未结事项数，附一行必填的 `Checks not performed`，并提供 `SHOW EVIDENCE [P_n]` 查看单条声明的记录与推导。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 280, "nodeSpacing": 28, "rankSpacing": 36}}}%%
flowchart LR
    subgraph PA["&nbsp;(a) Ground the Puzzle · 立题&nbsp;"]
        direction TB
        S0["<b>0 · Intake</b><br/>研究想法摄入"]
        S0EC["<b>0-EC · Empirical Scope Lock</b><br/>实证范围锁定<br/><i>仅 empirical-companion 模式</i>"]
        S1["<b>1 · Puzzle Refinement</b><br/>研究问题精炼"]
        S2["<b>2 · Literature Positioning</b><br/>文献定位与检索计划"]
        S2A["<b>2a · Empirical Reality Check</b><br/>现实背景校验"]
        S0 --> S1
        S0 -.-> S0EC -.-> S1
        S1 -- "HiL-1" --> S2
        S2 -- "Gate 1 · Novelty Risk" --> S2A
    end

    subgraph PB["&nbsp;(b) Construct the Model · 建模&nbsp;"]
        direction TB
        S3["<b>3 · Persona Council</b><br/>理论评审委员会"]
        S3B["<b>3b · Canonical Model Matching</b><br/>典范模型匹配"]
        S4["<b>4 · Model Primitives</b><br/>模型原语与均衡概念"]
        S5["<b>5 · Assumption Audit</b><br/>假设审计"]
        S6["<b>6 · Proposition Generator</b><br/>候选命题"]
        GEC{{"<b>Gate EC</b><br/>实证—理论对齐<br/><i>仅 empirical-companion 模式</i>"}}
        S7["<b>7 · Proof Sketch</b><br/>证明草图"]
        S3 -- "HiL-3" --> S3B
        S3B -- "Gate 2b + 2c · Canonical Fit, Lineage" --> S4
        S4 -- "Gate 2 · ★ HiL-4 硬停：确认均衡概念" --> S5
        S5 --> S6
        S6 -- "Gate 3 · HiL-5" --> S7
        S6 -.-> GEC -.-> S7
    end

    subgraph PC["&nbsp;(c) Stress-test & Communicate · 检验与成文&nbsp;"]
        direction TB
        H7A(["<b>HiL-7a</b> · Lean 形式化验证？"])
        S7A["<b>7a · Formal Verification (Lean)</b><br/>形式化 → ★ 形式化审批（硬停）<br/>→ 有界证明搜索 → 独立审计<br/><i>需另装 Lean + Mathlib</i>"]
        HN1(["<b>HiL-N1</b> · 数值模拟？"])
        S7B["<b>7b · Numerical Simulation</b><br/>计划 → ★ HiL-N2 批准（硬停）→ 代码<br/>→ CSV + PNG/PDF → Gate 4b → HiL-N3"]
        NP["仅生成模拟计划<br/>不执行代码，等待确认"]
        S8["<b>8 · Counterexample Finder</b><br/>反例与边界检查"]
        S9["<b>9 · Economic Interpretation</b><br/>经济学解释"]
        S10["<b>10 · Manuscript Skeleton</b><br/>论文框架 → LaTeX"]
        PDF(["<b>manuscript.pdf</b>"])
        H7A -- "SKIP（默认）" --> HN1
        H7A -. "MAIN / SELECT" .-> S7A -.-> HN1
        HN1 -- "NO（默认）" --> S8
        HN1 -. "YES / CUSTOM" .-> S7B -.-> S8
        HN1 -. "PLAN ONLY" .-> NP
        S8 -- "HiL-6 · Gate 4R（仅重审改动过的声明）" --> S9
        S9 -- "Gate 5 · Economic Meaning" --> S10
        S10 -- "Gate 6 · 数学审查" --> PDF
    end

    PA -- "Gate 1b · HiL-2" --> PB
    PB -- "Gate 4 · Proof Integrity" --> PC

    classDef stage fill:#FFFFFF,stroke:#8D97A8,stroke-width:1.5px,color:#1E2430
    classDef ec fill:#E6F4F2,stroke:#0E7C74,stroke-width:1.5px,stroke-dasharray:5 4,color:#0B5F59
    classDef hil fill:#E8EEFB,stroke:#2F5FB3,stroke-width:1.5px,color:#1F3F7A
    classDef opt fill:#F4F0FB,stroke:#6A4CA8,stroke-width:1.5px,stroke-dasharray:5 4,color:#3E2A6E
    classDef done fill:#23744A,stroke:#1B5C3A,color:#FFFFFF

    class S0,S1,S2,S2A,S3,S3B,S4,S5,S6,S7,S8,S9,S10 stage
    class S0EC,GEC ec
    class H7A,HN1 hil
    class S7A,S7B,NP opt
    class PDF done

    style PA fill:#34527F12,stroke:#34527F,stroke-width:1px
    style PB fill:#5D479612,stroke:#5D4796,stroke-width:1px
    style PC fill:#2F7A5512,stroke:#2F7A55,stroke-width:1px
```

> 实线：默认路径　虚线：可选 / 仅 empirical-companion 模式　连线上的标签：该步之后的质量门（Gate）与研究者检查点（HiL）　★：硬停，须研究者明确批准

---

## 核心阶段

| 阶段 | 名称 | 主要产出 |
|---|---|---|
| 0 | Intake | `research_intake.md` |
| **0-EC** | **Empirical Scope Lock**（仅 empirical-companion 模式） | `empirical_scope.md` |
| 1 | Puzzle Refinement | `research_puzzle.md` |
| 2 | Literature Positioning | `literature_positioning.md` |
| 2a | Empirical Reality Check | `empirical_reality_check.md` |
| 3 | Theory Persona Council | `persona_council.md` |
| 3b | Canonical Model Matching | `canonical_model_match.md` |
| 4 | Model Primitives | `model_primitives.md`（+ empirical-companion 模式下的 `minimality_check.md`、`empirical_theory_map.md`） |
| 5 | Assumption Audit | `assumption_audit.md` |
| 6 | Proposition Generator | `candidate_propositions.md`（+ empirical-companion 模式下的 `scope_notes.md`、完成后的 `empirical_theory_map.md`） |
| 7 | Proof Sketch | `proof_sketches.md` |
| **7a** | **Formal Verification — Lean（可选，须用户明确选择；需额外安装 Lean + Mathlib，见[可选扩展](#可选扩展lean-形式化验证stage-7a)）** | `formalization_audit.md` + `lean_verification_report.md` + `lean_proofs/` + `verification/lean/` |
| **7b** | **Numerical Simulation（可选，须用户明确选择）** | `numerical_simulation_report.md` + `numerical_code/` + `numerical_results/` + `numerical_figures/`（PNG + PDF） |
| 8 | Counterexample Finder | `counterexamples_and_edge_cases.md` |
| 9 | Economic Interpretation | `economic_interpretation.md` |
| 10 | Manuscript Skeleton | `manuscript_skeleton.md` + `manuscript_skeleton.tex` + `manuscript_skeleton.pdf` |

工作区还有两个状态文件：`state.json` 记流水线位置与研究者决定；`verification_record.json` 记逐命题的验证状态与证据，由 Stage 6 创建，Stage 7/7b/8 填字段，Gate 3/4/4b/4R/6 写状态。`state.json → active_propositions` 仍是声明 ID 列表，索引到后者，所以 v1.5.0 之前创建的工作区 `--resume` 照旧可用（没有该文件时，所有声明按 `NOT VERIFIED` 读取）。

Gate 4R 位于 HiL-6 与 Stage 9 之间，只对改过文本的声明运行，没有改动时记 `NOT RUN — no revised claims`，不产生成本。

---

## 理论模型库

pAI-Econ-claude 内置一个 `model_library/`，用于在建模前先匹配经典理论模型家族。

这一步非常重要，因为理论经济学研究不应该从零开始"凭空造模型"，而应先回答：

> 当前研究想法最接近哪个经典模型？  
> 它继承了什么？改变了什么？新增机制在哪里？

### 通用理论模型库

| 模型家族 | 适用问题 |
|---|---|
| Consumer Choice | 消费者选择、效用最大化 |
| Indirect Utility / Expenditure Minimization | 消费者理论中的对偶问题 |
| Discrete Choice / Random Utility | 离散选择、异质偏好 |
| Search Models | 搜索成本、停止规则、信息获取 |
| Costly Information Acquisition | 注意力成本、认知成本、信息处理 |
| Rational Inattention | 有限注意力、信息容量约束 |
| Signaling | 信号传递、教育信号、质量信号 |
| Screening | 逆向选择下的机制设计 |
| Moral Hazard | 隐藏行动、激励合同 |
| Adverse Selection | 柠檬市场、质量不可观测 |
| Hotelling / Product Differentiation | 产品差异化、空间竞争 |
| Disclosure / Persuasion | 信息披露、贝叶斯劝说 |
| Mechanism Design | 显示原理、激励相容 |
| Matching Models | 双边匹配、分配市场 |
| Matching with Cutoffs | 录取分数线、门槛出清、配额分配 |
| Social Learning | 羊群行为、信息瀑布 |
| Dynamic Optimization | Bellman 方程、生命周期选择 |
| OLG / Life-Cycle Models | 代际模型、生命周期投资 |
| Principal-Agent | 委托代理、合同设计 |
| General Equilibrium | 竞争均衡、市场出清 |
| Political Economy | 投票、集体选择、制度设计 |

---

### 产业组织专题库

| 模型家族 | 适用问题 |
|---|---|
| Oligopoly Competition | Cournot 数量竞争、Bertrand 价格竞争、Stackelberg 先动优势 |
| Entry Deterrence | 限制性定价、产能承诺、进入阻止与进入容纳 |
| Two-Sided Markets / Platforms | 双边市场定价、网络效应、平台竞争 |
| Price Discrimination | 一二三度价格歧视、版本化、市场细分 |

---

### 国际贸易专题库

| 模型家族 | 适用问题 |
|---|---|
| Comparative Advantage / Ricardian | 比较优势、贸易专业化分工、技术差异驱动贸易 |
| Heckscher-Ohlin | 要素禀赋与贸易模式、Stolper-Samuelson、Rybczynski、要素价格均等化 |
| New Trade Theory / Krugman (1980) | 产业内贸易、规模经济、品种效应、本土市场效应 |
| Melitz (2003) — Firm Heterogeneity | 企业异质性、出口门槛、选择效应、贸易的生产率重配置收益 |

---

### 人力资本与劳动经济学专题库

针对人力资本、教育、劳动市场、自动化和 AI 影响，Skill 还内置了专题模型库（均为具备均衡概念和可证命题的结构理论模型）。

| 模型家族 | 适用问题 |
|---|---|
| Becker Human Capital | 一般与专用人力资本投资 |
| Ben-Porath Model | 生命周期人力资本积累 |
| Roy Model | 部门选择、职业选择、比较优势 |
| Cunha-Heckman Skill Formation | 技能形成、早期投资、动态互补 |
| Technology of Skill Formation | 技能生产函数（CES） |
| Self-Productivity & Dynamic Complementarity | 技能形成的自我生产性与动态互补性 |
| Early Childhood Investment | 早期儿童发展投资与最优政策 |
| Intergenerational Transmission | 人力资本代际传递 |
| Education under Credit Constraints | 信贷约束下的教育选择 |
| Occupational Choice & Comparative Advantage | 职业选择与比较优势 |
| Compensating Differentials | 职业风险与非货币属性的补偿性差别；工资管制下的转嫁 |
| Cobweb Supply Lags | 长训练周期职业的进入动态、预期与周期 |
| Acemoglu-Restrepo Task-Based Framework | 任务型生产、自动化与新任务 |
| Automation Displacement / Reinstatement | 替代效应、恢复效应、新任务创造 |
| Human Capital Adaptation to AI | AI 冲击下的人力资本调整 |
| Directed Technical Change / SBTC | 定向技术进步与技能偏向技术变迁 |

---

## 质量控制 Gates

Skill 内置多个质量门，用来避免"看起来像理论，其实没有理论贡献"的问题。

| Gate | 名称 | 检查内容 | 失败后建议 |
|---|---|---|---|
| Gate 1 | Novelty Risk | 问题是否可能已被文献回答 | 回到研究问题精炼 |
| Gate 2b | Canonical Fit | 模型家族是否匹配，是否只是经典模型换名 | 回到典范模型匹配 |
| Gate 2c | Theory Lineage | 是否明确理论祖先、继承内容和新增机制 | 回到典范模型匹配 |
| Gate 2 | Model Coherence | 模型原语、时序、信息结构是否一致 | 回到模型原语 |
| Gate 3 | Non-triviality | 命题是否非平凡，是否只是从假设直接推出 | 回到假设或命题 |
| Gate 4 | Proof Integrity | 证明草图是否诚实标注缺口；关键代数（FOC、闭式解、比较静态符号）是否通过独立重推导验算；Check 8 蕴含检查：九条链、支撑与分布清单、假设集可满足性 | 回到命题或证明 |
| Gate 4b | Numerical Integrity（可选；仅当 Stage 7b 运行后） | 公式—代码一致性、可复现性、参数透明度、数值稳健性、结果完整性、认识论标签 | 回到 Stage 7b（修代码/参数）或 Stage 6（修改命题） |
| Gate 4R | Revision Re-gate（HiL-6 之后、Stage 9 之前；只查改过文本的声明） | 修订是否被登记为修订（新 ID、状态重置）、新陈述的假设用量与蕴含检查、改动过的代数重推导、原反例是否被新假设真正排除、CORE 声明是否仍有针对新文本的反例搜索 | 回到 Stage 8（修订本身不对）或 Stage 6（声明需重述） |
| Gate 5 | Economic Meaning | 经济解释是否超过形式结果 | 回到经济学解释 |
| Gate 6 | Mathematical Review（manuscript.tex 写完后、编译 PDF 前） | 陈述分类是否正确（均衡条件、FOC 不得标成 Proposition）、逐条独立重推导、符号一致性、证明与命题是否匹配、定义域与边界情形；Check M6 以稿件印出的措辞重跑蕴含检查 | 低级错误直接改正并回写到上游文件；实质性错误回到命题（Stage 6）或证明（Stage 7） |
| Gate EC | Empirical–Theory Alignment（仅 empirical-companion 模式；Stage 6 与 Gate 3 之后） | 命题是否都对应实证结果、target hypotheses 是否都能推出、是否存在多余机制、假设是否超出实证论文所需、heterogeneity 命题是否对应实证 interaction、mechanism 命题与 mechanism test 是否测量同一对象 | 回到命题（EC1/EC2/EC5）、模型原语（EC3/EC4）或典范模型匹配（EC6） |

Gate 失败不会被自动隐藏，也不会被包装成通过。Skill 会明确输出：

- failure reason
- severity
- recommended loopback stage
- whether a human override is possible

### 客观 FAIL 触发条件（v1.5.0）

各 gate 原有的"WARNING 条数 → 判定"算术由同一个 agent 提出发现、又由它数条数，v1.5.0 在其上加了十二条与条数无关的客观触发条件。**任一条触发期间，不得给出高于 FAIL 的判定。**

| ID | 触发条件 | 适用 gate |
|---|---|---|
| FT-1 | 某条声明的 Entailment Ledger 有任一链返回 `FAIL` | 3, 4, 4R, 6 |
| FT-2 | 声明与本门自己验算出的表达式相矛盾 | 4, 4R, 6 |
| FT-3 | 存在满足声明全部前提的有效反例 | 4, 4b, 4R, 6 |
| FT-4 | 在用声明的假设集 `INFEASIBLE_AT_STATED_POINT` | 3, 4, 4R, 6 |
| FT-5 | CORE 声明的 `undeclared_but_used` 非空（假设洗白） | 4, 4R |
| FT-6 | 结论依赖的支撑清单项为 `MISSING` | 3, 4, 4R, 6 |
| FT-7 | 验证者与作者实现在任一网格点上的约束绑定状态不一致 | 4b |
| FT-8 | `usability_ratio < 0.5`，或存在无法由模型推出的网格排除规则 | 4b |
| FT-9 | 用 I3 或 I4 级独立性充当 `VERIFIED` 的证据 | 4, 4b, 4R, 6 |
| FT-10 | `VERIFIED` 或 `CONDITIONALLY VALID` 的声明依赖一条 `CONJECTURE` | 4, 4R, 6 |
| FT-11 | 证明只立住了比陈述更弱的结论，严格性亦算在内 | 6 |
| FT-12 | 文本已改（`claim_text_sha256` 变化）却仍挂着高于 `NOT VERIFIED` 的状态 | 4, 4R, 6 |

### 五类不可降级发现

数学矛盾（ND-1）、有效反例（ND-2）、约束分类错误（ND-3）、缺失承重证明（ND-4）、假设集不可满足（ND-5）。研究者仍然掌握最终处置权，被取消的是"发现自行消失"这个选项：对不可降级发现，`PROCEED WITH CAVEAT` 只在把该发现写进稿件对应结果处的那个版本中可用。

### 降级记录与未结事项

某个 gate 命中了 FAIL 触发条件却判断不应 FAIL 时，必须按名记入 `fail_conditions_hit`（无论后续是否降级）、写明降级理由，并等研究者 `APPROVE DOWNGRADE` 或 `REVERSE DOWNGRADE`；未获批准的降级禁止该声明进入稿件。每条 WARNING、每个 ledger `GAP`、每项 CONDITIONAL PASS 附带条件都写入 obligation ledger；**每个 gate 在跑自己的检查之前，先读完所有未结事项，逐条记 `DISCHARGED`（附证据路径）或 `STILL OPEN`。** 补救措施做过了并不等于事项已结，解除需要的是"该补救确实堵住了当初那个洞"的证据。

---

## 人类在环检查点

理论经济学中的关键判断不应由 agent 自动决定。因此 Skill 设置了多个必须由研究者确认的节点。

| 检查点 | 位置 | 研究者需要决定 |
|---|---|---|
| HiL-1 | Puzzle Refinement 后 | 是否接受研究问题 |
| HiL-2 | Literature Positioning 后 | 是否接受文献定位 |
| HiL-3 | Persona Council 后 | 是否接受理论评审结论 |
| HiL-4 | Model Primitives 后 | 确认均衡概念；这是硬停点 |
| HiL-5 | Proposition Generator 后 | 选择哪些命题进入后续分析；在 empirical-companion 模式下改为 EMPIRICAL COMPANION CHECKPOINT，展示 empirical result → model mechanism → proposition → hypothesis 的对应关系，选项为 APPROVE / EDIT / RETURN TO MODEL。附逐命题验证状态表与 `SHOW EVIDENCE [P_n]` |
| HiL-N1 | Proof Sketch 后 | 是否进行数值模拟（YES / NO / PLAN ONLY / CUSTOM）——Stage 7b 绝不默认运行 |
| HiL-N2 | 数值模拟计划生成后 | 批准模拟计划与参数设计——未批准前禁止执行任何代码 |
| HiL-N3 | 模拟执行 + Gate 4b 后 | 接受/修改数值结果；决定图形是否允许进入论文。附每条结果的认识论标签、独立性等级、网格可用率与已测 regime 数 |
| HiL-6 | Counterexample Finder 后 | 如何处理反例与边界情形。附每条声明的反例搜索结果（FOUND / NONE FOUND / NOT PERFORMED），并在选择前说明：每一种处置都会生成一条新声明，随后由 Gate 4R 复查 |

其中 **HiL-4 是 hard stop**。均衡概念，例如 Nash、SPE、BNE、PBE、competitive equilibrium 等，必须由研究者确认后才能进入下一阶段。

自 v1.5.0 起，凡报告 gate 判定的检查点（HiL-5、HiL-N3、HiL-6）都附一个由 `verification_record.json` 生成的证据块。三条规则让它可读：空列按空列打印（`—` 表示该字段为 null，这本身是信息）；`Checks not performed` 是必填行，不是可省略项；`SHOW EVIDENCE [P_n]` 只读、可重复，让研究者查一条声明而不必翻遍 gate 文件。

此外还有两处硬停：任一声明落到 `INVALID`，在发现它的那个 stage 或 gate 立即停下；进入 Stage 10 时仍有 CORE 声明停在 `NOT VERIFIED`，在写 `manuscript.tex` 之前停下，给出五个处置选项（证明 / 弱化 / 降为 conjecture / 删除 / 在稿件中披露缺口）。

---

## 五个理论评审 Persona

在 Persona Council 阶段，Skill 会模拟五类理论经济学评审者进行两轮讨论。

| Persona | 关注点 |
|---|---|
| Mechanism Theorist | 机制是否清楚、有趣、非平凡 |
| Mathematical Referee | 模型是否可形式化，证明是否可能成立 |
| Economic Intuition Referee | 结果是否有真正经济学含义 |
| Journal Positioning Referee | 更像投向哪个理论或应用理论期刊 |
| Brutal Skeptic | 最强反对意见是什么 |

Brutal Skeptic 的职责是攻击项目。如果一个想法能经受住这个 persona 的质疑，才更值得继续推进。

---

## 输出结构

每次运行的产出统一存放在 `Exploration/` 目录下，按项目编号和模型简写命名。

自 2026 年 7 月 9 日起，`Exploration/` 整体列入 `.gitignore`：新项目工作区和生成的稿件默认只保留在本地，不会随仓库提交。如需公开某个项目，手动执行：

```bash
git add -f Exploration/Project_NNN_<Name>/
```


```text
Exploration/
└── Project_NNN_<ModelAbbrev>/        ← 例：Project_001_HumanCapitalAutomation
    ├── state.json
    ├── verification_record.json        ← 逐命题状态与证据（Stage 6 起）
    ├── verification/
    │   ├── derivations/                ← 每条重推导声明一个文件：写过程，不写结论词
    │   ├── numerical/                  ← 最优性系统、独立重实现
    │   └── counterexamples/            ← 反例搜索脚本与找到的实例
    ├── initial_context/
    │   └── hypothesis.md
    ├── outputs/
    │   ├── research_intake.md
    │   ├── empirical_scope.md                 ← Stage 0-EC：仅 empirical-companion 模式
    │   ├── research_puzzle.md
    │   ├── literature_positioning.md
    │   ├── persona_council.md
    │   ├── canonical_model_match.md
    │   ├── model_primitives.md
    │   ├── minimality_check.md                ← Stage 4/6：仅 empirical-companion 模式
    │   ├── empirical_theory_map.md            ← Stage 4/6：仅 empirical-companion 模式
    │   ├── assumption_audit.md
    │   ├── candidate_propositions.md
    │   ├── scope_notes.md                     ← Stage 4–8：仅 empirical-companion 模式
    │   ├── proof_sketches.md
    │   ├── numerical_simulation_decision.md   ← Stage 7b（可选）：HiL-N1 决策记录
    │   ├── numerical_simulation_plan.md       ← Stage 7b（可选）：PLAN ONLY / CUSTOM / YES
    │   ├── parameter_definitions.md           ← Stage 7b（可选）：参数分类表
    │   ├── numerical_simulation_report.md     ← Stage 7b（可选）：批准执行后生成
    │   ├── numerical_code/                    ← Stage 7b（可选）：可复现 Python 脚本
    │   ├── numerical_results/                 ← Stage 7b（可选）：机器可读 CSV 结果
    │   ├── numerical_figures/                 ← Stage 7b（可选）：图形，PNG + PDF 双格式
    │   ├── counterexamples_and_edge_cases.md
    │   ├── economic_interpretation.md
    │   ├── manuscript_skeleton.md
    │   ├── manuscript_skeleton.tex   ← LaTeX 源文件（pdflatex + Computer Modern）
    │   └── manuscript_skeleton.pdf   ← 学术排版 PDF（pdflatex + Computer Modern）
    ├── gates/
    │   ├── gate-01-novelty-risk.md
    │   ├── gate-02b-canonical-fit.md
    │   ├── gate-02c-theory-lineage.md
    │   ├── gate-02-model-coherence.md
    │   ├── gate-03-non-triviality.md
    │   ├── gate-04-proof-integrity.md
    │   ├── gate-04b-numerical-integrity.md    ← Stage 7b（可选）：仅当模拟运行后
    │   ├── gate-04r-revision-regate.md        ← HiL-6 之后：只查改过文本的声明
    │   ├── gate-05-economic-meaning.md
    │   ├── gate-06-math-review.md             ← manuscript.tex 写完后、编译前
    │   └── gate-ec-empirical-alignment.md     ← Stage 6 之后：仅 empirical-companion 模式
    └── logs/
        └── stage-log.md
```

---

## 设计原则

### 1. 人类在环，而不是全自动研究

理论经济学研究中的核心判断，例如研究问题是否有意义、均衡概念是否合适、命题是否值得推进、反例是否致命，必须由研究者决定。

AI 可以辅助生成、审查和反驳，但不应替代研究者做不可逆判断。

---

### 2. 先匹配经典模型，再构造新模型

Skill 在正式定义模型原语之前，会先经过 **Canonical Model Matching**。

这一步强制回答：

- 最接近的经典模型是什么？
- 当前模型继承了哪些结构？
- 新增机制是什么？
- 新结果是否不可由经典模型直接推出？

这可以减少"经典模型换皮"的风险。

---

### 3. 诚实标注不确定性

Proof Sketch 阶段不会把草图包装成严格证明。每个证明步骤会被标注为：

- `SOLID`
- `PLAUSIBLE`
- `GAP`
- `FALSE_RISK`

这使研究者可以清楚看到哪些地方已经比较稳，哪些地方还只是 conjecture-level。

---

### 4. 主动寻找反例

Stage 8 专门寻找反例和边界情形，包括：

- 2-agent case
- 2-period case
- binary-action case
- corner solution
- alternative equilibrium
- violation of key assumptions

这一步的目标是尽早发现模型可能失败在哪里。它不负责让模型更好看。

每条 CORE 声明另有一次**必做的可执行搜索**：数值脚本（在显式参数点实例化模型、逐条检验每个前提、算出结论）或写出来的符号构造，方向由 Entailment Ledger 的 flag 决定（L3 flag → 构造等号成立的配置；S2 `MISSING` → 在支撑中挖一个洞）。这条要求来自一次实际运行：九次散文式尝试对某条命题得出 ROBUST，而一个七行脚本就把它推翻了。`SEARCH NOT PERFORMED` 允许出现、必须记录，并把该声明封在 `CONDITIONALLY VALID` 以下。

---

## 可选扩展：Lean 形式化验证（Stage 7a）

Stage 7a 是整条流水线里唯一需要**额外安装软件**的环节，默认关闭。不装 Lean 的话，其余 10 个 stage、所有 gates、两种运行模式全部照常工作。

### 开始之前：先想清楚要不要用

**pipeline 不会替你安装任何东西。** 启用 Stage 7a 前，你需要在本机自己准备好一整套 Lean 环境：

| 组件 | 作用 | 备注 |
|---|---|---|
| **elan** | Lean 版本管理器 | 官方安装脚本 |
| **Lean 4** | 定理证明器内核 | 版本由项目的 `lean-toolchain` 固定 |
| **Lake** | Lean 的构建工具 | 随 Lean 一同安装 |
| **Mathlib** | 数学库，提供实数、求和、单调性、凸性等全部引理 | **必须已完整构建或已下载好 cache** |

Mathlib 那一行是重点。没有它，Lean 内核虽然能跑，但经济学命题里的每一步不等式都得从集论公理重建，不具备可操作性。

**时间与空间成本（本仓库实测，Windows 11）：**

| 项 | 实测值 |
|---|---|
| Mathlib 及依赖的磁盘占用 | 约 **7 GB** |
| 首次准备 Mathlib（下载 cache） | 数十分钟起，取决于网络 |
| 首次准备 Mathlib（从源编译） | 数小时，不建议 |
| 导入完整 Mathlib 的单次 Lean 调用 | 约 **35 秒** |
| 针对性导入的单次 Lean 调用 | 约 **15 秒** |
| 一次 Stage 7a 的 Lean 时间上限 | 默认 600 秒 |
| 形式化 + 找引理 + 改证明的生成时间 | 另计，通常远超 Lean 自身耗时 |

换句话说：一条命题跑完 Stage 7a，典型量级是**半小时到数小时**。首次配环境的时间要再加上去。

**这些情况值得用：**

- 某条命题是论文的核心，而你对它的"严格""必要条件"不太有底
- 命题能用有限和、单调性、不等式表达
- 你打算投稿，希望至少一条关键命题有机器检查过的证明

**这些情况别用：**

- 还在探索阶段，命题本身还会大改（形式化成本会白费）
- 命题涉及值函数不动点、包络定理、测度论条件、分布假设（形式化成本压过收益）
- 你只想快速拿一份论文框架
- 你不愿意花 7 GB 磁盘和首次数十分钟的配环境时间

跳过它没有任何惩罚。HiL-7a 检查点会问你，选 SKIP 就记一条 `NOT_ATTEMPTED` 继续跑，所有声明保持原有状态。

### 为什么引入 Lean

本仓库记录过的失败模式是：推导本身正确，而命题陈述并不由推导得出。重新推一遍公式抓不到这种错误。Lean 抓得到：内核不接受漏掉前提、跳过分支、或者只证了弱不等式却写成严格不等式的证明。

### Lean 能验证什么

- 比较静态的符号与严格性
- 最优解的存在性与唯一性
- 参数阈值
- 凹性、凸性、单调性
- 不等式与均衡条件
- 福利排序
- 一个你不确定是否站得住的"严格"

### Lean 不能验证什么

- 形式化后的命题是否真的等于论文里的命题
- 经济学假设是否合乎现实
- 模型是不是对的模型
- 结论是否有意思、是否新颖

右边这一栏正是为什么 Stage 7a 在任何证明搜索之前设有人工审批关口，以及为什么 `VERIFIED` 的定义针对**已批准的形式化命题**而非论文本身。

### 本地环境配置

需要 [elan](https://github.com/leanprover/elan)，以及一个**已经下载并编译好 Mathlib** 的 Lake 项目。本工具**借用**那个项目的 Mathlib 编译结果：不下载 Mathlib、不编译 Mathlib、不写入该项目、不改全局工具链。

三种发现方式，先命中者生效，不硬编码任何个人路径：

```bash
# 1. 环境变量
export PAI_ECON_LEAN_PROJECT=/path/to/your/mathlib-project

# 2. 配置文件：复制 lean_verification/lean_env.example.json 为 lean_env.json（已 gitignore）

# 3. 自动探测常见位置（~/econ_proofs、~/lean_proofs 等）

# 验证
python lean_verification/runner/lean_verify.py env-check
```

没有现成项目时：

```bash
elan toolchain install leanprover/lean4:v4.37.0-rc2
mkdir mathlib-project && cd mathlib-project
lake +leanprover/lean4:v4.37.0-rc2 new . math
lake exe cache get      # 下载预编译 Mathlib，不要自己从源码编译
lake build
```

约需 5–8 GB（本仓库实测的 provider 项目为 7 GB）。`lake exe cache get` 是关键一步，从源码编译 Mathlib 要几个小时。

### 如何选择待验证命题

一次一个，选最重要且可行的那个。适合：比较静态、最优解存在性与唯一性、参数阈值、凹凸性、单调性、不等式、均衡条件、福利排序。不适合：整篇论文、完整动态规划、简单代数恒等式（验了也说明不了什么）。

完整命题超出能力时，可以验证有实质经济含义的子命题，**但必须写明验证范围**。把子命题的验证成功报告为命题的验证成功，正是这套机制要防的那件事。

### 如何调整证明预算

| 控制项 | 默认 | 参数 |
|---|---:|---|
| 每次 Stage 7a 的命题数 | 1 | `--max-claims` |
| 每命题证明尝试次数 | 5 | `--max-attempts-per-claim` |
| 单次 Lean 调用 wall-clock | 120 秒 | `--lean-timeout` |
| Mathlib 检索预算 | 120 秒 | `--mathlib-search-budget` |
| Stage 7a 总时间 | 600 秒 | `--step-budget` |
| 连续同类错误 | 2 | `--max-identical-errors` |
| 超预算后自动重启 | 0 | 不可调 |

预算计数持久化在 `verification/lean/lean_budget.json`，在子进程启动前写盘，重启 agent、恢复流水线、开新 subagent 都不会重置。提高预算需要授权记录：

```bash
python lean_verification/runner/lean_verify.py budget --workspace <W> --extend \
  --max-attempts-per-claim 8 --authorized-by "human:<name>" --reason "<理由>"
```

不带 `--authorized-by` 会被拒绝。提高预算是研究者的决定，并按研究者的决定记录。

**关于超时取值：** `import Mathlib` 每次调用约 35 秒，精确导入约 15 秒。120 秒默认值是一个非平凡证明能喘气的下限；低于 60 秒，连正确的证明都会在加载阶段超时。

### 各验证状态的含义

| 状态 | 含义 |
|---|---|
| `VERIFIED` | 经人工批准的形式化命题已证明，完整性与公理检查通过 |
| `FORMALIZATION_REVIEW_REQUIRED` | Lean 证明通过，形式化尚未经人工确认 |
| `INCOMPLETE` | 证明未完成 |
| `BUDGET_EXHAUSTED` | 达到尝试次数、时间或无进展上限 |
| `ASSUMPTION_REVIEW_REQUIRED` | 可能需要修改模型假设 |
| `COUNTEREXAMPLE_FOUND` | 找到有效反例 |
| `INTEGRITY_CHECK_FAILED` | 命题锁定、公理或其他完整性检查失败 |
| `ENVIRONMENT_UNAVAILABLE` | Lean 或 Mathlib 不可用 |
| `NOT_ATTEMPTED` | 用户未选择 Lean 验证 |

`VERIFIED` 只表示一件事：已批准的形式化命题有 Lean 证明，且公理依赖干净。它**不**表示经济学模型正确、假设符合现实、所有命题都已验证、理论有创新性，或模型有实证解释力。

### 未完成验证时如何继续研究

不阻塞。记录状态，继续 Stage 7b 和 Stage 8。声明保持原有状态。Lean 没证出来不代表命题是错的。

反过来，Stage 7a 若发现反例、数学矛盾或假设变化，交由原有 quality gates 处理。Stage 7a 是可选的，它的发现不是可选的。参数域内的反例仍然触发 FT-3 和不可降级类 ND-2。

### 完整性保障如何工作

**命题锁定，两套机制。** SHA-256 哈希锁覆盖 `ModelDefinitions.lean`、`ApprovedStatements.lean`、每条命题正文、环境（工具链与 Mathlib 版本）和批准记录，用于**检测**批准后的改动。类型锁用于**阻止**偷换：每个目标是一个 `Prop` 定义，证明必须居留其中，`VerificationAudit.lean` 再用 `example : P1_stmt := P1` 复查一遍。去掉前提、固定参数、把 `∀` 改成 `∃`、把 `<` 放松成 `≤`，都产生不同的 `Prop`，被偷换的证明通不过类型检查。单靠哈希比看起来弱：文件可以在证明基于别的东西建好之后，再改回批准时的字节。

**编译成功不是证据。** 对于定理依赖 `sorry` 的文件，Lean 退出码是 **0**，缺口只是一条 warning。本仓库实测过：目标定理的辅助引理在另一个单独编译的模块里写 `sorry`，导入它的文件退出码 0、没有 warning、被扫描的文件里也没有 `sorry` 字样，只有 `#print axioms` 抓到了，返回 `sorryAx`。所以审计从不相信退出码。

**超时是真的。** wall-clock 上限由 Python 强制，不是靠 `maxHeartbeats`（后者约束的是推导工作量而非时间，而且文件在推导开始前卡住它也帮不上）。Windows 上子进程放进带 `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` 的 Job Object，并且直接调用 Lean 而不经过 `lake`。两点都重要：实测对 `lake env lean` 进程执行 `taskkill /F /T`，会遗留占用约 3 GB 的 `lean.exe` 孤儿进程。

### 自动化硬约束与仅靠 Agent 遵循的软约束

**代码强制（硬）：** 单次 Lean 调用超时；每命题尝试次数、阶段总时间、无进展提前终止；预算跨 agent 重启存活；提高预算需授权；锁定文件改动被检测；命题偷换被类型检查阻止；`sorry` / `sorryAx` / 未批准公理被拒绝；`maxHeartbeats 0` 与超限值被拒绝；每次调用强制 `autoImplicit false`；自我批准无法达到 `VERIFIED`；环境失败不消耗预算。

**仅靠 Agent 遵循（软）：** 模型无法中断自己的 token 生成，预算在每次 Lean 调用和每次改证明之前检查，所以预算耗尽会在下一个检查点停住，而不是句子中间；不绕过预算直接调 `lean`/`lake`（仓库提供 `PreToolUse` hook 拦截，未安装 hook 时这只是约定）；形式化是否忠实于论文（没有脚本能检查，这正是人工关口的职责）；`--approved-by "human:..."` 是否对应真实批准（调用方的断言，逐字记录以供审计）；每次只验一个命题；Mathlib-first 的检索顺序。

详见 `lean_verification/README.md` 与 `prompts/07a-formal-verification.md`。

---

## 项目结构

```text
pAI-Econ-claude/
├── SKILL.md                              # 流水线编排：阶段路由、Gate 逻辑、HiL 协议
├── CLAUDE.md                             # 项目级规则（文献验证要求、PDF 格式标准等）
├── README.md                             # 中文说明（本文件）
├── README_EN.md                          # 英文说明
├── THEORETICAL_ECON_MIGRATION_PLAN.md    # 从 pAI/MSc 迁移的设计记录
├── LICENSE
├── .claude/
│   └── commands/
│       ├── theoretical-economics-claude-skill.md  # slash command 入口（默认模式）
│       └── mode.md                                # /mode <模式名> 入口
├── lean_verification/                    # Stage 7a：可选的 Lean 形式化验证
│   ├── README.md                         # 环境配置、用法、故障排查
│   ├── lean_env.example.json             # 复制为 lean_env.json（已 gitignore）指向一个 Mathlib 项目
│   ├── runner/
│   │   ├── lean_verify.py                # CLI：调用 Lean 的唯一合法入口（强制预算）
│   │   ├── econlean_env.py               # 环境发现、LEAN_PATH、工具链解析
│   │   ├── econlean_runner.py            # 单次 Lean 调用：硬 wall-clock 超时、进程树终止
│   │   ├── econlean_budget.py            # 持久化预算、无进展检测
│   │   ├── econlean_lock.py              # 命题锁定：创建与校验
│   │   └── econlean_audit.py             # 完整性审计：公理、类型锁、源码扶描；判定最终状态
│   ├── templates/                        # init 复制到工作区的四个 Lean 文件
│   └── economic_lemmas/                  # 已验证的可复用经济学数学引理
├── model_library/                        # 理论经济学典范模型库（仅结构模型）
│   ├── consumer-choice.md
│   ├── indirect-utility-expenditure-minimization.md
│   ├── discrete-choice-random-utility.md
│   ├── search-models.md
│   ├── costly-information-acquisition.md
│   ├── rational-inattention.md
│   ├── signaling.md
│   ├── screening.md
│   ├── moral-hazard.md
│   ├── adverse-selection.md
│   ├── hotelling-product-differentiation.md
│   ├── disclosure-persuasion-information-design.md
│   ├── mechanism-design.md
│   ├── matching-models.md
│   ├── matching-with-cutoffs.md                  # Azevedo-Leshno (2016)
│   ├── social-learning-information-cascades.md
│   ├── dynamic-optimization-bellman.md
│   ├── overlapping-generations-life-cycle.md
│   ├── principal-agent.md
│   ├── general-equilibrium-basics.md
│   ├── political-economy-collective-choice.md
│   ├── comparative-advantage-ricardian.md
│   ├── heckscher-ohlin.md
│   ├── new-trade-theory-krugman.md
│   ├── melitz-firm-heterogeneity.md
│   ├── dynamic-spatial-general-equilibrium.md    # Kleinman-Liu-Redding (2023)
│   ├── trade-labor-dynamics-china-shock.md       # Caliendo-Dvorkin-Parro (2019)
│   ├── io/
│   │   ├── oligopoly-competition.md
│   │   ├── entry-deterrence.md
│   │   ├── two-sided-markets-platforms.md
│   │   └── price-discrimination.md
│   └── human_capital_and_labor/
│       ├── becker-human-capital.md
│       ├── ben-porath-lifecycle.md
│       ├── roy-model.md
│       ├── cunha-heckman-skill-formation.md
│       ├── technology-of-skill-formation.md
│       ├── self-productivity-dynamic-complementarity.md
│       ├── early-childhood-investment.md
│       ├── intergenerational-transmission.md
│       ├── education-credit-constraints.md
│       ├── occupational-choice-comparative-advantage.md
│       ├── compensating-differentials.md
│       ├── cobweb-supply-lags.md
│       ├── task-based-production-acemoglu-restrepo.md
│       ├── automation-displacement-reinstatement.md
│       ├── human-capital-adaptation-automation-ai.md
│       └── directed-technical-change-sbtc.md
├── settings.json                         # Claude Code 钩子注册（PreToolUse）
├── .claude/hooks/
│   ├── protect-files.sh                  # 产物保护钩子：禁止覆写 hypothesis.md、已记录的验证产物、已锁定的 Lean 命题文件
│   └── guard-lean.sh                     # 拦截绕过 Stage 7a 预算的 lean/lake 直调；保持 provider Mathlib 只读
├── prompts/
│   ├── entailment-ledger.md                   # 蕴含检查：九条链 + 支撑清单 + 可满足性（Gate 3/4/4R/6 共用）
│   ├── verification-record.md                 # 逐命题验证记录的 schema 与状态规则
│   ├── proof-code-independence.md             # 证明—代码独立规则、I0–I4 分级、网格诚实性
│   ├── mode-empirical-companion.md            # empirical-companion 模式契约
│   ├── ec-00-empirical-scope-lock.md          # Stage 0-EC（仅 empirical-companion 模式）
│   ├── ec-empirical-theory-map.md             # 实证—理论映射与 minimality check
│   ├── 00-intake.md
│   ├── 01-puzzle-refinement.md
│   ├── 02-literature-positioning.md
│   ├── 02a-empirical-reality-check.md        # Stage 2a + Gate 1b（现实契合度检查）
│   ├── 03-persona-council.md
│   ├── 03b-canonical-model-match.md
│   ├── 04-model-primitives.md
│   ├── 05-assumption-audit.md
│   ├── 06-proposition-generator.md
│   ├── 07-proof-sketch.md
│   ├── 07b-numerical-simulation.md           # 可选 Stage 7b（须用户明确选择）
│   ├── 08-counterexample-finder.md
│   ├── 09-economic-interpretation.md
│   ├── 10-manuscript-skeleton.md
│   ├── gate-01-novelty-risk.md
│   ├── gate-02b-canonical-fit.md
│   ├── gate-02c-theory-lineage.md
│   ├── gate-02-model-coherence.md
│   ├── gate-03-non-triviality.md
│   ├── gate-04-proof-integrity.md
│   ├── gate-04b-numerical-integrity.md       # 可选 Gate 4b（仅当 Stage 7b 运行后）
│   ├── gate-04r-revision-regate.md           # Gate 4R 修订重过门（HiL-6 之后、Stage 9 之前）
│   ├── gate-05-economic-meaning.md
│   ├── gate-06-math-review.md                # Gate 6 数学审查（编译 PDF 前）
│   └── gate-ec-empirical-alignment.md        # Gate EC（仅 empirical-companion 模式）
├── docs/
│   ├── persona-council.md                # Stage 3 说明
│   ├── mode-empirical-companion.md       # empirical-companion 模式说明
│   ├── mode-empirical-companion-tests.md # 该模式的三项验证测试
│   └── issue-001-pilot-feedback.md       # 试用反馈记录
├── examples/                             # 可用 --task 直接载入的示例输入
│   ├── quickstart-task.txt
│   ├── demo-human-capital-ai-automation.txt
│   ├── demo-nutrition-label-attention.txt
│   ├── demo-ec-clean-companion.txt       # Test EC1 fixture
│   ├── demo-ec-impossible-hypothesis.txt # Test EC2 fixture
│   └── demo-ec-domain-reversal.txt       # Test EC3 fixture
├── templates/
│   ├── state.json
│   ├── verification_record.json          # 逐命题验证记录骨架
│   ├── academic-econ.latex               # 旧版 PDF 模板（已弃用，现直接写 .tex）
│   ├── author_style_guide_econ.md
│   └── author_style_guide_default.md
├── legacy/                               # 原 pAI/MSc 流水线遗留文件（仅存档，非活跃流程）
└── Exploration/                          # 所有项目工作区（自动生成；已列入 .gitignore，
    └── Project_NNN_<ModelAbbrev>/        #   默认不提交，需公开时用 git add -f 手动上传）
```

---

## 适用与不适用

### 适用

- 理论经济学早期构思
- 经典模型扩展
- 机制建模
- 人力资本、劳动经济学、信息经济学、产业组织、行为经济学等理论问题
- 工作论文初步框架
- 命题和 proof sketch 的审查
- 反例与边界情形检查

### 不适用

- 真实数据清洗与实证分析
- 自动完成严格数学证明
- 自动确认文献 novelty
- 自动生成可直接投稿的论文
- 替代研究者做理论判断

---

## Contributing

欢迎围绕以下方向提交改进：

- auction theory、macro、IO、political economy 等专题模型库
- 更严格的 proof integrity gate
- 更丰富的 counterexample templates
- 更多 manuscript PDF 模板样式
- explore mode：多轮理论模型空间探索

基本流程：

```text
1. Fork this repository
2. Edit prompt files, model_library, or SKILL.md routing logic
3. Test on a research hypothesis end-to-end
4. Submit a PR describing what changed and why

若改动涉及 empirical-companion 模式，请同时跑通 `docs/mode-empirical-companion-tests.md` 中的
Test BC（向后兼容）、Test RT（模式路由）和 Test EC1–EC3，并把结果记入该文件末尾的表格。
```

---

## License

MIT License.

Copyright © 2026 Chen Zhu, Xiaolu Wang, Weilong Zhang.

Based on pAI/MSc by Mahmoud Abdelmoneum, Pierfrancesco Beneventano, and Tomaso Poggio.
