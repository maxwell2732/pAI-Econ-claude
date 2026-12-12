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
  <b>A Claude Code Skill for human-in-the-loop theoretical economics research</b><br>
  pAI-Econ-claude bridges empirical findings and theoretical modeling — it helps empirical
  researchers translate economic phenomena, mechanism intuitions, and empirical findings into
  clearer theoretical questions, canonical model references, testable propositions, and auditable
  research frameworks.
</p>

<p align="center">
  <a href="./README.md">中文版本</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#run-modes">Run Modes</a> ·
  <a href="#use-cases">Use Cases</a> ·
  <a href="#model-library">Model Library</a> ·
  <a href="#workflow">Workflow</a>
</p>

> pAI stands for principal Agentic Investigator (Abdelmoneum, Beneventano, & Poggio, 2026).
>
<p align="center">
<a href="https://trendshift.io/repositories/227359?utm_source=trendshift-badge&amp;utm_medium=badge&amp;utm_campaign=badge-trendshift-227359" target="_blank" rel="noopener noreferrer"><img src="https://trendshift.io/api/badge/trendshift/repositories/227359/daily?language=TeX" alt="maxwell2732%2FpAI-Econ-claude | Trendshift" width="250" height="55"/></a>
<a href="https://trendshift.io/repositories/227359?utm_source=trendshift-badge&amp;utm_medium=badge&amp;utm_campaign=badge-trendshift-227359" target="_blank" rel="noopener noreferrer"><img src="https://trendshift.io/api/badge/trendshift/repositories/227359/weekly?language=TeX" alt="maxwell2732%2FpAI-Econ-claude | Trendshift" width="250" height="55"/></a>
</p>

## Authors

**Authors:**

Chen Zhu (China Agricultural University)

Xiaolu Wang (China Agricultural University)

Weilong Zhang (University of Cambridge)

**Last updated:** December 10, 2026

**v1.6.0 — adds Lean formal verification (Stage 7a, optional).** Adds an optional stage between the proof sketch and the counterexample finder: Claude Code formalizes, finds lemmas and repairs proofs; the Lean kernel decides whether a proof holds. Four design goals: Mathlib-first lemma discovery, statement locking, bounded proof search, independent verification. Statement locking is enforced by the type system, so substituting a weaker statement becomes a compile error; a `sorry` is caught by the transitive axiom closure from `#print axioms` rather than by string search; timeouts and process-tree termination are enforced in code. A formalization an agent approved on its own behalf cannot reach `VERIFIED`. **The stage is off by default, and enabling it requires installing Lean + elan + Lake + Mathlib yourself** (about 7 GB of disk, tens of minutes and up for first-time setup); read [Optional Extension](#optional-extension-lean-formal-verification-stage-7a) first. See the [CHANGELOG](./CHANGELOG.md).

**v1.5.0 — reliability bug fix.** Fixes a defect in which the pipeline verified derivations and never verified whether a claim follows from them. Adds three shared check modules (entailment ledger, per-claim verification record, proof–code independence) and Gate 4R, which re-checks any claim whose text a revision changed; twelve objective FAIL triggers and five non-downgradable finding classes across the gates; one required executable counterexample search per CORE claim at Stage 8; a per-claim evidence block at three human checkpoints; and the artifact-protection hook that `settings.json` had registered without the script existing. See the [CHANGELOG](./CHANGELOG.md).

---

## Acknowledgements

This project is inspired by **pAI/MSc** and adapts its research pipeline ideas into a Claude Code Skill for theoretical economics.

Original pAI/MSc:
- Mahmoud Abdelmoneum
- Pierfrancesco Beneventano
- Tomaso Poggio
- MIT + Perseus Labs

Reference:
- [pAI/MSc: ML Theory Research with Humans on the Loop](https://arxiv.org/abs/2604.20622)
- [PoggioAI_MSc GitHub Repository](https://github.com/PoggioAI/PoggioAI_MSc-claude)

**Feedback:  Gin, Luo Zijun**

**Model library contributions: [hayeszhou](https://github.com/hayeszhou)** (spatial DSGE and trade–labor dynamics entries, PR #3)

---

## Overview

**pAI-Econ-claude** is a **human-in-the-loop Claude Code Skill** designed for empirical economists who want to strengthen the theoretical foundations of their research.

It does not attempt to replace the original work of theoretical economists, nor does it claim to automatically discover new theoretical frontiers. Instead, it bridges theory and empirics: helping empirical researchers identify appropriate canonical model families, clarify core economic mechanisms, pinpoint what a model extension adds beyond existing theory, and translate empirical questions into more rigorous theoretical frameworks.

Many empirical papers do not lack data, identification strategies, or estimation results — what is often weak is the theoretical mechanism: Why should this phenomenon hold? Which canonical model does it correspond to? What does adding a new variable change? Are propositions merely implied by assumptions? Do welfare implications extend beyond estimation results?

pAI-Econ-claude provides a structured workflow for these questions. Through canonical model matching, theory lineage checks, model primitive generation, assumption audits, candidate propositions, proof sketches, and counterexample checks, it helps researchers transform an empirical puzzle into a theoretical framework that can be discussed, reviewed, and collaboratively developed.

In short, it is not an AI theoretical economist — it is a theory modeling scaffold for empirical researchers:

> Helping you understand where your empirical findings fit in the theoretical literature, what mechanism is missing, and what questions to bring to a theory collaborator.

---

## What Problem Does It Solve?

The theoretical analysis component of economics research often stalls not at "how to write it" but at much earlier stages:

- Is the research question actually clear?
- Which canonical model tradition does this idea belong to?
- What exactly does the new mechanism add relative to the canonical model?
- Are assumptions too strong — included only to deliver the desired conclusion?
- Are propositions non-trivial, or merely implied by assumptions?
- What are the gaps in proof sketches?
- Do simple counterexamples exist?
- Does the economic interpretation extend beyond the formal results?

**pAI-Econ-claude's role is to make the theory modeling process explicit, documented, and traceable, while preserving human judgment at critical decision points.**

---

## Target Users & Usage Responsibility

### Target Users

This Skill is designed for **junior researchers with foundational training in economic theory**, including:

- Graduate students (Master's or PhD) in economics, management, or related fields
- Assistant professors or postdoctoral researchers whose primary work is empirical but who want to strengthen theoretical mechanisms
- Researchers familiar with microeconomic foundations (utility maximization, equilibrium concepts, information structures)

Using this Skill requires the following baseline competencies:

- Ability to independently judge whether an equilibrium concept (e.g., BNE, SPE, competitive equilibrium) is appropriate for a given research setting
- Ability to assess whether a proposition is non-trivial or merely implied by assumptions
- Ability to evaluate whether a theoretical mechanism has a meaningful correspondence with an empirical identification strategy

**This Skill is not designed for researchers with no background in economic theory modeling.** Users who cannot independently assess the quality of AI-generated model structures and propositions cannot take appropriate academic responsibility for the outputs.

### Usage Responsibility

> **Users bear full responsibility for any work they publish.**

This Skill is an assistive tool. All outputs — including model primitives, propositions, proof sketches, manuscript frameworks, and references — must be independently reviewed by the user before being used for any academic writing or publication purpose.

Specifically:

- **Proof sketches are not formal proofs.** Steps labeled `GAP` or `FALSE_RISK` must be independently derived and verified by the researcher before being written into a paper.
- **References must be independently verified.** Although Stage 2 and the pre-PDF generation step include mandatory web verification nodes, the researcher bears full responsibility for the accuracy of the final published citation list.
- **Theoretical contribution requires researcher judgment.** AI cannot determine whether a proposition has sufficient novelty to meet journal standards — this judgment must be made by the researcher and collaborators based on thorough knowledge of the relevant literature.
- **Model selection requires researcher evaluation.** Canonical Model Matching recommendations are advisory only; the researcher must make the final selection based on their own understanding of the relevant theoretical tradition.

The authors of this project accept no responsibility for the accuracy, originality, or sufficiency of any content generated using this Skill in academic publication.

---

## Quick Start

### Installation

```bash
git clone https://github.com/maxwell2732/pAI-Econ-claude.git
cd pAI-Econ-claude
```

Open Claude Code in that directory — the slash command is immediately available:

```text
/theoretical-economics-claude-skill "Your theoretical economics research idea"
```

Nothing else to install. Numerical simulation (Stage 7b) uses Python's numpy,
scipy and matplotlib, and only when you ask for it.

**One exception:** Lean formal verification (Stage 7a) is off by default, and
enabling it requires installing Lean + elan + Lake + Mathlib yourself (about
7 GB of disk, tens of minutes and up for first-time setup). Read
[Optional Extension: Lean Formal Verification](#optional-extension-lean-formal-verification-stage-7a)
before deciding whether to install it.

---

## Run Modes

pAI-Econ-claude offers two theory-building modes. They share the same canonical matching,
assumption audit, proof integrity, and human-in-the-loop principles.

### 1. Theory Development (default)

Explore and stress-test the theory space: widen the parameter space, look for special cases,
analyze reversals, add mechanisms, search actively for counterexamples, and pursue a broad
theoretical contribution. Suited to standalone theoretical research.

This is what runs when no mode is given, and its behavior is identical to v1.3.0.

### 2. Empirical Companion

> **From empirical results to the smallest theory that can explain them.**

A constrained theory-building mode for empirical papers: formalize the researcher's stated
mechanism with the smallest coherent model and derive hypotheses that map directly onto the
empirical design.

The governing principle:

> **Constrain scope, not rigor.**

The mode narrows the theoretical search space. It does not lower the standard of proof, and
it does not manufacture a conclusion to match a regression coefficient.

| | Theory Development | Empirical Companion |
|---|---|---|
| Research question | May be widened, reframed, generalized | Locked to the researcher's empirical question |
| Model size | Whatever the theory needs | Smallest coherent model that generates the target hypotheses |
| Propositions | Six required types (E/U/C/W/M/B) | One per target hypothesis; extras deferred |
| Counterexample search | Broad, whole parameter space | Declared empirical domain first; outside findings to scope notes |
| Numerical simulation | Offered on its own merits | Offered only on three narrow triggers |
| Novelty requirement | The model should be a theoretical contribution | The model may be an organizing framework for the empirical analysis |
| Extra findings | Enter the main line | Recorded in `scope_notes.md` |

Unchanged in both modes: canonical model matching (Stage 3b, Gates 2b/2c), the assumption
audit (Stage 5), proof integrity (Gate 4), the counterexample battery (Stage 8), the
mathematical review (Gate 6), the citation verification rule, and every human-in-the-loop
stop.

### How to invoke

```text
/mode empirical-companion

My empirical paper finds:

Baseline:
Policy X significantly raises Y.

Mechanism:
X affects Y by relaxing financing constraint M.

Heterogeneity:
The effect concentrates in firms with high initial financing constraints.

Please build a minimal theoretical model that derives hypotheses for the baseline,
mechanism, and heterogeneity results.
```

Equivalent forms:

```text
/mode empirical-companion --task path/to/empirical-brief.txt

/theoretical-economics-claude-skill "
mode: empirical-companion
...
"
```

### The empirical-companion workflow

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

Stage 0-EC parses these fields and writes `outputs/empirical_scope.md`, the scope contract:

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

The empirical question, the baseline result, and the key hypotheses are required. Missing
required fields draw at most three questions, bundled into a single message.

### Artifacts unique to this mode

| File | Written at | Content |
|---|---|---|
| `outputs/empirical_scope.md` | Stage 0-EC | The scope contract; all later stages work inside it |
| `outputs/minimality_check.md` | Stage 4/6 | Every model element mapped to its empirical function; elements with no empirical role are removed |
| `outputs/empirical_theory_map.md` | Stage 4/6 | empirical result → mechanism → primitive → proposition → hypothesis |
| `outputs/scope_notes.md` | Stages 4–8 | Out-of-domain reversals, corner cases, alternative mechanisms, extensions, additional propositions |
| `gates/gate-ec-empirical-alignment.md` | After Stage 6 | The Gate EC verdict |

Entries in `scope_notes.md` are still checked and still recorded. By default they stay out of
the main propositions, the hypotheses, and the manuscript main text. They enter the main text
only when they overturn a target hypothesis, materially affect identification, or the
researcher asks for them.

### Gate EC — Empirical–Theory Alignment

Runs after Stage 6 and Gate 3, before HiL-5. Six checks:

| Check | Question |
|---|---|
| EC1 | Does every main proposition correspond to at least one empirical result? |
| EC2 | Is every target hypothesis derivable from the model? |
| EC3 | Is there any mechanism serving no empirical result? |
| EC4 | Has the model taken on assumptions beyond what the empirical paper needs? |
| EC5 | Does the heterogeneity proposition match the empirical interaction or subgroup analysis? |
| EC6 | Does the mechanism proposition concern the same economic object the mechanism test measures? |

Verdicts use the pipeline's standard vocabulary, PASS / CONDITIONAL PASS / FAIL. EC6 is the
one check that cannot be downgraded: if the paper claims an empirical result tests mechanism
M while the model's M is a different latent object, the gate fails.

### Preserved rigor

**Target hypotheses are targets, not truths.** If the researcher expects `X increases Y` and
the model yields `the sign depends on parameter values`, the pipeline reports that and offers
the minimal sufficient condition:

```text
TARGET HYPOTHESIS NOT DERIVED — H2

What the model actually yields: sign depends on theta
Minimal sufficient condition:   theta > theta*
Economic meaning:               ...
Support:                        EMPIRICAL / THEORETICAL / NONE FOUND

  ACCEPT CONDITIONAL   ADD ASSUMPTION   REVISE EMPIRICS
```

The researcher decides. The pipeline never adopts the condition on its own.

**No assumption laundering.** Monotonicity, convexity, single-crossing, parameter
restrictions, functional forms, and distributional assumptions cannot be introduced quietly
to produce a result matching the regression. Any assumption added after the scope lock is
tagged `ADDED-FOR-TARGET` in `assumption_audit.md`, requires an economic justification that
holds independent of the target it serves, and is checked at Gate EC.

### Manuscript output

Stage 10 produces a theory section sized for an applied paper:

```text
3. Conceptual Framework

3.1 Economic Environment
3.2 Model
3.3 Predictions

Hypothesis 1: Baseline effect
Hypothesis 2: Mechanism
Hypothesis 3: Heterogeneity
```

Target length is 3–5 pages, proofs go to an appendix, there is no boundary-case section, and
no welfare section unless the empirical paper makes a welfare claim.

Full explanation: `docs/mode-empirical-companion.md`. The specification the pipeline
executes: `prompts/mode-empirical-companion.md`.

---

## Use Cases

pAI-Econ-claude supports theoretical ideas at different stages of maturity. You don't need to run the full pipeline every time — choose the entry point that fits your task.

All five entry points below run in the default **Theory Development** mode. For the theory section of an empirical paper, use the **Empirical Companion** mode described in the previous section.

### 1. Model Extension Mode: Extend a Canonical Model with a New Mechanism

Use this mode when you already know the approximate model family and want to add a new mechanism.

Example:

```text
/theoretical-economics-claude-skill "
mode: model_extension

Extend a search model by adding product healthfulness and costly attention to nutrition labels.
Can a front-of-package label increase the probability that consumers choose healthier food?
"
```

The Skill will help you answer:

- Which canonical search model does this idea inherit from?
- What does the new healthfulness mechanism change?
- When will consumers actively check nutrition labels?
- Does reducing information costs necessarily increase purchases of healthy food?
- Are there counterexamples or boundary cases?
- Does this extension have sufficient theoretical contribution?

---

### 2. Phenomenon-to-Model Mode: Match a Theoretical Model to an Economic Phenomenon

Use this mode when you have a phenomenon or mechanism intuition but are unsure which theoretical model to use.

Example:

```text
/theoretical-economics-claude-skill "
mode: phenomenon_to_model

I want to incorporate genetic endowment into a health capital framework.
Genetic endowment affects productivity through childhood environment, health investment,
and human capital formation. Which theoretical model is most suitable?
"
```

The Skill will compare multiple candidate model families, such as:

- Grossman health capital model
- Becker / Ben-Porath human capital investment model
- Cunha-Heckman skill formation framework
- Roy model of comparative advantage
- Lifecycle investment model
- Intergenerational human capital model

It will then recommend a baseline model and explain why others do or do not fit.

---

### 3. Model Critique Mode: Audit an Existing Theoretical Model

If you already have model primitives, assumptions, or propositions, you can ask the Skill to review them like a theory journal referee.

```text
/theoretical-economics-claude-skill "
mode: model_critique

Here is my model setup:
[Paste model primitives, timing, utility function, equilibrium definition, and propositions]

Please audit model coherence, assumptions, non-triviality, proof gaps, and possible counterexamples.
"
```

Key checks include:

- Is the model closed?
- Is the timing clear?
- Is the information structure complete?
- Is the equilibrium concept appropriate?
- Are assumptions included merely to deliver desired conclusions?
- Are propositions non-trivial?
- Are there logical jumps in proof sketches?
- Do simple 2-agent, 2-period, binary-action counterexamples exist?

---

### 4. Full Pipeline Mode: Run the Complete Theory Workflow from a Research Idea

Use the full pipeline when you have only an early-stage idea and want to go from intuition all the way to a paper framework.

```text
/theoretical-economics-claude-skill "
mode: full_pipeline

Investigate whether a principal facing a privately informed agent can achieve first-best efficiency
through a forcing contract when the agent's outside option is type-dependent.
"
```

Full output includes:

- Refined research puzzle
- Literature positioning plan
- Canonical model match
- Model primitives
- Assumption audit
- Candidate propositions
- Proof sketches
- Counterexamples
- Economic interpretation
- Manuscript skeleton (markdown + LaTeX source + academic PDF compiled with pdflatex)

---

### 5. Manuscript Skeleton Only: Generate a Paper Framework

Use this mode when the model, propositions, and main conclusions are reasonably clear and you just need to organize them into a working paper structure.

```text
/theoretical-economics-claude-skill "
mode: manuscript_skeleton_only

Here are my model, propositions, and proof sketches:
[Paste existing content]

Please organize them into a theoretical economics working paper skeleton.
"
```

---

## Workflow

pAI-Econ-claude uses a staged, traceable human-AI collaboration process.

**About Stage 2a — Empirical Reality Check:**

After literature positioning and before entering theoretical modeling, the pipeline runs a minimal empirical reality check (Stage 2a) protected by **Gate 1b (Reality Fit Gate)**. The purpose is to verify — using web search — that the researcher's described real-world context is consistent with the factual requirements of the proposed model structure. Specifically, it checks:

- Does the market's actual concentration data support a "dominant firm + atomistic fringe" structure, or is it actually an oligopoly?
- Are important strategic competitors being omitted?
- Is a differentiated-product market being incorrectly modeled as a homogeneous good?
- Are distribution or regulatory constraints being mischaracterized as production capacity constraints?
- Is there documented evidence for claimed urban-rural, regional, or group differences?

Gate 1b produces three verdicts:
- **PASS**: Factual assumptions match available evidence — proceed to Stage 3.
- **CONDITIONAL PASS (REFRAME)**: Some assumptions are unverified — the pipeline can proceed, but the paper must explicitly describe a *stylized* market rather than claiming to describe a specific real market.
- **FAIL (REROUTE)**: A core assumption is contradicted by evidence — loop back to Stage 1 to restate the research context, or redirect Stage 3b to a more appropriate canonical model family.

**About Stage 7b — Numerical Simulation and Computational Illustration (optional):**

> Numerical simulation is optional and runs only after explicit user approval. When selected, the workflow produces reproducible code, machine-readable results, and figures in both PNG and PDF formats. Numerical evidence is used for verification, counterexample search, and illustration, not as a substitute for formal proof.

After Stage 7 (Proof Sketch) completes, the pipeline always pauses at **HiL-N1** and asks whether to run numerical simulation. The full branching logic:

```text
Stage 7 — Proof Sketch (+ Gate 4)
  → Ask user whether to run numerical simulation (HiL-N1)
      NO        → proceed directly to Stage 8 (no numerical artifacts created)
      PLAN ONLY → generate numerical_simulation_plan.md and pause (no code executed)
      CUSTOM    → collect user specifications (propositions, variables, ranges,
                  axes, simulation types, figure formats) → generate plan
      YES       → generate plan
  → user approves plan (HiL-N2 — no code may run before APPROVE PLAN)
  → generate code → run simulation → save machine-readable CSV results
  → generate PNG and PDF figures
  → Gate 4b — Numerical Integrity Gate
  → human review of numerical results (HiL-N3)
  → Stage 8 — Counterexample Finder (with numerical handoff)
```

Every parameter is classified (theoretical normalization / empirically grounded / illustrative / user specified), every numerical result carries an epistemic-status label (e.g., `NUMERICALLY VERIFIED FOR SPECIFIED PARAMETERS`, `COUNTEREXAMPLE FOUND`, `NOT A PROOF`), and figures enter the manuscript only if the researcher explicitly selects `USE FIGURES IN MANUSCRIPT` at HiL-N3 (when authorized, the manuscript includes 1–2 demonstration figures in the main text by default; the rest stay in the workspace or Appendix). A numerical counterexample to a core proposition blocks the unmodified proposition from Stage 10 until it is resolved at Stage 8 / HiL-6.

**About the two run modes (added in v1.4.0):**

The pipeline supports two theory-building modes, sharing the same canonical matching, assumption audit, and proof integrity checks. The default **Theory Development** mode behaves exactly as in earlier versions. **Empirical Companion** mode targets empirical papers: Stage 0-EC locks the empirical scope after Stage 0, Stage 4 enables the Minimal Model Principle, Gate EC checks the empirical–theory correspondence after Stage 6, and HiL-5 is presented as the EMPIRICAL COMPANION CHECKPOINT. Stage 0-EC and Gate EC in the diagram above run only in that mode. See the [Run Modes](#run-modes) section above.

**About Gate 6 — Mathematical Review Gate (added in v1.3.0):**

After `manuscript.tex` is written and before the PDF is compiled, the pipeline runs a mandatory mathematical audit of the full manuscript. The gate was motivated by an observed failure mode: equilibrium equations and first-order conditions wrapped in `proposition` environments and presented as results. Five checks:

- **Statement classification** — every theorem-like environment (definition / assumption / lemma / proposition / corollary / remark) must contain the kind of statement its label claims; equilibrium conditions, FOCs, and identities belong in the model setup and must never carry a Proposition label
- **Independent re-derivation** — every displayed derivation (FOCs, closed forms, comparative-statics signs) is first re-derived from the model primitives and then compared with the manuscript term by term, so the reviewer's algebra is never anchored by the manuscript's
- **Notation consistency** — symbols defined before use; no symbol denotes two different objects
- **Statement–proof match** — the proof's conclusion must be exactly the stated claim, with matching quantifiers (a "for all parameters" claim verified only at a baseline case fails)
- **Domain and boundary sanity** — division by zero, logarithms of non-positive expressions, missing interiority conditions

Low-level errors (mislabels, algebra slips that change no claim's direction) are corrected directly and back-propagated to the upstream files (`candidate_propositions.md`, `proof_sketches.md`), all logged in the error table of `gates/gate-06-math-review.md`. Substantive errors (a sign contradicted by re-derivation, a proof that fails to establish its claim) pause the pipeline under the standard gate-failure protocol. The PDF cannot be compiled until the gate passes.

Two matching checks were added upstream: Gate 3 now includes a statement-classification test (Check E) at the proposition-generation source, and Gate 4 now includes an independent re-derivation test (Check 7) for the key algebra in proof sketches.

**About claim verification — the entailment ledger, the verification record, and Gate 4R (added in v1.5.0):**

Gate 4's Check 7 and Gate 6's Check M2 both re-derive displayed formulas from the model primitives, and both do that competently. The step from a verified formula to the quantified claim stated against it was checked nowhere. In one past run, all four mathematical defects external review found had correct algebra.

v1.5.0 separates verifying a derivation from verifying a claim, and adds the second:

- **The entailment ledger** (`prompts/entailment-ledger.md`) — nine links per claim: L1 necessity, L2 sufficiency, L3 strictness, L4 sign arithmetic, L5 factor positivity, L6 local-to-global, L7 quantifier order, L8 corner coverage, L9 definition identity. Plus a nine-item support and distribution checklist (positive density, connected support, threshold interiority, product support, finite moments, positive variance, conditioning-set measure, atoms, policy invariance), twelve family-specific regularity rows, and a satisfiability procedure for claims evaluated at a boundary, a limit, or a completion point. L3, L4, L5 and satisfiability are mechanical, take minutes per claim, and catch all four of those defects.
- **A per-claim verification record** (`verification_record.json`) — five statuses (`VERIFIED`, `CONDITIONALLY VALID`, `INVALID`, `NOT VERIFIED`, `NUMERICALLY SUPPORTED`), each with its minimum evidence. Every claim is created `NOT VERIFIED`, only a gate may raise a status, and any edit to a claim's text resets it, detected through `claim_text_sha256`. The same file carries the obligation ledger: every open item with its discharge condition and whether it blocks the manuscript.
- **Proof–code independence** (`prompts/proof-code-independence.md`) — verification code may not inherit the author's classifiers or feasibility bounds; I0–I4 evidence grades; an optimality system and every constraint's binding condition derived per model variant; the grid usability ratio and the regime test matrix.
- **Gate 4R, the revision re-gate** — between HiL-6 and Stage 9, running Gate 4's Checks 1, 3, 7 and 8 on changed claim text only, plus one check that takes the original counterexample instance and evaluates the new hypotheses at it. With no revised claims it records `NOT RUN` and costs nothing. Before it existed, a claim rewritten at Stage 8 or HiL-6 reached the manuscript with Gate 6 as its first reader, and Gate 6 is the last gate in the pipeline.

Stage 8 also requires one **executable** counterexample search per CORE claim: a numeric script (instantiate the model at explicit parameter values, check every stated hypothesis at the instance, evaluate the conclusion) or a written symbolic construction, aimed by a mechanical mapping from each ledger flag to a search direction. Prose reasoning that a counterexample probably does not exist no longer satisfies it. `SEARCH NOT PERFORMED` stays a permitted, recorded value, and it caps that claim at `CONDITIONALLY VALID`.

HiL-5, HiL-N3 and HiL-6 each display a per-claim status table with the independence grade, an entailment summary and the open-obligation count, a required `Checks not performed` line, and a `SHOW EVIDENCE [P_n]` option that prints one claim's record and derivation.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 280, "nodeSpacing": 28, "rankSpacing": 36}}}%%
flowchart LR
    subgraph PA["&nbsp;(a) Ground the Puzzle&nbsp;"]
        direction TB
        S0["<b>0 · Intake</b><br/>Capture the research idea"]
        S0EC["<b>0-EC · Empirical Scope Lock</b><br/>Lock the empirical scope<br/><i>empirical-companion mode only</i>"]
        S1["<b>1 · Puzzle Refinement</b><br/>Sharpen the research question"]
        S2["<b>2 · Literature Positioning</b><br/>Position against the literature"]
        S2A["<b>2a · Empirical Reality Check</b><br/>Check the real-world setting"]
        S0 --> S1
        S0 -.-> S0EC -.-> S1
        S1 -- "HiL-1" --> S2
        S2 -- "Gate 1 · Novelty Risk" --> S2A
    end

    subgraph PB["&nbsp;(b) Construct the Model&nbsp;"]
        direction TB
        S3["<b>3 · Persona Council</b><br/>Five simulated theory reviewers"]
        S3B["<b>3b · Canonical Model Matching</b><br/>Match to a canonical model"]
        S4["<b>4 · Model Primitives</b><br/>Primitives + equilibrium concept"]
        S5["<b>5 · Assumption Audit</b><br/>Audit every assumption"]
        S6["<b>6 · Proposition Generator</b><br/>Draft candidate propositions"]
        GEC{{"<b>Gate EC</b><br/>Empirical–theory alignment<br/><i>empirical-companion mode only</i>"}}
        S7["<b>7 · Proof Sketch</b><br/>Sketch the proofs"]
        S3 -- "HiL-3" --> S3B
        S3B -- "Gate 2b + 2c · Canonical Fit, Lineage" --> S4
        S4 -- "Gate 2 · ★ HiL-4 hard stop: confirm equilibrium concept" --> S5
        S5 --> S6
        S6 -- "Gate 3 · HiL-5" --> S7
        S6 -.-> GEC -.-> S7
    end

    subgraph PC["&nbsp;(c) Stress-test & Communicate&nbsp;"]
        direction TB
        H7A(["<b>HiL-7a</b> · Verify in Lean?"])
        S7A["<b>7a · Formal Verification (Lean)</b><br/>formalize → ★ formalization approval (hard stop)<br/>→ bounded proof search → independent audit<br/><i>requires Lean + Mathlib</i>"]
        HN1(["<b>HiL-N1</b> · Run a simulation?"])
        S7B["<b>7b · Numerical Simulation</b><br/>plan → ★ HiL-N2 approval (hard stop) → code<br/>→ CSV + PNG/PDF → Gate 4b → HiL-N3"]
        NP["Write the plan only<br/>no code runs; wait for the researcher"]
        S8["<b>8 · Counterexample Finder</b><br/>Counterexamples and edge cases"]
        S9["<b>9 · Economic Interpretation</b><br/>Explain what the results mean"]
        S10["<b>10 · Manuscript Skeleton</b><br/>Paper scaffold → LaTeX"]
        PDF(["<b>manuscript.pdf</b>"])
        H7A -- "SKIP (default)" --> HN1
        H7A -. "MAIN / SELECT" .-> S7A -.-> HN1
        HN1 -- "NO (default)" --> S8
        HN1 -. "YES / CUSTOM" .-> S7B -.-> S8
        HN1 -. "PLAN ONLY" .-> NP
        S8 -- "HiL-6 · Gate 4R (re-checks revised claims only)" --> S9
        S9 -- "Gate 5 · Economic Meaning" --> S10
        S10 -- "Gate 6 · Math Review" --> PDF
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

> Solid arrows: default path · Dashed: optional, or empirical-companion mode only · Arrow labels: the quality gate (Gate) and researcher checkpoint (HiL) after each step · ★ Hard stop: requires explicit researcher approval

---

## Core Stages

| Stage | Name | Primary Output |
|---|---|---|
| 0 | Intake | `research_intake.md` |
| **0-EC** | **Empirical Scope Lock** (empirical-companion mode only) | `empirical_scope.md` |
| 1 | Puzzle Refinement | `research_puzzle.md` |
| 2 | Literature Positioning | `literature_positioning.md` |
| **2a** | **Empirical Reality Check** | `empirical_reality_check.md` |
| 3 | Theory Persona Council | `persona_council.md` |
| 3b | Canonical Model Matching | `canonical_model_match.md` |
| 4 | Model Primitives | `model_primitives.md` (plus `minimality_check.md` and `empirical_theory_map.md` in empirical-companion mode) |
| 5 | Assumption Audit | `assumption_audit.md` |
| 6 | Proposition Generator | `candidate_propositions.md` (plus `scope_notes.md` and the completed `empirical_theory_map.md` in empirical-companion mode) |
| 7 | Proof Sketch | `proof_sketches.md` |
| **7a** | **Formal Verification — Lean (optional, user opt-in; needs Lean + Mathlib installed separately, see [Optional Extension](#optional-extension-lean-formal-verification-stage-7a))** | `formalization_audit.md` + `lean_verification_report.md` + `lean_proofs/` + `verification/lean/` |
| **7b** | **Numerical Simulation (optional, user opt-in)** | `numerical_simulation_report.md` + `numerical_code/` + `numerical_results/` + `numerical_figures/` (PNG + PDF) |
| 8 | Counterexample Finder | `counterexamples_and_edge_cases.md` |
| 9 | Economic Interpretation | `economic_interpretation.md` |
| 10 | Manuscript Skeleton | `manuscript_skeleton.md` + `manuscript_skeleton.tex` + `manuscript_skeleton.pdf` |

A workspace carries two state files. `state.json` holds the pipeline position and the researcher's decisions. `verification_record.json` holds per-claim verification status and evidence: Stage 6 creates it, Stages 7, 7b and 8 fill claim fields, and Gates 3, 4, 4b, 4R and 6 write statuses and decisions. `state.json → active_propositions` stays a list of claim IDs indexing into it, so `--resume` on a workspace created before v1.5.0 keeps working (with no record file, every claim reads as `NOT VERIFIED`).

Gate 4R sits between HiL-6 and Stage 9, runs on changed claim text only, and records `NOT RUN — no revised claims` at no cost when nothing changed.

---

## Model Library

pAI-Econ-claude includes a `model_library/` for matching canonical theoretical model families before formal modeling begins.

This step is critical because theoretical economics research should not start from scratch by "inventing models from thin air" — it should first answer:

> What canonical model does the current research idea most closely resemble?  
> What does it inherit? What does it change? Where is the new mechanism?

### General Theoretical Model Library

| Model Family | Applicable Questions |
|---|---|
| Consumer Choice | Consumer choice, utility maximization |
| Indirect Utility / Expenditure Minimization | Duality problems in consumer theory |
| Discrete Choice / Random Utility | Discrete choice, heterogeneous preferences |
| Search Models | Search costs, stopping rules, information acquisition |
| Costly Information Acquisition | Attention costs, cognitive costs, information processing |
| Rational Inattention | Limited attention, information capacity constraints |
| Signaling | Signaling, education signals, quality signals |
| Screening | Mechanism design under adverse selection |
| Moral Hazard | Hidden action, incentive contracts |
| Adverse Selection | Lemon markets, unobservable quality |
| Hotelling / Product Differentiation | Product differentiation, spatial competition |
| Disclosure / Persuasion | Information disclosure, Bayesian persuasion |
| Mechanism Design | Revelation principle, incentive compatibility |
| Matching Models | Two-sided matching, assignment markets |
| Matching with Cutoffs | Admission cutoffs, threshold clearing, rationed assignment |
| Social Learning | Herding behavior, information cascades |
| Dynamic Optimization | Bellman equations, lifecycle choices |
| OLG / Life-Cycle Models | Overlapping generations, lifecycle investment |
| Principal-Agent | Contract design, delegation |
| General Equilibrium | Competitive equilibrium, market clearing |
| Political Economy | Voting, collective choice, institutional design |

---

### Industrial Organization Library

| Model Family | Applicable Questions |
|---|---|
| Oligopoly Competition | Cournot quantity competition, Bertrand price competition, Stackelberg first-mover advantage |
| Entry Deterrence | Limit pricing, capacity commitment, deterrence vs. accommodation |
| Two-Sided Markets / Platforms | Platform pricing, indirect network effects, platform competition |
| Price Discrimination | First/second/third-degree PD, versioning, market segmentation |

---

### International Trade Library

| Model Family | Applicable Questions |
|---|---|
| Comparative Advantage / Ricardian | Comparative advantage, trade specialization, technology-driven trade patterns |
| Heckscher-Ohlin | Factor endowments and trade patterns, Stolper-Samuelson, Rybczynski, factor price equalization |
| New Trade Theory / Krugman (1980) | Intra-industry trade, economies of scale, variety gains, home market effect |
| Melitz (2003) — Firm Heterogeneity | Firm heterogeneity, export thresholds, selection effect, productivity reallocation gains from trade |

---

### Human Capital and Labor Economics Library

For human capital, education, labor markets, automation, and AI impact, the Skill includes a specialized library of structural theoretical models — all with explicit equilibrium concepts and provable propositions.

| Model Family | Applicable Questions |
|---|---|
| Becker Human Capital | General vs. specific human capital investment |
| Ben-Porath Model | Lifecycle human capital accumulation |
| Roy Model | Sector selection, occupational choice, comparative advantage |
| Cunha-Heckman Skill Formation | Skill formation, early investment, dynamic complementarity |
| Technology of Skill Formation | Skill production function (CES) |
| Self-Productivity & Dynamic Complementarity | Self-productivity and dynamic complementarity in skill formation |
| Early Childhood Investment | Early childhood development investment and optimal policy |
| Intergenerational Transmission | Intergenerational transmission of human capital |
| Education under Credit Constraints | Education choice under credit constraints |
| Occupational Choice & Comparative Advantage | Occupational choice and comparative advantage |
| Compensating Differentials | Job risk and non-wage attributes; pass-through under regulated wages |
| Cobweb Supply Lags | Entry dynamics, expectations, and cycles in long-training occupations |
| Acemoglu-Restrepo Task-Based Framework | Task-based production, automation, and new tasks |
| Automation Displacement / Reinstatement | Displacement effects, reinstatement effects, new task creation |
| Human Capital Adaptation to AI | Human capital adjustment under AI shocks |
| Directed Technical Change / SBTC | Directed technical change and skill-biased technological change |

---

## Quality Control Gates

The Skill includes multiple quality gates to avoid the problem of work that "looks like theory but has no theoretical contribution."

| Gate | Name | Checks | On Failure |
|---|---|---|---|
| Gate 1 | Novelty Risk | Whether the question may already be answered in the literature | Return to puzzle refinement |
| Gate 2b | Canonical Fit | Whether model family matches; whether it is just a renamed canonical model | Return to canonical model matching |
| Gate 2c | Theory Lineage | Whether theoretical ancestors, inherited content, and new mechanisms are explicit | Return to canonical model matching |
| Gate 2 | Model Coherence | Whether model primitives, timing, and information structure are consistent | Return to model primitives |
| Gate 3 | Non-triviality | Whether propositions are non-trivial, not merely implied by assumptions | Return to assumptions or propositions |
| Gate 4 | Proof Integrity | Whether proof sketches honestly flag gaps; whether key algebra (FOCs, closed forms, comparative-statics signs) survives independent re-derivation; Check 8, the entailment ledger: nine links, the support and distribution checklist, hypothesis-set satisfiability | Return to propositions or proofs |
| Gate 4b | Numerical Integrity (optional; only if Stage 7b ran) | Equation–code consistency, reproducibility, parameter transparency, numerical robustness, result completeness, epistemic-status labels | Return to Stage 7b (fix code/parameters) or Stage 6 (revise proposition) |
| Gate 4R | Revision Re-gate (after HiL-6, before Stage 9; changed claim text only) | Whether the revision is recorded as one (new ID, status reset), assumption usage and the entailment ledger on the new statement, re-derivation of changed algebra, whether the original counterexample is actually excluded by the new hypotheses, whether a CORE claim still has a search against its current text | Return to Stage 8 (the resolution was wrong) or Stage 6 (the claim needs restating) |
| Gate 5 | Economic Meaning | Whether economic interpretation extends beyond formal results | Return to economic interpretation |
| Gate 6 | Mathematical Review (after manuscript.tex is written, before PDF compilation) | Statement classification (equilibrium conditions and FOCs must never be labeled as Propositions), independent line-by-line re-derivation, notation consistency, statement–proof match, domain and boundary sanity; Check M6, the ledger re-run against the statements as printed | Low-level errors are corrected in place and back-propagated to upstream files; substantive errors return to propositions (Stage 6) or proofs (Stage 7) |
| Gate EC | Empirical–Theory Alignment (empirical-companion mode only; after Stage 6 and Gate 3) | Whether every proposition corresponds to an empirical result, whether every target hypothesis is derivable, whether any mechanism serves no empirical result, whether assumptions exceed what the empirical paper needs, whether the heterogeneity proposition matches the empirical interaction, whether the mechanism proposition and the mechanism test measure the same object | Return to propositions (EC1/EC2/EC5), model primitives (EC3/EC4), or canonical matching (EC6) |

Gate failures are never hidden or repackaged as passes. The Skill explicitly outputs:

- Failure reason
- Severity
- Recommended loopback stage
- Whether a human override is possible

### Objective FAIL triggers (v1.5.0)

Each gate's "count the WARNINGs, then decide" arithmetic has the same agent raising the findings and counting them. v1.5.0 adds twelve triggers that depend on no count at all. **No verdict above FAIL may be issued while a trigger is live.**

| ID | Trigger | Gates |
|---|---|---|
| FT-1 | A claim's entailment ledger returns `FAIL` on any link | 3, 4, 4R, 6 |
| FT-2 | A claim is contradicted by an expression the gate itself verified | 4, 4R, 6 |
| FT-3 | A valid counterexample satisfying the claim's stated hypotheses | 4, 4b, 4R, 6 |
| FT-4 | A claim in use has `satisfiability == INFEASIBLE_AT_STATED_POINT` | 3, 4, 4R, 6 |
| FT-5 | `undeclared_but_used` non-empty on a CORE claim (assumption laundering) | 4, 4R |
| FT-6 | A `MISSING` support-checklist item the conclusion depends on | 3, 4, 4R, 6 |
| FT-7 | Constraint-status disagreement between the verifier's and the author's implementation at any grid point | 4b |
| FT-8 | `usability_ratio < 0.5`, or a grid exclusion not derived from the model | 4b |
| FT-9 | Independence grade I3 or I4 offered as evidence for `VERIFIED` | 4, 4b, 4R, 6 |
| FT-10 | A `VERIFIED` or `CONDITIONALLY VALID` claim depends on a `CONJECTURE` | 4, 4R, 6 |
| FT-11 | The proof establishes a weaker claim than the statement asserts, strictness included | 6 |
| FT-12 | A claim whose text changed still carries a status above `NOT VERIFIED` | 4, 4R, 6 |

### Five non-downgradable finding classes

Mathematical contradiction (ND-1), valid counterexample (ND-2), incorrect constraint classification (ND-3), missing load-bearing proof (ND-4), infeasible hypothesis set (ND-5). The researcher keeps final authority over the resolution. What the class removes is the option of the finding disappearing: for these, `PROCEED WITH CAVEAT` is available only in the variant that discloses the finding in the manuscript at the affected result.

### Downgrade records and open obligations

A gate that hits a FAIL trigger and judges it should not fail must name the trigger in `fail_conditions_hit` (filled whether or not a downgrade follows), record the rationale, and wait for `APPROVE DOWNGRADE` or `REVERSE DOWNGRADE`; an unapproved downgrade blocks manuscript inclusion of that claim. Every WARNING, every ledger `GAP`, and every CONDITIONAL PASS condition becomes an entry in the obligation ledger, and **every gate reads every open obligation before running its own checks**, recording each as `DISCHARGED` with an evidence path or `STILL OPEN`. A remedy that was applied is not thereby discharged: discharge requires evidence that the remedy closed the defect the obligation was raised against.

---

## Human-in-the-Loop Checkpoints

Critical judgments in theoretical economics should not be made automatically by an agent. The Skill therefore includes mandatory researcher-confirmation nodes.

| Checkpoint | Location | Researcher Must Decide |
|---|---|---|
| HiL-1 | After Puzzle Refinement | Whether to accept the research question |
| HiL-2 | After Literature Positioning | Whether to accept the literature positioning |
| HiL-3 | After Persona Council | Whether to accept the theory review conclusions |
| HiL-4 | After Model Primitives | Confirm the equilibrium concept — this is a hard stop |
| HiL-5 | After Proposition Generator | Which propositions to carry into subsequent analysis; in empirical-companion mode this is rendered as the EMPIRICAL COMPANION CHECKPOINT, showing empirical result → model mechanism → proposition → hypothesis, with APPROVE / EDIT / RETURN TO MODEL. Carries the per-claim verification table and `SHOW EVIDENCE [P_n]` |
| HiL-N1 | After Proof Sketch | Whether to run numerical simulation at all (YES / NO / PLAN ONLY / CUSTOM) — Stage 7b never runs by default |
| HiL-N2 | After the simulation plan is written | Approve the plan and parameter design — no code executes before APPROVE PLAN |
| HiL-N3 | After simulation + Gate 4b | Accept/revise numerical results; authorize (or refuse) manuscript use of figures. Carries each result's epistemic label, independence grade, grid usability ratio, and regimes tested |
| HiL-6 | After Counterexample Finder | How to handle counterexamples and boundary cases. Carries each claim's search result (FOUND / NONE FOUND / NOT PERFORMED) and states before the choice that every resolution creates a new claim for Gate 4R to re-check |

**HiL-4 is a hard stop.** Equilibrium concepts — Nash, SPE, BNE, PBE, competitive equilibrium, etc. — must be confirmed by the researcher before advancing.

Since v1.5.0, every checkpoint that reports a gate verdict (HiL-5, HiL-N3, HiL-6) carries an evidence block generated from `verification_record.json`. Three rules keep it readable: an empty column prints as empty (`—` means the field is null, which is information); `Checks not performed` is a required line and never an omission; `SHOW EVIDENCE [P_n]` is read-only and repeatable, so a researcher can audit one claim without reading every gate file.

Two further hard stops: any claim reaching `INVALID` stops the pipeline at the stage or gate that found it, and a CORE claim still at `NOT VERIFIED` when Stage 10 begins stops it before `manuscript.tex` is written, with five named resolutions (prove, weaken, relabel as a conjecture, drop, or disclose the gap in the manuscript).

---

## Five Theory Reviewer Personas

In the Persona Council stage, the Skill simulates five types of theory economics reviewers in two rounds of discussion.

| Persona | Focus |
|---|---|
| Mechanism Theorist | Is the mechanism clear, interesting, and non-trivial? |
| Mathematical Referee | Can the model be formalized? Is the proof likely to hold? |
| Economic Intuition Referee | Do the results have genuine economic meaning? |
| Journal Positioning Referee | More like a theory or applied-theory journal target? |
| Brutal Skeptic | What is the strongest objection? |

The Brutal Skeptic's role is not to support the project but to attack it. If an idea can withstand this persona's critique, it is more worth pursuing.

---

## Output Structure

All project outputs are stored under `Exploration/`, named with a sequential project number and model abbreviation.

As of July 9, 2026, `Exploration/` is listed in `.gitignore`: new project workspaces and generated manuscripts stay local by default and are excluded from commits. To publish a project deliberately, run:

```bash
git add -f Exploration/Project_NNN_<Name>/
```


```text
Exploration/
└── Project_NNN_<ModelAbbrev>/        ← e.g., Project_001_HumanCapitalAutomation
    ├── state.json
    ├── verification_record.json        ← Per-claim status and evidence (from Stage 6)
    ├── verification/
    │   ├── derivations/                ← One file per re-derived claim: the working
    │   ├── numerical/                  ← Optimality systems, independent reimplementations
    │   └── counterexamples/            ← Search scripts and the instances found
    ├── initial_context/
    │   └── hypothesis.md
    ├── outputs/
    │   ├── research_intake.md
    │   ├── empirical_scope.md                  ← Stage 0-EC: empirical-companion mode only
    │   ├── research_puzzle.md
    │   ├── literature_positioning.md
    │   ├── persona_council.md
    │   ├── canonical_model_match.md
    │   ├── model_primitives.md
    │   ├── minimality_check.md                 ← Stage 4/6: empirical-companion mode only
    │   ├── empirical_theory_map.md             ← Stage 4/6: empirical-companion mode only
    │   ├── assumption_audit.md
    │   ├── candidate_propositions.md
    │   ├── scope_notes.md                      ← Stages 4–8: empirical-companion mode only
    │   ├── proof_sketches.md
    │   ├── numerical_simulation_decision.md    ← Stage 7b (optional): HiL-N1 decision record
    │   ├── numerical_simulation_plan.md        ← Stage 7b (optional): PLAN ONLY / CUSTOM / YES
    │   ├── parameter_definitions.md            ← Stage 7b (optional): parameter classification
    │   ├── numerical_simulation_report.md      ← Stage 7b (optional): after approved execution
    │   ├── numerical_code/                     ← Stage 7b (optional): reproducible Python scripts
    │   ├── numerical_results/                  ← Stage 7b (optional): machine-readable CSVs
    │   ├── numerical_figures/                  ← Stage 7b (optional): figures, PNG + PDF
    │   ├── counterexamples_and_edge_cases.md
    │   ├── economic_interpretation.md
    │   ├── manuscript_skeleton.md
    │   ├── manuscript_skeleton.tex    ← LaTeX source (pdflatex + Computer Modern)
    │   └── manuscript_skeleton.pdf    ← Academic PDF (pdflatex + Computer Modern)
    ├── gates/
    │   ├── gate-01-novelty-risk.md
    │   ├── gate-02b-canonical-fit.md
    │   ├── gate-02c-theory-lineage.md
    │   ├── gate-02-model-coherence.md
    │   ├── gate-03-non-triviality.md
    │   ├── gate-04-proof-integrity.md
    │   ├── gate-04b-numerical-integrity.md     ← Stage 7b (optional): only if simulation ran
    │   ├── gate-04r-revision-regate.md         ← After HiL-6: changed claim text only
    │   ├── gate-05-economic-meaning.md
    │   ├── gate-06-math-review.md              ← after manuscript.tex, before compilation
    │   └── gate-ec-empirical-alignment.md      ← after Stage 6: empirical-companion mode only
    └── logs/
        └── stage-log.md
```

---

## Design Principles

### 1. Human-in-the-Loop, Not Fully Automated Research

Core judgments in theoretical economics — whether a research question is meaningful, whether an equilibrium concept is appropriate, whether a proposition is worth pursuing, whether a counterexample is fatal — must be made by the researcher.

AI can assist with generation, review, and rebuttal, but should not substitute for researcher judgment on irreversible decisions.

---

### 2. Match Canonical Models First, Then Build New Ones

Before formally defining model primitives, the Skill runs **Canonical Model Matching**.

This step forces an answer to:

- What is the closest canonical model?
- What structural elements does the current model inherit?
- What is the new mechanism?
- Are the new results derivable from the canonical model alone?

This reduces the risk of "canonical model with a new name."

---

### 3. Honestly Label Uncertainty

The Proof Sketch stage does not package sketches as rigorous proofs. Each proof step is labeled:

- `SOLID`
- `PLAUSIBLE`
- `GAP`
- `FALSE_RISK`

This allows researchers to clearly see what is relatively secure and what remains conjecture-level.

---

### 4. Actively Search for Counterexamples

Stage 8 specifically searches for counterexamples and boundary cases, including:

- 2-agent case
- 2-period case
- Binary-action case
- Corner solution
- Alternative equilibrium
- Violation of key assumptions

The goal of this step is to find early where the model might fail. Making it look better is no part of the job.

Every CORE claim additionally gets one **required executable search**: a numeric script (instantiate the model at explicit parameter values, check every stated hypothesis at the instance, evaluate the conclusion) or a written symbolic construction, aimed by the entailment ledger's flags (an L3 flag means construct the equality configuration; an S2 `MISSING` means insert a gap in the support). The requirement comes from one run in which nine prose attempts on a proposition concluded ROBUST and a seven-line script broke it. `SEARCH NOT PERFORMED` is permitted, must be recorded, and caps that claim below `VERIFIED`.

---

## Optional Extension: Lean Formal Verification (Stage 7a)

Stage 7a is the only stage in the pipeline that needs **software you install
yourself**, and it is off by default. Without Lean, the other 10 stages, every
gate, and both run modes work exactly as documented.

Optional Lean-based formal verification checks selected mathematical
propositions against human-approved formal statements. Proof search prioritizes
existing Mathlib results and operates under explicit computational and iteration
budgets. Verification status, unresolved obligations, and proof dependencies are
recorded as auditable artifacts.

### Before you start: decide whether it is worth it

**The pipeline installs nothing for you.** Enabling Stage 7a means preparing a
full Lean environment on your own machine first:

| Component | Role | Note |
|---|---|---|
| **elan** | Lean version manager | official install script |
| **Lean 4** | the theorem prover kernel | version pinned by the project's `lean-toolchain` |
| **Lake** | Lean's build tool | ships with Lean |
| **Mathlib** | the mathematics library supplying reals, sums, monotonicity, convexity and every other lemma | **must already be built, or its cache downloaded** |

The Mathlib row is the one that matters. Without it the Lean kernel still runs,
but every inequality in an economics proposition would have to be rebuilt from
set-theoretic axioms, which is not workable.

**Time and space cost (measured for this repository, Windows 11):**

| Item | Measured |
|---|---|
| Disk for Mathlib and its dependencies | about **7 GB** |
| First-time Mathlib setup (cache download) | tens of minutes and up, network-dependent |
| First-time Mathlib setup (compiling from source) | several hours; avoid this route |
| One Lean call importing all of Mathlib | about **35 s** |
| One Lean call with targeted imports | about **15 s** |
| Lean time ceiling for one Stage 7a run | 600 s by default |
| Generation time to formalize, find lemmas and repair proofs | on top of that, usually well beyond Lean's own time |

Put plainly: one proposition through Stage 7a typically costs **half an hour to
several hours**. First-time environment setup is on top of that.

**Worth it when:**

- a proposition is central to the paper and you are unsure about its "strictly" or its necessary conditions
- the proposition is expressible with finite sums, monotonicity and inequalities
- you intend to submit, and want at least one key proposition machine-checked

**Skip it when:**

- you are still exploring and the propositions will change substantially (formalization cost is wasted)
- the proposition involves value-function fixed points, envelope theorems, measure-theoretic conditions or distributional assumptions (cost outweighs the return)
- you only want a manuscript skeleton quickly
- you would rather not spend 7 GB of disk and tens of minutes of first-time setup

Skipping carries no penalty. The HiL-7a checkpoint asks you; choosing SKIP
records `NOT_ATTEMPTED`, the pipeline continues, and every claim keeps the
status it already had.

### Why Lean

The failure mode this repository has recorded is a claim whose derivation is
correct and whose *statement* does not follow from it. Re-deriving the formula
does not catch it. Lean does: the kernel will not accept a proof that omits a
hypothesis, skips a case, or asserts `strictly` where only `weakly` was proved.

### What Lean can verify

- the sign and strictness of a comparative static
- existence and uniqueness of an optimum
- parameter thresholds
- concavity, convexity, monotonicity
- inequalities and equilibrium conditions
- welfare orderings
- a `strictly` you are not sure is earned

### What Lean cannot verify

- that the formal statement says what the paper's proposition says
- that the economic assumptions are reasonable
- that the model is the right model
- that the result is interesting or novel

The right-hand column is why Stage 7a has a human approval gate before any proof
search, and why `VERIFIED` is defined against **the approved formal statement**
rather than against the paper.

### Configuring Lean and Mathlib locally

You need [elan](https://github.com/leanprover/elan) and an existing Lake project
with Mathlib **already downloaded and compiled**. The harness **borrows** that
project's Mathlib build: it never downloads Mathlib, never compiles it, never
writes to that project, and never changes a global toolchain.

Three discovery routes, first hit wins, no hardcoded personal path:

```bash
# 1. environment variable
export PAI_ECON_LEAN_PROJECT=/path/to/your/mathlib-project

# 2. config file: copy lean_verification/lean_env.example.json to lean_env.json (git-ignored)

# 3. auto-discovery of common locations (~/econ_proofs, ~/lean_proofs, ...)

# verify
python lean_verification/runner/lean_verify.py env-check
```

If you have no such project:

```bash
elan toolchain install leanprover/lean4:v4.37.0-rc2
mkdir mathlib-project && cd mathlib-project
lake +leanprover/lean4:v4.37.0-rc2 new . math
lake exe cache get      # downloads the prebuilt Mathlib; do not compile it yourself
lake build
```

Expect 5–8 GB (the provider project measured for this repository is 7 GB). `lake exe cache get` is the step that matters: compiling Mathlib
from source takes hours.

### Choosing what to verify

One proposition per run, the most important tractable one. Good targets:
comparative statics, existence or uniqueness of an optimum, parameter
thresholds, concavity or convexity, monotonicity, inequalities, equilibrium
conditions, welfare orderings. Poor targets: a whole paper, a full dynamic
programme, trivial algebraic identities (they verify nothing worth the budget).

Where the full proposition is out of reach, a sub-proposition with real economic
content is acceptable **with its scope stated**. Reporting a verified
sub-proposition as a verified proposition is the specific failure this harness
exists to prevent.

### Adjusting the proof budget

| Control | Default | Flag |
|---|---:|---|
| claims per Stage 7a | 1 | `--max-claims` |
| attempts per claim | 5 | `--max-attempts-per-claim` |
| wall-clock per Lean call | 120 s | `--lean-timeout` |
| Mathlib search budget | 120 s | `--mathlib-search-budget` |
| Stage 7a total | 600 s | `--step-budget` |
| consecutive identical errors | 2 | `--max-identical-errors` |
| automatic restarts after exhaustion | 0 | not adjustable |

Counters persist in `verification/lean/lean_budget.json` and are written before
the subprocess starts, so restarting the agent, resuming the pipeline, or
spawning a subagent does not reset them. Raising a limit needs an authorization
on the record:

```bash
python lean_verification/runner/lean_verify.py budget --workspace <W> --extend \
  --max-attempts-per-claim 8 --authorized-by "human:<name>" --reason "<why>"
```

`--extend` without `--authorized-by` is refused. A budget increase is the
researcher's decision and is recorded as theirs.

**On timeouts:** `import Mathlib` costs about 35 s per invocation against about
15 s for targeted imports. The 120 s default is the floor at which a non-trivial
proof can breathe; below roughly 60 s even a correct proof times out on import
alone.

### Reading the verification statuses

| Status | Meaning |
|---|---|
| `VERIFIED` | human-approved formal statement proved; integrity and axiom checks passed |
| `FORMALIZATION_REVIEW_REQUIRED` | Lean proof passed; formalization not yet human-confirmed |
| `INCOMPLETE` | proof not finished |
| `BUDGET_EXHAUSTED` | attempt, time, or no-progress limit reached |
| `ASSUMPTION_REVIEW_REQUIRED` | the model's assumptions may need to change |
| `COUNTEREXAMPLE_FOUND` | a valid counterexample was found |
| `INTEGRITY_CHECK_FAILED` | lock, axiom, or other integrity check failed |
| `ENVIRONMENT_UNAVAILABLE` | Lean or Mathlib not usable |
| `NOT_ATTEMPTED` | the researcher did not select Lean verification |

`VERIFIED` means one thing: the approved formal statement has a Lean proof with
a clean axiom closure. It does **not** mean the economic model is correct, the
assumptions are realistic, every proposition was checked, the theory is novel,
or the model has empirical content.

### Continuing without a finished verification

Nothing blocks. Record the status and continue to Stage 7b and Stage 8. The
claim keeps whatever status it had. **Lean failing to prove something does not
make it false.**

Conversely, if Stage 7a finds a counterexample, a contradiction, or an
assumption change, the existing quality gates handle it. Stage 7a being optional
does not make its findings optional: a counterexample inside the stated
parameter domain is still FT-3 and non-downgradable class ND-2.

### How the integrity guarantees work

**Statement locking, two mechanisms.** A SHA-256 lock over
`ModelDefinitions.lean`, `ApprovedStatements.lean`, each statement body, the
environment, and the approval record *detects* a post-approval edit. The type
lock *prevents* substitution: each target is a `Prop`-valued definition, the
proof must inhabit it, and `VerificationAudit.lean` re-checks with
`example : P1_stmt := P1`. Dropping a hypothesis, fixing a parameter, turning
`∀` into `∃`, or relaxing `<` to `≤` all yield a different `Prop`, so a
substituted proof does not typecheck. The hash alone would be weaker than it
looks, since a file can be restored to its approved bytes after a proof was
built against something else.

**Compilation success is not evidence.** Lean exits **0** on a file whose
theorems rest on `sorry`; the gap is only a warning. Tested here: a target
theorem whose helper lemma was `sorry` in a separately compiled module produced
exit code 0, no warning in the importing file, and no `sorry` token in any
scanned file. Only `#print axioms` caught it, returning `sorryAx`. The audit
therefore never trusts an exit code.

**Real timeouts.** The wall-clock limit is enforced in Python, not by
`maxHeartbeats` (which bounds elaboration work, not time, and does not help if a
file hangs before elaboration starts). On Windows the child runs inside a Job
Object created with `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`, and Lean is invoked
directly rather than through `lake`. Both matter: `taskkill /F /T` on a
`lake env lean` process was observed to orphan `lean.exe` children holding
about 3 GB.

### Hard constraints versus agent discipline

**Enforced in code (hard):** wall-clock timeout per Lean call; attempts per
claim, stage time, and no-progress early stop; budget survives an agent restart;
budget extension requires authorization; locked-file edits detected;
statement substitution prevented by a Lean type check; `sorry`, `sorryAx` and
unapproved axioms rejected; `maxHeartbeats 0` and excessive ceilings rejected;
`autoImplicit` forced off on every invocation; a self-approval cannot reach
`VERIFIED`; an environment failure consumes no budget.

**Agent discipline only (soft):** the model cannot interrupt its own token
generation, so the budget is checked before every Lean call and every proof edit
and an exhausted budget stops the loop at the next checkpoint rather than
mid-sentence; not calling `lean`/`lake` directly to bypass the budget (the
repository ships a `PreToolUse` hook that blocks it, but without the hook
installed this is convention); whether the formalization is faithful to the
paper (no script can check this, which is what the human gate is for); whether
`--approved-by "human:..."` names a real approval (an assertion by the caller,
recorded verbatim for audit); one proposition per run; the Mathlib-first search
ordering.

See `lean_verification/README.md` and `prompts/07a-formal-verification.md`.

---

## File Structure

```text
pAI-Econ-claude/
├── SKILL.md                              # Pipeline orchestration: stage routing, Gate logic, HiL protocol
├── CLAUDE.md                             # Project-level rules (citation verification, PDF style standards)
├── README.md                             # Chinese documentation
├── README_EN.md                          # English documentation (this file)
├── THEORETICAL_ECON_MIGRATION_PLAN.md    # Design record for migration from pAI/MSc
├── LICENSE
├── settings.json                          # Claude Code hook registration (PreToolUse)
├── .claude/
│   ├── commands/
│   │   ├── theoretical-economics-claude-skill.md  # slash command entry (default mode)
│   │   └── mode.md                                # /mode <mode-name> entry
│   └── hooks/
│       ├── protect-files.sh               # Artifact protection: no overwrite of hypothesis.md, a recorded verification artifact, or a locked Lean statement file
│       └── guard-lean.sh                  # Blocks direct lean/lake calls that would bypass the Stage 7a budget; keeps the provider Mathlib read-only
├── lean_verification/                    # Stage 7a: optional Lean formal verification
│   ├── README.md                         # Environment setup, usage, troubleshooting
│   ├── lean_env.example.json             # Copy to lean_env.json (git-ignored) to point at a Mathlib project
│   ├── runner/
│   │   ├── lean_verify.py                # CLI: the only sanctioned route to Lean (budget-enforcing)
│   │   ├── econlean_env.py               # Provider discovery, LEAN_PATH, toolchain resolution
│   │   ├── econlean_runner.py            # One Lean call: hard wall-clock timeout, process-tree kill
│   │   ├── econlean_budget.py            # Persistent budget, no-progress detection
│   │   ├── econlean_lock.py              # Statement lock: create and verify
│   │   └── econlean_audit.py             # Integrity audit: axioms, type lock, source scan; assigns the status
│   ├── templates/                        # The four Lean files `init` copies into a workspace
│   └── economic_lemmas/                  # Verified reusable economic mathematics
├── model_library/                        # Canonical theoretical economics model library (structural models only)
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
├── prompts/
│   ├── entailment-ledger.md                   # Entailment check: nine links + support checklist + satisfiability (shared by Gates 3/4/4R/6)
│   ├── verification-record.md                 # Schema and status rules for the per-claim record
│   ├── proof-code-independence.md             # Proof–code independence, I0–I4 grades, grid honesty
│   ├── mode-empirical-companion.md            # empirical-companion mode contract
│   ├── ec-00-empirical-scope-lock.md          # Stage 0-EC (empirical-companion mode only)
│   ├── ec-empirical-theory-map.md             # Empirical–theory map and minimality check
│   ├── 00-intake.md
│   ├── 01-puzzle-refinement.md
│   ├── 02-literature-positioning.md
│   ├── 02a-empirical-reality-check.md        # Stage 2a + Gate 1b (Reality Fit Check)
│   ├── 03-persona-council.md
│   ├── 03b-canonical-model-match.md
│   ├── 04-model-primitives.md
│   ├── 05-assumption-audit.md
│   ├── 06-proposition-generator.md
│   ├── 07-proof-sketch.md
│   ├── 07b-numerical-simulation.md           # Optional Stage 7b (user opt-in only)
│   ├── 08-counterexample-finder.md
│   ├── 09-economic-interpretation.md
│   ├── 10-manuscript-skeleton.md
│   ├── gate-01-novelty-risk.md
│   ├── gate-02b-canonical-fit.md
│   ├── gate-02c-theory-lineage.md
│   ├── gate-02-model-coherence.md
│   ├── gate-03-non-triviality.md
│   ├── gate-04-proof-integrity.md
│   ├── gate-04b-numerical-integrity.md       # Optional Gate 4b (only if Stage 7b ran)
│   ├── gate-04r-revision-regate.md           # Gate 4R revision re-gate (after HiL-6, before Stage 9)
│   ├── gate-05-economic-meaning.md
│   ├── gate-06-math-review.md                # Gate 6 Mathematical Review (before PDF compilation)
│   └── gate-ec-empirical-alignment.md        # Gate EC (empirical-companion mode only)
├── docs/
│   ├── persona-council.md                # Stage 3 detail
│   ├── mode-empirical-companion.md       # empirical-companion mode explainer
│   ├── mode-empirical-companion-tests.md # The three verification tests for that mode
│   └── issue-001-pilot-feedback.md       # Pilot feedback log
├── examples/                             # Sample inputs loadable with --task
│   ├── quickstart-task.txt
│   ├── demo-human-capital-ai-automation.txt
│   ├── demo-nutrition-label-attention.txt
│   ├── demo-ec-clean-companion.txt       # Test EC1 fixture
│   ├── demo-ec-impossible-hypothesis.txt # Test EC2 fixture
│   └── demo-ec-domain-reversal.txt       # Test EC3 fixture
├── templates/
│   ├── state.json
│   ├── verification_record.json          # Per-claim verification record skeleton
│   ├── academic-econ.latex               # Legacy PDF template (deprecated; pipeline now writes .tex directly)
│   ├── author_style_guide_econ.md
│   └── author_style_guide_default.md
├── legacy/                               # Archived pAI/MSc pipeline files (reference only, not active)
└── Exploration/                          # All project workspaces (auto-generated; gitignored by
    └── Project_NNN_<ModelAbbrev>/        #   default, publish manually with git add -f)
```

---

## Applicable and Not Applicable

### Applicable

- Early-stage theoretical economics brainstorming
- Canonical model extension
- Mechanism modeling
- Theoretical questions in human capital, labor economics, information economics, industrial organization, behavioral economics, etc.
- Initial working paper framework
- Review of propositions and proof sketches
- Counterexample and boundary case checking

### Not Applicable

- Real data cleaning and empirical analysis
- Automatically completing rigorous mathematical proofs
- Automatically confirming literature novelty
- Automatically generating papers ready for submission
- Substituting for researcher judgment on theoretical decisions

---

## Contributing

Contributions are welcome in the following areas:

- Specialized model libraries for auction theory, macro, IO, political economy, etc.
- More rigorous proof integrity gates
- Richer counterexample templates
- Additional manuscript PDF template styles
- Explore mode: multi-round theoretical model space exploration

Basic workflow:

```text
1. Fork this repository
2. Edit prompt files, model_library, or SKILL.md routing logic
3. Test on a research hypothesis end-to-end
4. Submit a PR describing what changed and why

If your change touches the empirical-companion mode, also run Test BC (backward
compatibility), Test RT (mode routing), and Tests EC1–EC3 from
`docs/mode-empirical-companion-tests.md`, and record the results in the log table at the
end of that file.
```

---

## License

MIT License.

Copyright © 2026 Chen Zhu, Xiaolu Wang, Weilong Zhang.

Based on pAI/MSc by Mahmoud Abdelmoneum, Pierfrancesco Beneventano, and Tomaso Poggio.
