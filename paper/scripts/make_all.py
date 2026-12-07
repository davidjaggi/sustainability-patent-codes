#!/usr/bin/env python3
"""Generate all figures (PDF) and tables (booktabs .tex) of the paper.

Reads the shipped code lists read-only (paths relative to the repository root, via the
`patentcodes` loader) and writes to paper/figures/ and paper/tables/.
Run from anywhere:  python paper/scripts/make_all.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PAPER = ROOT / "paper"
sys.path.insert(0, str(ROOT / "src"))
import patentcodes as pc  # noqa: E402
from patentcodes.expand import normalise, parse_code  # noqa: E402

FIG, TAB = PAPER / "figures", PAPER / "tables"
FIG.mkdir(exist_ok=True); TAB.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42})

LABEL = {
    "envtech": "ENV-TECH", "envtech_expanded": "ENV-TECH (expanded)", "ipc_gi": "IPC Green Inv.",
    "y02": "Y02/Y04S", "jee_srivastav": "Jee \\& Srivastav", "iea_epo_2021": "EPO \\& IEA (2021)",
    "popp_2019": "Popp et al.", "aghion_2016": "Aghion et al. (2016)",
    "aghion_benabou_martin_roulet": "Aghion et al. (ABMR)", "dechezlepretre_martin_mohnen": "DMM (2013)",
    "dechezlepretre_muckley_neelakantan": "DMN (2021)",
}
ORDER = ["y02", "envtech", "envtech_expanded", "ipc_gi", "jee_srivastav", "iea_epo_2021", "popp_2019",
         "aghion_2016", "aghion_benabou_martin_roulet", "dechezlepretre_martin_mohnen",
         "dechezlepretre_muckley_neelakantan"]
assert set(ORDER) == set(pc.SCHEMES)
plain = lambda s: LABEL[s].replace("\\&", "&")
data = {s: pc.load(s) for s in ORDER}


def subclass(code: str) -> str | None:
    try:
        return parse_code(code)["subclass"]
    except ValueError:
        return None


def write_tex(name: str, df: pd.DataFrame, colfmt: str, caption_free=True) -> None:
    body = df.to_latex(index=False, escape=False, column_format=colfmt, na_rep="--")
    body = body.replace("\\begin{tabular}", "\\begin{tabular}", 1)
    (TAB / name).write_text(body)


# ---------------------------------------------------------------- Table 1: scheme overview
rows = []
for s in ORDER:
    d = data[s]
    codes = d["code"].map(normalise)
    syst = ", ".join(sorted(d["code_system"].unique()))
    cats = ", ".join(sorted(d["category"].unique())) if "category" in d else "--"
    rows.append({"Scheme": LABEL[s], "Rows": f"{len(d):,}", "Unique codes": f"{codes.nunique():,}",
                 "Subclasses": f"{d['code'].map(subclass).dropna().nunique():,}",
                 "System": syst.replace("/", "/"), "Categories": cats})
write_tex("scheme_overview.tex", pd.DataFrame(rows), "lrrrll")

# ---------------------------------------------------------------- Figure 1: rows per scheme by category
fig, ax = plt.subplots(figsize=(6.2, 3.3))
cat_colors = {"clean": "#2a7f62", "grey": "#9a9a9a", "dirty": "#7a4a21", "fossil": "#7a4a21",
              "other": "#c9b458", "(no category)": "#4c72b0"}
ys = np.arange(len(ORDER))[::-1]
for y, s in zip(ys, ORDER):
    d = data[s]
    counts = d["category"].value_counts() if "category" in d else pd.Series({"(no category)": len(d)})
    left = 0
    for c, n in counts.items():
        ax.barh(y, n, left=left, color=cat_colors.get(c, "#888"), edgecolor="white", lw=.5)
        left += n
    ax.text(left + 15, y, f"{left:,}", va="center", fontsize=7)
ax.set_yticks(ys); ax.set_yticklabels([plain(s) for s in ORDER])
ax.set_xlim(0, 5200)
ax.set_xlabel("Rows (code or range entries)")
handles = [plt.Rectangle((0, 0), 1, 1, color=cat_colors[c]) for c in
           ["clean", "grey", "dirty", "other", "(no category)"]]
ax.legend(handles, ["clean", "grey", "dirty / fossil", "other", "no category label"],
          frameon=False, loc="lower right", fontsize=7)
fig.tight_layout(); fig.savefig(FIG / "rows_per_scheme.pdf"); plt.close(fig)

# ---------------------------------------------------------------- Table 2: categories x scheme
cat_rows = []
for s in ORDER:
    d = data[s]
    if "category" not in d:
        continue
    vc = d["category"].replace({"fossil": "dirty"}).value_counts()
    cat_rows.append({"Scheme": LABEL[s], **{c: int(vc.get(c, 0)) for c in ["clean", "grey", "dirty", "other"]}})
write_tex("categories.tex", pd.DataFrame(cat_rows), "lrrrr")

# ---------------------------------------------------------------- Figure 2: subclass-level overlap
sets = {s: set(data[s]["code"].map(subclass).dropna()) for s in ORDER if s != "y02"}
sets_all = dict(sets)
# Y02/Y04S is defined by its nine top-level subclasses (Y02A.. Y04S)
sets_all["y02"] = set(data["y02"]["code"])
names = [s for s in ORDER]
M = np.zeros((len(names), len(names)))
for i, a in enumerate(names):
    for j, b in enumerate(names):
        A, B = sets_all[a], sets_all[b]
        M[i, j] = len(A & B) / len(A | B) if A | B else np.nan
fig, ax = plt.subplots(figsize=(5.6, 4.6))
im = ax.imshow(M, cmap="viridis", vmin=0, vmax=1)
ax.set_xticks(range(len(names))); ax.set_yticks(range(len(names)))
ax.set_xticklabels([plain(s) for s in names], rotation=60, ha="right")
ax.set_yticklabels([plain(s) for s in names])
for i in range(len(names)):
    for j in range(len(names)):
        ax.text(j, i, f"{M[i, j]:.2f}", ha="center", va="center", fontsize=5.5,
                color="white" if M[i, j] < .6 else "black")
fig.colorbar(im, ax=ax, shrink=.8, label="Jaccard index of CPC/IPC subclass sets")
fig.tight_layout(); fig.savefig(FIG / "subclass_overlap.pdf"); plt.close(fig)

# ---------------------------------------------------------------- Table 3: exact-code overlap of the three comparison schemes
tri = {"ENV-TECH (expanded)": set(data["envtech_expanded"]["code"].map(normalise)),
       "IPC Green Inv.": set(data["ipc_gi"]["code"].map(normalise))}
a, b = tri.values()
ov = pd.DataFrame([{"Quantity": "Unique codes, ENV-TECH (expanded)", "Value": f"{len(a):,}"},
                   {"Quantity": "Unique codes, IPC Green Inventory", "Value": f"{len(b):,}"},
                   {"Quantity": "Identical code strings in both", "Value": f"{len(a & b):,}"},
                   {"Quantity": "Only ENV-TECH (expanded)", "Value": f"{len(a - b):,}"},
                   {"Quantity": "Only IPC Green Inventory", "Value": f"{len(b - a):,}"}])
write_tex("exact_overlap.tex", ov, "lr")

# ---------------------------------------------------------------- Table 4: Y02/Y04S
y = data["y02"][["code", "title"]].rename(columns={"code": "Code", "title": "Title"})
write_tex("y02.tex", y, "ll")

# ---------------------------------------------------------------- Figure 3 + Table 5: hierarchy / top-level composition
et = data["envtech_expanded"].copy()
et["l1"] = et["level_1"]
et_names = {"1": "Environmental mgmt", "2": "Water adaptation", "3": "Energy (mitigation)",
            "4": "GHG capture", "5": "Transport (mitigation)", "6": "Buildings (mitigation)"}
ipg = data["ipc_gi"]
fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.6))
c1 = data["envtech"].groupby("level_1").size()
short = {"1": "Environmental management", "2": "Water adaptation", "4": "Mitigation: energy",
         "5": "GHG capture/storage", "6": "Mitigation: transport", "7": "Mitigation: buildings"}
c1.index = [i.split(".")[0] + ". " + short[i.split(".")[0]] for i in c1.index]
c1.sort_values().plot.barh(ax=axs[0], color="#4c72b0"); axs[0].set_title("ENV-TECH, level 1", fontsize=8)
c2 = ipg.groupby("topic_1").size().sort_values(); c2.index = [i.capitalize().replace("Administrative, regulatory or design aspects", "Admin., regulatory, design") for i in c2.index]
c2.plot.barh(ax=axs[1], color="#55a868"); axs[1].set_title("IPC Green Inv., top level", fontsize=8)
for a_ in axs:
    a_.set_ylabel(""); a_.set_xlabel("Rows")
fig.tight_layout(); fig.savefig(FIG / "top_level_composition.pdf"); plt.close(fig)

env = data["envtech"]
hier = pd.DataFrame([
    {"Scheme": "Y02/Y04S", "Hierarchy shipped": "subclass only", "Levels": "1", "Nodes": "9"},
    {"Scheme": "ENV-TECH", "Hierarchy shipped": "level\\_1 / level\\_2 / level\\_3",
     "Levels": "3", "Nodes": f"{env['level_1'].nunique()} / {env['level_2'].nunique()} / {env['level_3'].nunique()}"},
    {"Scheme": "ENV-TECH (expanded)", "Hierarchy shipped": "level 1 + topic", "Levels": "2",
     "Nodes": f"{et['level_1'].nunique()} / {et['topic'].nunique()}"},
    {"Scheme": "IPC Green Inv.", "Hierarchy shipped": "topic\\_1 / topic\\_2 / topic", "Levels": "3",
     "Nodes": f"{ipg['topic_1'].nunique()} / {ipg['topic_2'].replace('', np.nan).nunique()} / {ipg['topic'].nunique()}"},
    {"Scheme": "Jee \\& Srivastav", "Hierarchy shipped": "category / sector / subsector", "Levels": "3",
     "Nodes": (lambda d: f"{d['category'].nunique()} / {d['sector'].nunique()} / {d['subsector'].nunique()}")(data['jee_srivastav'])},
])
write_tex("hierarchy.tex", hier, "llcc")

# ---------------------------------------------------------------- Table 6: Jee & Srivastav category x sector
js = data["jee_srivastav"].pivot_table(index="category", columns="sector", values="code", aggfunc="count", fill_value=0)
js = js.reindex(["clean", "grey", "dirty"]).reset_index().rename(columns={"category": "Category"})
write_tex("jee_srivastav_matrix.tex", js, "l" + "r" * (js.shape[1] - 1))

# ---------------------------------------------------------------- Table 7: code granularity (subclass / group / subgroup level)
def level(code):
    try:
        p = parse_code(code)
    except ValueError:
        return "unparsed"
    if len(p["subclass"]) == 3: return "class"
    if p["group"] is None: return "subclass"
    if p["subgroup"] is None: return "main group"
    return "subgroup"
lv_cols = ["class", "subclass", "main group", "subgroup", "unparsed"]
gr = []
for s in ORDER:
    vc = data[s]["code"].map(level).value_counts()
    gr.append({"Scheme": LABEL[s], **{c: int(vc.get(c, 0)) for c in lv_cols}})
gr = pd.DataFrame(gr)
gr = gr.loc[:, ["Scheme"] + [c for c in lv_cols if c == "Scheme" or gr[c].sum() > 0]]
write_tex("granularity.tex", gr, "l" + "r" * (gr.shape[1] - 1))
print("wrote", sorted(p.name for p in FIG.iterdir()), sorted(p.name for p in TAB.iterdir()))
