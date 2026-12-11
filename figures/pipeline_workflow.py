# Workflow-structure figure for the pAI-Econ-claude manuscript (AAAI / PRIMA).
# Renders the 13(+1)-stage pipeline with quality gates, HiL checkpoints, and
# the novel components highlighted. Outputs vector PDF + 300-dpi PNG.

import os
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

# ----------------------------------------------------------------- palette --
INK = "#37332F"
SUB = "#5D5852"
FILE_TX = "#7A746C"

STAGE_FC, STAGE_EC = "#F7F6F3", "#8A847C"
NOV_FC, NOV_EC = "#E2F1EC", "#007864"
GATE_FC, GATE_EC, GATE_TX = "#FCF1DC", "#C08328", "#7A4E0C"
NGATE_FC, NGATE_EC, NGATE_TX = "#D9EEE7", "#007864", "#00584A"
HIL_FC, HIL_EC, HIL_TX = "#E4EDFA", "#4A73B4", "#24477E"
STOP_FC, STOP_EC, STOP_TX = "#FBE3E3", "#C24848", "#8F2626"
ARROW = "#57534E"
SIDEBAR_FC = "#FAF9F7"

FIG_W, FIG_H = 13.0, 8.5

fig = plt.figure(figsize=(FIG_W, FIG_H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")

# --------------------------------------------------------------- geometry ---
COLS = [14.5, 41.0, 67.5]          # column centers
BW = 21.0                          # stage box width
BH = 9.5                           # stage box height
ROWS = [84.0, 67.5, 51.0, 34.5, 18.0]

CHIP_H = 2.9
CHIP_FS = 6.0


def chip_w(text, fs=CHIP_FS):
    return len(text) * 0.335 * (fs / 6.0) + 2.6


def draw_chip(x, y, text, kind, fs=CHIP_FS):
    """Small rounded badge centered at (x, y)."""
    styles = {
        "gate": (GATE_FC, GATE_EC, GATE_TX),
        "ngate": (NGATE_FC, NGATE_EC, NGATE_TX),
        "hil": (HIL_FC, HIL_EC, HIL_TX),
        "stop": (STOP_FC, STOP_EC, STOP_TX),
    }
    fc, ec, tx = styles[kind]
    w = chip_w(text, fs)
    ax.add_patch(FancyBboxPatch((x - w / 2, y - CHIP_H / 2), w, CHIP_H,
                                boxstyle="round,pad=0,rounding_size=1.1",
                                fc=fc, ec=ec, lw=1.0, zorder=6))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs,
            color=tx, zorder=7,
            fontweight="bold" if kind == "stop" else "normal")
    return w


def draw_badge(x, y, n):
    """Numbered teal circle badge."""
    ax.scatter([x], [y], s=115, c=NOV_EC, zorder=9)
    ax.text(x, y, str(n), ha="center", va="center", fontsize=6.5,
            color="white", fontweight="bold", zorder=10)


def draw_stage(cx, cy, title, desc, fname, novel=False, dashed=False,
               badge=None, extra=None, output=False, badge_right=False):
    fc = NOV_FC if novel else ("white" if output else STAGE_FC)
    ec = NOV_EC if novel else ("#37332F" if output else STAGE_EC)
    ax.add_patch(FancyBboxPatch((cx - BW / 2, cy - BH / 2), BW, BH,
                                boxstyle="round,pad=0,rounding_size=1.3",
                                fc=fc, ec=ec,
                                lw=1.6 if (novel or output) else 1.1,
                                ls=(0, (4, 2)) if dashed else "-",
                                zorder=4))
    star = "★ " if novel else ""
    ax.text(cx, cy + BH / 2 - 1.9, star + title, ha="center", va="center",
            fontsize=7.6, fontweight="bold",
            color=NOV_EC if novel else INK, zorder=5)
    wrapped = textwrap.fill(desc, 42)
    n_lines = wrapped.count("\n") + 1
    ax.text(cx, cy + 0.5 - (0.0 if n_lines > 1 else 0.5), wrapped,
            ha="center", va="center", fontsize=6.1, color=SUB,
            zorder=5, linespacing=1.25)
    ax.text(cx, cy - BH / 2 + 1.3, fname, ha="center", va="center",
            fontsize=5.4, color=FILE_TX, family="monospace", zorder=5)
    if extra:
        ax.text(cx, cy - BH / 2 + 2.9, extra, ha="center", va="center",
                fontsize=5.4, color=STOP_TX, fontweight="bold", zorder=5)
    if badge:
        bx = cx + BW / 2 - 0.4 if badge_right else cx - BW / 2 + 0.4
        draw_badge(bx, cy + BH / 2 - 0.4, badge)


def varrow(x, y_from, y_to, dashed=False):
    ax.annotate("", xy=(x, y_to), xytext=(x, y_from),
                arrowprops=dict(arrowstyle="-|>", color=ARROW, lw=1.3,
                                ls="--" if dashed else "-",
                                mutation_scale=11), zorder=3)


def harrow(y, x_from, x_to, dashed=False):
    ax.annotate("", xy=(x_to, y), xytext=(x_from, y),
                arrowprops=dict(arrowstyle="-|>", color=ARROW, lw=1.3,
                                ls="--" if dashed else "-",
                                mutation_scale=11), zorder=3)


# ------------------------------------------------------------------ title ---
ax.text(41, 96.6, "pAI-Econ-claude:  Human-in-the-Loop Theoretical Economics "
        "Research Pipeline", ha="center", va="center", fontsize=12,
        fontweight="bold", color=INK)
ax.text(41, 93.2, "intuition → puzzle → model → propositions → "
        "proofs → manuscript      |      13 stages (+1 optional)  ·  "
        "9 quality gates (+1)  ·  6 human checkpoints (+3)",
        ha="center", va="center", fontsize=7.2, color=SUB)

# ----------------------------------------------------------------- stages ---
c1, c2, c3 = COLS
r1, r2, r3, r4, r5 = ROWS

# column 1 (top -> bottom)
draw_stage(c1, r1, "Stage 0 · Intake",
           "Structure the raw intuition: mechanism, agents, economic tension",
           "research_intake.md")
draw_stage(c1, r2, "Stage 1 · Puzzle Refinement",
           "Sharpen the idea into a well-posed research puzzle",
           "research_puzzle.md")
draw_stage(c1, r3, "Stage 2 · Literature Positioning",
           "Position against prior work; every citation web-verified before it is written",
           "literature_positioning.md")
draw_stage(c1, r4, "Stage 2a · Empirical Reality Check",
           "Web-check the setting's factual premises; label each claim: supported / stylized / unverified / potentially false",
           "empirical_reality_check.md", novel=True, badge=1)
draw_stage(c1, r5, "Stage 3 · Theory Persona Council",
           "5 adversarial personas, 2 rounds: theorist, math referee, intuition, positioning, skeptic",
           "persona_council.md")

# column 2 (bottom -> top)
draw_stage(c2, r5, "Stage 3b · Canonical Model Matching",
           "Match to a curated canonical model library; inherit structure; verify theory lineage",
           "canonical_model_match.md", novel=True, badge=2)
draw_stage(c2, r4, "Stage 4 · Model Primitives",
           "Agents, timing, information, actions; fix the equilibrium concept",
           "model_primitives.md")
draw_stage(c2, r3, "Stage 5 · Assumption Audit",
           "Separate load-bearing assumptions from simplifying ones",
           "assumption_audit.md")
draw_stage(c2, r2, "Stage 6 · Proposition Generator",
           "Candidate propositions with mechanism and verified literature hooks",
           "candidate_propositions.md")
draw_stage(c2, r1, "Stage 7 · Proof Sketch",
           "Proof strategy and key steps for every candidate proposition",
           "proof_sketches.md")

# column 3 (top -> bottom)
draw_stage(c3, r1, "Stage 7b · Numerical Simulation",
           "Optional: runs only on explicit researcher opt-in; counterexamples block propositions",
           "numerical_simulation_report.md", novel=True, dashed=True, badge=4,
           badge_right=True,
           extra="HiL-N2 ★ hard stop before any code runs")
draw_stage(c3, r2, "Stage 8 · Counterexample Finder",
           "Stress-test every claim; researcher resolves each break",
           "counterexamples_and_edge_cases.md")
draw_stage(c3, r3, "Stage 9 · Economic Interpretation",
           "Mechanism meaning, welfare implications, testable predictions",
           "economic_interpretation.md")
draw_stage(c3, r4, "Stage 10 · Manuscript",
           "Complete LaTeX paper; bibliography restricted to web-verified references",
           "manuscript.tex")
draw_stage(c3, r5, "Output · Academic PDF",
           "pdflatex compilation, released only after Gate 6 passes",
           "manuscript.pdf", output=True)

# ------------------------------------------------- arrows within columns ----
gap_mid = (ROWS[0] - ROWS[1]) / 2.0  # 8.25

# column 1 downward
for a, b in [(r1, r2), (r2, r3), (r3, r4), (r4, r5)]:
    varrow(c1, a - BH / 2, b + BH / 2)
# column 2 upward
for a, b in [(r5, r4), (r4, r3), (r3, r2), (r2, r1)]:
    varrow(c2, a + BH / 2, b - BH / 2)
# column 3 downward
for a, b in [(r1, r2), (r2, r3), (r3, r4), (r4, r5)]:
    varrow(c3, a - BH / 2, b + BH / 2)

# ------------------------------------------- chips on vertical connectors ---
def mid(a, b):
    return (a + b) / 2.0


def two_chips(x, y, spec1, spec2):
    t1, k1 = spec1
    t2, k2 = spec2
    w1, w2 = chip_w(t1), chip_w(t2)
    gap = 1.2
    total = w1 + w2 + gap
    x1 = x - total / 2 + w1 / 2
    x2 = x + total / 2 - w2 / 2
    draw_chip(x1, y, t1, k1)
    draw_chip(x2, y, t2, k2)


# col 1
draw_chip(c1, mid(r2, r1), "HiL-1", "hil")                               # 1->2
draw_chip(c1, mid(r3, r2), "Gate 1 · Novelty Risk", "gate")          # 2->2a
two_chips(c1, mid(r4, r3), ("★ Gate 1b · Reality Fit", "ngate"),
          ("HiL-2", "hil"))                                              # 2a->3
# col 2
two_chips(c2, mid(r5, r4), ("★ Gate 2b · Canonical Fit", "ngate"),
          ("★ Gate 2c · Lineage", "ngate"))                      # 3b->4
two_chips(c2, mid(r4, r3), ("Gate 2 · Coherence", "gate"),
          ("HiL-4 ★ HARD STOP", "stop"))                              # 4->5
draw_badge(c2 + chip_w("Gate 2 · Coherence") / 2
           + chip_w("HiL-4 ★ HARD STOP") + 1.2
           - (chip_w("Gate 2 · Coherence")
              + chip_w("HiL-4 ★ HARD STOP") + 1.2) / 2
           + chip_w("HiL-4 ★ HARD STOP") / 2 + 1.6,
           mid(r4, r3), 3)
two_chips(c2, mid(r2, r1), ("Gate 3 · Non-triviality", "gate"),
          ("HiL-5", "hil"))                                              # 6->7
# col 3
two_chips(c3, mid(r1, r2), ("Gate 4b · Numerics", "gate"),
          ("HiL-N3", "hil"))                                             # 7b->8
draw_chip(c3, mid(r2, r3), "HiL-6", "hil")                               # 8->9
draw_chip(c3, mid(r3, r4), "Gate 5 · Economic Meaning", "gate")      # 9->10
two_chips(c3, mid(r4, r5), ("★ Gate 6 · Math Review", "ngate"),
          ("Refs re-verified", "ngate"))                                 # 10->PDF
draw_badge(c3 + (chip_w("★ Gate 6 · Math Review")
                 + chip_w("Refs re-verified") + 1.2) / 2 + 2.2,
           mid(r4, r5), 5)

# ------------------------------------------------- column transitions -------
# Stage 3 -> Stage 3b (horizontal, bottom row)
harrow(r5, c1 + BW / 2, c2 - BW / 2)
draw_chip((c1 + c2) / 2, r5, "HiL-3", "hil")

# Stage 7 -> Stage 7b (horizontal, top row, dashed = opt-in)
harrow(r1, c2 + BW / 2, c3 - BW / 2, dashed=True)
xmid = (c2 + c3) / 2
draw_chip(xmid, r1 + BH / 2 - 1.0, "Gate 4 · Proof Integrity", "gate")
draw_chip(xmid, r1 - BH / 2 + 1.0, "HiL-N1 · simulate?", "stop")
ax.text(xmid, r1 + 1.6, "YES", ha="center", va="center", fontsize=5.6,
        fontweight="bold", color=ARROW, zorder=8)

# Stage 7 -> Stage 8 bypass (skip 7b)
ax.annotate("", xy=(c3 - BW / 2 - 0.3, r2 + 2.2),
            xytext=(c2 + BW / 2 + 0.3, r1 - BH / 2 + 0.3),
            arrowprops=dict(arrowstyle="-|>", color=ARROW, lw=1.2,
                            connectionstyle="arc3,rad=-0.35",
                            mutation_scale=10), zorder=3)
ax.text(xmid + 0.4, r1 - BH / 2 - 3.4, "NO: skip", ha="center", va="center",
        fontsize=5.6, color=ARROW, style="italic", zorder=8)

# ------------------------------------------------------------- sidebar ------
SBX0, SBX1 = 79.8, 99.4
sb_cx = (SBX0 + SBX1) / 2
ax.add_patch(FancyBboxPatch((SBX0, 12.0), SBX1 - SBX0, 78.5,
                            boxstyle="round,pad=0,rounding_size=1.3",
                            fc=SIDEBAR_FC, ec="#C9C4BC", lw=1.0, zorder=2))
ax.text(sb_cx, 88.0, "NOVEL COMPONENTS", ha="center", va="center",
        fontsize=8.2, fontweight="bold", color=NOV_EC, zorder=5)
ax.plot([SBX0 + 1.5, SBX1 - 1.5], [86.3, 86.3], color="#C9C4BC", lw=0.8,
        zorder=5)

sidebar_items = [
    (1, "Empirical reality check (Stage 2a + Gate 1b)",
     "Web evidence screens the model's factual premises before any modeling. "
     "Claims are labeled supported, stylized, unverified, or potentially "
     "false; false premises reroute the pipeline."),
    (2, "Canonical model matching (Stage 3b + Gates 2b, 2c)",
     "New models inherit from a curated canonical model library, with the "
     "theory lineage made explicit and gated."),
    (3, "Layered human control (6 + 3 checkpoints)",
     "Hard stops where errors are irreversible: fixing the equilibrium "
     "concept (HiL-4) and executing any simulation code (HiL-N2)."),
    (4, "Opt-in numerical module (Stage 7b)",
     "Never runs by default. Numerical counterexamples block the affected "
     "propositions from the manuscript until the researcher resolves them."),
    (5, "Anti-hallucination safeguards",
     "Citations enter any output only after web verification. Gate 6 "
     "independently re-derives every result from the model primitives "
     "before the PDF is compiled."),
]

y = 83.2
for n, head, body in sidebar_items:
    draw_badge(SBX0 + 2.2, y, n)
    head_w = textwrap.fill(head, 36)
    ax.text(SBX0 + 4.2, y + 0.1, head_w, ha="left", va="center", fontsize=6.4,
            fontweight="bold", color=INK, zorder=5, linespacing=1.2)
    y -= 2.4 * (head_w.count("\n") + 1) + 0.4
    body_w = textwrap.fill(body, 52)
    ax.text(SBX0 + 1.6, y + 0.6, body_w, ha="left", va="top", fontsize=5.9,
            color=SUB, zorder=5, linespacing=1.35)
    y -= 2.1 * (body_w.count("\n") + 1) + 2.6

# -------------------------------------------------------------- legend ------
LY = 6.8
lx = 5.0
ax.text(lx, LY, "Legend:", fontsize=6.6, fontweight="bold", color=INK,
        va="center")
lx += 6.5


def legend_box(x, label, fc, ec, dashed=False, lw=1.1):
    ax.add_patch(FancyBboxPatch((x, LY - 1.4), 4.4, 2.8,
                                boxstyle="round,pad=0,rounding_size=0.8",
                                fc=fc, ec=ec, lw=lw,
                                ls=(0, (3, 1.6)) if dashed else "-",
                                zorder=6))
    ax.text(x + 5.2, LY, label, fontsize=6.2, color=SUB, va="center")
    return x + 5.2 + len(label) * 0.31 + 2.2


lx = legend_box(lx, "pipeline stage", STAGE_FC, STAGE_EC)
lx = legend_box(lx, "★ novel module", NOV_FC, NOV_EC, lw=1.5)
lx = legend_box(lx, "optional (user opt-in)", NOV_FC, NOV_EC, dashed=True,
                lw=1.5)
lx = legend_box(lx, "quality gate", GATE_FC, GATE_EC)
lx = legend_box(lx, "★ novel gate", NGATE_FC, NGATE_EC)
lx = legend_box(lx, "HiL checkpoint", HIL_FC, HIL_EC)
lx = legend_box(lx, "hard stop", STOP_FC, STOP_EC)

ax.text(5.0, 2.6, "Gate FAIL never auto-loops: the researcher chooses "
        "“loop back to stage X” or “proceed with caveat” "
        "(logged in the gate file).",
        fontsize=6.0, color=STOP_TX, va="center")
ax.text(99.4, 2.6, "pAI-Econ-claude · based on the pAI/MSc pipeline "
        "(Abdelmoneum, Beneventano and Poggio, MIT)",
        fontsize=5.6, color=FILE_TX, va="center", ha="right")

# --------------------------------------------------------------- output -----
out_dir = os.path.dirname(os.path.abspath(__file__))
fig.savefig(os.path.join(out_dir, "pipeline_workflow.pdf"))
fig.savefig(os.path.join(out_dir, "pipeline_workflow.png"), dpi=300)
print("written:", out_dir)
