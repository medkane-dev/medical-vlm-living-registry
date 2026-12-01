"""
Validates YAML registries, generates publication-grade summary charts, and
rebuilds README.md deterministically from structured data + live_feed.json.
"""
import json, os, yaml
from collections import Counter
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIRED_MODEL_FIELDS = [
    "id", "name", "year", "venue", "category", "modality", "architecture",
    "open_weights", "rag_enabled", "interpretability_type", "clinical_validation",
    "fda_clearance_status", "link_verified", "paper_url", "key_metric"
]

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10.2, "axes.titlesize": 12.0,
    "axes.titleweight": "bold", "axes.labelsize": 10.2, "axes.labelweight": "bold",
    "axes.edgecolor": "#CBD5E1", "axes.linewidth": 0.9, "figure.facecolor": "#FFFFFF",
    "axes.facecolor": "#FAFBFD", "savefig.dpi": 220, "savefig.bbox": "tight", "savefig.pad_inches": 0.25,
})

NAVY, TEAL, CORAL, RED, AMBER, SLATE, LIGHT_SLATE, BLUE = (
    "#1E3A5F", "#0F766E", "#C2410C", "#B91C1C", "#D97706", "#475569", "#94A3B8", "#2563EB"
)

def clean_ax(ax, axis="y"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(False)
    ax.grid(True, axis=axis, color="#E2E8F0", linestyle="--", linewidth=0.7)
    ax.set_axisbelow(True)

def load_and_validate():
    with open(os.path.join(ROOT, "data/models.yaml"), "r") as f:
        models_doc = yaml.safe_load(f)
    with open(os.path.join(ROOT, "data/datasets.yaml"), "r") as f:
        datasets_doc = yaml.safe_load(f)
    with open(os.path.join(ROOT, "data/benchmarks.yaml"), "r") as f:
        bench_doc = yaml.safe_load(f)
    live_path = os.path.join(ROOT, "data/live_feed.json")
    live_doc = json.load(open(live_path)) if os.path.exists(live_path) else {}

    models = models_doc["models"]
    for m in models:
        missing = [k for k in REQUIRED_MODEL_FIELDS if k not in m]
        if missing:
            raise ValueError(f"Model {m.get('id')} missing fields: {missing}")
    return models, datasets_doc["datasets"], bench_doc["rag_benchmarks"], live_doc

def build_charts(models, datasets, rag_bench):
    paths = []

    # Chart 1: Taxonomy & Open-Weights / Link-Verification Audit
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 4.7))
    cats = ["Generative", "Contrastive", "RAG-Enhanced", "Interpretability", "Clinical Deployment"]
    open_c = [sum(1 for m in models if m["category"] == c and m["open_weights"]) for c in cats]
    closed_c = [sum(1 for m in models if m["category"] == c and not m["open_weights"]) for c in cats]
    y = np.arange(len(cats))
    ax1.barh(y, open_c, color=TEAL, height=0.55, label="Open Weights")
    ax1.barh(y, closed_c, left=open_c, color=LIGHT_SLATE, height=0.55, label="Closed / Unreleased")
    for i, (o, cl) in enumerate(zip(open_c, closed_c)):
        ax1.text(o + cl + 0.12, i, f"{o + cl}", va="center", ha="left", fontsize=9.5, fontweight="bold", color=NAVY)
    ax1.set_yticks(y)
    ax1.set_yticklabels(cats, fontsize=9.5)
    ax1.set_xlim(0, max(o + cl for o, cl in zip(open_c, closed_c)) + 1.5)
    ax1.set_xlabel("Registered Systems (Count)")
    ax1.set_title("Model Landscape by Category & Openness")
    ax1.legend(loc="upper right", fontsize=8.6, frameon=True)
    clean_ax(ax1, "x")

    # Right: Clinical Validation & Link-Audit Status
    val_order = ["Retrospective Benchmark", "Expert Reader Study", "Prospective Clinical Study"]
    val_counts = [sum(1 for m in models if m["clinical_validation"] == v) for v in val_order]
    val_labels = ["Retrospective\nBenchmark Only", "Expert Reader\nStudy", "Prospective\nClinical Study"]
    bars2 = ax2.bar(val_labels, val_counts, color=[NAVY, BLUE, TEAL], width=0.52)
    for b, v in zip(bars2, val_counts):
        ax2.text(b.get_x() + b.get_width()/2, v + 0.25, f"{v} ({int(round(100*v/len(models)))}%)",
                 ha="center", va="bottom", fontsize=9.5, fontweight="bold", color="#1E293B")
    ax2.set_ylim(0, max(val_counts) + 2.5)
    ax2.set_ylabel("Registered Systems (Count)")
    ax2.set_title("Clinical Translation Funnel\n(0 / 15 FDA 510(k) Cleared)")
    clean_ax(ax2, "y")

    fig.suptitle("Medical VLM Living Registry: Architecture Openness & Clinical Validation Audit", fontsize=13.0, fontweight="bold", y=1.02)
    plt.tight_layout()
    p1 = os.path.join(ROOT, "charts/01_taxonomy_and_translation.png")
    fig.savefig(p1); plt.close(fig); paths.append(p1)

    # Chart 2: Dataset Scale & Access Tiers
    fig, ax = plt.subplots(figsize=(10.6, 4.8))
    ds_sorted = sorted(datasets, key=lambda d: d["scale_k"])
    names = [f"{d['name']} ({d['domain']})" for d in ds_sorted]
    scales = [d["scale_k"] for d in ds_sorted]
    cols = [CORAL if "Restricted" in d["access"] else (AMBER if "Controlled" in d["access"] else TEAL) for d in ds_sorted]
    y2 = np.arange(len(names))
    bars = ax.barh(y2, scales, color=cols, height=0.58)
    ax.set_xscale("log")
    for b, d in zip(bars, ds_sorted):
        ax.text(d["scale_k"] * 1.15, b.get_y() + b.get_height()/2,
                f"{d['scale_label']}  [{d['access']}]", va="center", ha="left", fontsize=8.8, fontweight="bold", color="#1E293B")
    ax.set_yticks(y2)
    ax.set_yticklabels(names, fontsize=9.3)
    ax.set_xlim(0.8, 45000)
    ax.set_xlabel("Dataset Scale (Thousands of Images / Reports / Pairs, Log Scale)")
    ax.set_title("Core Medical Imaging Multimodal Datasets: Scale & Governance Access Tier", pad=12)
    clean_ax(ax, "x")
    p2 = os.path.join(ROOT, "charts/02_dataset_scale_and_access.png")
    fig.savefig(p2); plt.close(fig); paths.append(p2)

    # Chart 3: RAG Factual Accuracy vs Baseline & Link Verification Audit
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.7), gridspec_kw={"width_ratios": [1.45, 1]})
    sys_names = [b["system"] for b in rag_bench]
    fac = [b["factual_accuracy"] for b in rag_bench]
    rel = [b["clinical_relevance"] for b in rag_bench]
    ovr = [b["overall_score"] for b in rag_bench]
    x = np.arange(len(sys_names))
    w = 0.25
    b1 = ax1.bar(x - w, fac, width=w, color=NAVY, label="Factual Accuracy (%)")
    b2 = ax1.bar(x,     rel, width=w, color=TEAL, label="Clinical Relevance (%)")
    b3 = ax1.bar(x + w, ovr, width=w, color=AMBER, label="Overall Score (%)")
    for bars in (b1, b2, b3):
        for b in bars:
            v = b.get_height()
            ax1.text(b.get_x() + b.get_width()/2, v + 1.2, f"{v:.1f}", ha="center", va="bottom", fontsize=8.2, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(sys_names, fontsize=9.5)
    ax1.set_ylim(0, 108)
    ax1.set_ylabel("Reported Benchmark Score (%)")
    ax1.set_title("RAG-Enhanced vs. Baseline Medical VLM Performance")
    ax1.legend(loc="lower right", fontsize=8.4, frameon=True)
    clean_ax(ax1, "y")

    # Right: Registry Provenance & Link Integrity Audit
    v_ok = sum(1 for m in models if m["link_verified"])
    v_flag = len(models) - v_ok
    b_aud = ax2.bar(["Verified Primary\nPaper URLs", "Flagged / Needs\nCitation Audit"], [v_ok, v_flag],
                    color=[TEAL, CORAL], width=0.50)
    for b, v in zip(b_aud, [v_ok, v_flag]):
        ax2.text(b.get_x() + b.get_width()/2, v + 0.3, f"{v} / {len(models)}", ha="center", va="bottom",
                 fontsize=10.0, fontweight="bold", color="#1E293B")
    ax2.set_ylim(0, len(models) + 1)
    ax2.set_ylabel("Registry Entries")
    ax2.set_title("Automated Citation Integrity Audit\n(Replacing Placeholder Survey Links)")
    clean_ax(ax2, "y")

    fig.suptitle("Medical VLM Living Registry: RAG Gains & Source Citation Integrity", fontsize=12.8, fontweight="bold", y=1.02)
    plt.tight_layout()
    p3 = os.path.join(ROOT, "charts/03_rag_gains_and_audit.png")
    fig.savefig(p3); plt.close(fig); paths.append(p3)

    # Contact sheet for inspection
    sheet = Image.new("RGB", (640 * 3, 380), (245, 247, 250))
    draw = ImageDraw.Draw(sheet)
    for i, p in enumerate(paths):
        im = Image.open(p).convert("RGB")
        im.thumbnail((624, 340))
        sheet.paste(im, (i * 640 + (640 - im.width)//2, 28 + (340 - im.height)//2))
        draw.text((i * 640 + 10, 6), f"[{i+1}] " + os.path.basename(p), fill=(30, 58, 95))
    sheet.save(os.path.join(ROOT, "..", "vlm_registry_contact_sheet.png"))
    return paths

def build_readme(models, datasets, rag_bench, live_doc):
    synced = live_doc.get("synced_at_utc", "Not yet synced")
    oa_cnt = live_doc.get("sources", {}).get("openalex", {}).get("total_matching_works", "N/A")
    fda_cnt = live_doc.get("sources", {}).get("openfda_510k", {}).get("total_matching_510k", "N/A")
    v_ok = sum(1 for m in models if m["link_verified"])
    open_cnt = sum(1 for m in models if m["open_weights"])

    lines = [
        "# Medical VLM Living Registry: Structured Models, Datasets, & Automated Regulatory Sync",
        "",
        f"![Models](https://img.shields.io/badge/Registered_Models-{len(models)}-1E3A5F) "
        f"![Verified](https://img.shields.io/badge/Verified_Citations-{v_ok}%2F{len(models)}-0F766E) "
        f"![OpenWeights](https://img.shields.io/badge/Open_Weights-{open_cnt}%2F{len(models)}-2563EB) "
        f"![LastSync](https://img.shields.io/badge/Live_API_Sync-{synced[:10].replace('-','--')}-D97706)",
        "",
        "A machine-readable, CI-automated expansion of static medical VLM awesome-lists (inspired by [imran980/Multimodal-Vision-Language-Models-in-Medical-Imaging](https://github.com/imran980/Multimodal-Vision-Language-Models-in-Medical-Imaging/blob/main/README.md)). Instead of hand-edited Markdown bullets with unverified placeholder links, every model, dataset, and benchmark is stored in validated YAML (`data/*.yaml`), audited for citation integrity, cross-referenced against live **OpenAlex**, **arXiv**, and **openFDA 510(k)** APIs via GitHub Actions, and compiled deterministically into charts and tables.",
        "",
        "## Live Ecosystem Pulse",
        f"- **Last Automated Sync (UTC):** `{synced}`",
        f"- **OpenAlex Matching Medical VLM Works:** `{oa_cnt:,}`" if isinstance(oa_cnt, int) else f"- **OpenAlex Matching Medical VLM Works:** `{oa_cnt}`",
        f"- **openFDA Radiology AI/ML 510(k) Clearances Indexed:** `{fda_cnt:,}`" if isinstance(fda_cnt, int) else f"- **openFDA Radiology AI/ML 510(k) Clearances Indexed:** `{fda_cnt}`",
        "",
        "## Visual Overview",
        "![Taxonomy and Clinical Translation](charts/01_taxonomy_and_translation.png)",
        "![Dataset Scale and Governance Access](charts/02_dataset_scale_and_access.png)",
        "![RAG Gains and Citation Integrity](charts/03_rag_gains_and_audit.png)",
        "",
        "## Structured Model Registry (`data/models.yaml`)",
        "",
        "| Model | Year | Category | Modality | Open Weights | RAG | Clinical Validation | FDA Status | Citation |",
        "| :--- | :---: | :--- | :--- | :---: | :---: | :--- | :--- | :---: |",
    ]
    for m in models:
        link = f"[Paper]({m['paper_url']})" if m["link_verified"] and m["paper_url"] else "Flagged (Audit)"
        lines.append(
            f"| **{m['name']}** | {m['year']} | {m['category']} | {m['modality']} | "
            f"{'Yes' if m['open_weights'] else 'No'} | {'Yes' if m['rag_enabled'] else 'No'} | "
            f"{m['clinical_validation']} | {m['fda_clearance_status']} | {link} |"
        )

    lines += [
        "",
        "## Structured Dataset Registry (`data/datasets.yaml`)",
        "",
        "| Dataset | Year | Domain | Modality | Scale | Access Governance | Source |",
        "| :--- | :---: | :--- | :--- | :---: | :--- | :---: |",
    ]
    for d in datasets:
        lines.append(f"| **{d['name']}** | {d['year']} | {d['domain']} | {d['modality']} | {d['scale_label']} | {d['access']} | [Link]({d['url']}) |")

    # Append latest live arXiv preprints if available
    latest_arxiv = live_doc.get("sources", {}).get("arxiv", {}).get("latest_preprints", [])
    if latest_arxiv:
        lines += ["", "## Latest Live arXiv Medical VLM Preprints (`data/live_feed.json`)", ""]
        for p in latest_arxiv[:5]:
            lines.append(f"- **[{p['published']}]** [{p['title']}]({p['id']})")

    lines += [
        "",
        "## Automated Weekly CI Pipeline",
        "The GitHub Actions workflow `.github/workflows/weekly-registry-sync.yml` runs every Monday at `06:00 UTC` (or manually via `workflow_dispatch`):",
        "```bash",
        "python3 scripts/sync_live_sources.py   # Pulls OpenAlex, arXiv, and openFDA 510(k) updates",
        "python3 scripts/build_registry.py      # Validates YAML, regenerates 3 charts & README.md",
        "```",
    ]
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("README.md rebuilt successfully.")

if __name__ == "__main__":
    models, datasets, rag_bench, live_doc = load_and_validate()
    build_charts(models, datasets, rag_bench)
    build_readme(models, datasets, rag_bench, live_doc)
