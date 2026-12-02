"""Draw the V2 documentation figures from saved results; never fit a model."""
from pathlib import Path
from itertools import combinations
import shutil
import subprocess
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/model_results"
OUT = ROOT / "assets/figures"
DIAGRAMS = ROOT / "assets/diagrams"
OUT.mkdir(parents=True, exist_ok=True)
DIAGRAMS.mkdir(parents=True, exist_ok=True)
INK, TEAL, BLUE, ORANGE, GRAY = "#17334b", "#168a8b", "#536f9b", "#d18b32", "#8d9aa8"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
    "text.color": INK, "axes.titleweight": "bold", "savefig.facecolor": "white"})

def read(name):
    return pd.read_csv(DATA / ("05D_" + name + ".csv"), float_precision="round_trip")

def save(fig, name):
    fig.savefig(OUT / (name + ".png"), dpi=180, bbox_inches="tight")
    fig.savefig(OUT / (name + ".svg"), bbox_inches="tight")
    plt.close(fig)

scores = read("outer_scores")
s = scores[scores.lead.eq(1)]
order = ("SEARCH", "YOUTUBE", "APPLE", "AMAZON")
arms = ["F" + ("_" + "_".join(c) if c else "")
        for k in range(5) for c in combinations(order, k)]
models = ["M1_STATE", "M2_GAM", "M3_BART", "RF"]
labels = ["State", "GAM", "Restricted BART", "RF"]
matrix = s[s.variant.isin(arms)].pivot(index="variant", columns="model_id", values="MAE").reindex(index=arms, columns=models)
short = {"SEARCH": "Search", "YOUTUBE": "YouTube", "APPLE": "Apple reviews", "AMAZON": "Amazon"}
rowlabels = ["Financial only" if a == "F" else "Financial + " + " + ".join(short[v] for v in a[2:].split("_")) for a in arms]
fig, ax = plt.subplots(figsize=(11.5, 10))
cmap = LinearSegmentedColormap.from_list("error_scale", ["#e1f1ef", "#fff7e7", "#dc9f76"])
im = ax.imshow(matrix.to_numpy(), cmap=cmap, aspect="auto")
ax.set_xticks(range(4), labels, fontsize=12)
ax.set_yticks(range(16), rowlabels, fontsize=10)
ax.tick_params(length=0)
ax.xaxis.tick_top()
for row in range(16):
    for col in range(4):
        ax.text(col, row, f"{matrix.iloc[row,col]:.2f}", ha="center", va="center", fontsize=11,
                weight="bold" if (row == 0 or (row == arms.index("F_YOUTUBE_AMAZON") and col == 1)) else "normal")
for spine in ax.spines.values(): spine.set_visible(False)
fig.suptitle("Adding more sources does not always lower error", fontsize=19, x=.52, y=1.01)
fig.text(.08, -.005, "MAE, USD millions • Lower is better • All 64 cells use the same 8 target quarters: 2024 Q2–2026 Q1.\nThese are fixed source sets. Small-feature selection is a separate RF experiment.", fontsize=10)
fig.colorbar(im, ax=ax, fraction=.035, pad=.03).set_label("Historical MAE (USD millions)")
save(fig, "all_source_combinations")

outer = read("outer_predictions")
rf = outer[outer.model_id.eq("RF") & outer.lead.eq(1)]
paired = rf[rf.variant.eq("F")][["target_quarter", "absolute_error_usd_m"]].merge(
    rf[rf.variant.eq("JOINT_SELECTED")][["target_quarter", "absolute_error_usd_m"]],
    on="target_quarter", suffixes=("_financial", "_joint"), validate="one_to_one").sort_values("target_quarter")
gain = paired.absolute_error_usd_m_financial - paired.absolute_error_usd_m_joint
fig, ax = plt.subplots(figsize=(11, 5.6))
bars = ax.bar(paired.target_quarter, gain, color=[TEAL if v > 0 else ORANGE for v in gain], width=.62)
ax.axhline(0, color=INK, lw=1)
ax.set_ylim(-43,48)
ax.set_ylabel("Financial error minus joint-model error\nUSD millions")
ax.set_title("RF joint selection won 4 quarters and lost 4", fontsize=19, loc="left", pad=20)
for b,v in zip(bars,gain):
    ax.text(b.get_x()+b.get_width()/2, v+(1.6 if v>=0 else -1.8), f"{v:+.1f}", ha="center", va="bottom" if v>=0 else "top", weight="bold")
ax.grid(axis="y", alpha=.16)
ax.set_axisbelow(True)
fig.text(.125, -.025, "Above zero: joint selection helped. Below zero: the financial baseline was better.\nAverage MAE fell from 85.98 to 79.38 (7.68%), but improvement was not steady across quarters.", fontsize=10)
save(fig, "quarter_by_quarter_gains")

ret = read("retained_by_source")
ret = ret[ret.model_id.eq("RF") & ret.lead.eq(1)].set_index("source").reindex(order)
fig, ax = plt.subplots(figsize=(10, 4.5))
y = np.arange(4)
ax.barh(y, ret.eligible, color="#e3e9ee", height=.58, label="Eligible features")
ax.barh(y, ret.retained, color=TEAL, height=.58, label="Retained together")
ax.set_yticks(y, ["Search", "YouTube", "Apple reviews", "Amazon accessories"])
ax.invert_yaxis()
ax.set_xlim(0,10)
ax.set_xticks(range(11))
ax.set_xlabel("Number of small features")
ax.set_title("The selected model uses 18 features together", fontsize=19, loc="left", pad=18)
for i,row in enumerate(ret.itertuples()):
    ax.text(row.eligible+.18,i,f"{row.retained} of {row.eligible}", va="center",weight="bold")
ax.legend(frameon=False,loc="lower right")
fig.text(.125,-.03,"Counts exclude financial and coverage controls. They are not source weights or causal contributions.",fontsize=10)
save(fig, "retained_features")

forward = read("forward_forecasts")
q4 = forward[forward.target_quarter.eq("2026Q4")]
cases = [("M1_STATE","F","State: financial"),("M2_GAM","F","GAM: financial"),
         ("M3_BART","F","BART: financial"),("RF","F","RF: financial"),
         ("M2_GAM","F_YOUTUBE_AMAZON","GAM: financial + YouTube + Amazon"),
         ("RF","JOINT_SELECTED","RF: jointly selected features")]
fig, ax = plt.subplots(figsize=(11.5,5.8))
for i,(model,variant,label) in enumerate(cases):
    row=q4[q4.model_id.eq(model)&q4.variant.eq(variant)].iloc[0]
    color=TEAL if i==4 else ORANGE if i==5 else BLUE
    ax.plot([row.p10,row.p90],[i,i],color=color,lw=5,solid_capstyle="round",alpha=.7)
    ax.scatter(row.point_usd_m,i,color=color,s=70,zorder=3)
    ax.text(row.point_usd_m,i-.18,f"{row.point_usd_m:.1f}",ha="center",va="bottom",fontsize=10,weight="bold")
ax.set_yticks(range(len(cases)),[c[2] for c in cases],fontsize=10.5)
ax.set_ylim(len(cases)-.6,-.7)
ax.set_xlim(650,1260)
ax.set_xlabel("2026 Q4 U.S. revenue estimate (USD millions)")
ax.grid(axis="x",alpha=.2)
ax.set_axisbelow(True)
ax.set_title("One target quarter; different model estimates",fontsize=19,loc="left",pad=18)
fig.text(.125,-.025,"Dots: predictive medians. Lines: native 80% intervals, not calibrated guarantees.\nQ3 features • December 2, 2026 snapshot • Q4 actual revenue is not scored.",fontsize=10)
save(fig,"q4_forecasts")

conf=pd.read_csv(DATA/"confirmation_one_quarter/05D_Q2_Q3_one_quarter_confirmation.csv",float_precision="round_trip")
cases=[("F","Financial",BLUE),("JOINT_SELECTED","Joint selected",TEAL),("V1_SEARCH_REBASED","Matched V1 method",GRAY)]
fig,ax=plt.subplots(figsize=(9,5.3))
x=np.arange(2); width=.23
for j,(variant,label,color) in enumerate(cases):
    values=conf[conf.model_id.eq("RF")&conf.variant.eq(variant)].set_index("target_quarter").reindex(["2026Q2","2026Q3"]).absolute_error_usd_m.to_numpy()
    bars=ax.bar(x+(j-1)*width,values,width,color=color,label=label)
    ax.bar_label(bars,labels=[f"{v:.1f}" for v in values],padding=4,fontsize=11)
ax.set_xticks(x,["2026 Q2\nQ1 features; May origin","2026 Q3\nQ2 features; August origin"])
ax.set_ylabel("Absolute forecast error (USD millions)")
ax.set_ylim(0,93)
ax.set_title("The joint model's gain did not hold in Q3",fontsize=19,loc="left",pad=18)
ax.legend(frameon=False,loc="upper left")
ax.grid(axis="y",alpha=.16); ax.set_axisbelow(True)
fig.text(.125,-.06,"Both predictions use frozen pre-Q2 feature plans and a one-quarter target.\nThese outcomes were already viewed earlier in the project; they are confirmation cases, not a new blind test.",fontsize=10)
save(fig,"q2_q3_confirmation")

workflow='''digraph G {
 graph [rankdir=TB,bgcolor="white",pad="0.3",nodesep="0.35",ranksep="0.42",fontname="DejaVu Sans",label="From a company question to a testable forecast",labelloc=t,fontsize=22,fontcolor="#17334b"];
 node [shape=box,style="rounded,filled",fillcolor="#eef4f7",color="#c1d0da",fontname="DejaVu Sans",fontsize=14,fontcolor="#17334b",margin="0.2,0.14"];
 edge [color="#6e8799",arrowsize=.7,penwidth=1.4];
 q [label="QUESTION\nCan product signals improve Dexcom revenue estimates?",fillcolor="#17334b",fontcolor="white",color="#17334b"];
 f [label="FINANCIAL BASE\nReported revenue, growth and release dates"];
 d [label="PRODUCT SIGNALS\nSearch, YouTube comments, Apple reviews, accessories"];
 c [label="CLEAN AND ALIGN\nMatch products, dates and quarters; keep gaps visible"];
 x [label="BUILD SMALL FEATURES\nLevels, changes, spread, activity and coverage"];
 b [label="FINANCIAL REFERENCE\nWhat can the simpler data predict?"];
 j [label="JOINT MODELS\n4 algorithms; 16 source sets; RF feature selection"];
 t [label="COMPARE FAIRLY\nSame historical quarters; then Q2/Q3 confirmation",fillcolor="#e0efed",color="#168a8b"];
 r [label="V2 RESULT\nQ4 estimate + intervals + useful and failed signals",fillcolor="#168a8b",fontcolor="white",color="#168a8b"];
 v [label="NEXT RESEARCH\nFinancial scenarios, valuation and broader company tests",style="rounded,dashed",fillcolor="white",color="#d18b32"];
 {rank=same;f;d;} {rank=same;b;j;}
 q->f; q->d; f->c;d->c;c->x;x->b;x->j;b->t;j->t;t->r;r->v[style=dashed];
}'''
v3='''digraph G {
 graph [rankdir=TB,bgcolor="white",pad="0.3",nodesep="0.45",ranksep="0.55",fontname="DejaVu Sans",label="V3: the next research layers",labelloc=t,fontsize=23,fontcolor="#17334b"];
 node [shape=box,style="rounded,filled",fillcolor="#e8f2f1",color="#168a8b",fontname="DejaVu Sans",fontsize=15,fontcolor="#17334b",margin="0.23,0.16"];
 edge [color="#6e8799",fontname="DejaVu Sans",fontsize=12,arrowsize=.7];
 e [label="EQUITY RESEARCH\nHow does the business create value?",fillcolor="#17334b",fontcolor="white"];
 a [label="ALTERNATIVE DATA\nObserve activity outside financial reports"];
 q [label="QUANTITATIVE RESEARCH\nTurn a question into a fair numerical test"];
 s [label="STOCK SELECTION\nCompare companies and investment expectations",fillcolor="#fff4e2",color="#d18b32"];
 t [label="STRATEGY RESEARCH\nTest decision rules, risk and trading costs",fillcolor="#fff4e2",color="#d18b32"];
 {rank=same;a;q;}
 e->a[label="evidence"]; e->q[label="methods"];a->q[label="measurable signals"];
 q->s[label="future broader application",style=dashed];e->s[style=dashed];s->t[label="future strategy layer",style=dashed];
}'''
for name,source in [("research_workflow",workflow),("v3_research_map",v3)]:
    dot=DIAGRAMS/(name+".dot")
    dot.write_text(source,encoding="utf-8")
    if shutil.which("dot"):
        for ext in ("png","svg"):
            subprocess.run(["dot","-T"+ext,"-Gdpi=140",str(dot),"-o",str(OUT/(name+"."+ext))],check=True)
print("Saved five result charts and two research diagrams. No models were fitted.")
