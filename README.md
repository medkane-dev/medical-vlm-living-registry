# Medical VLM Living Registry: Structured Models, Datasets, & Automated Regulatory Sync

![Models](https://img.shields.io/badge/Registered_Models-15-1E3A5F) ![Verified](https://img.shields.io/badge/Verified_Citations-12%2F15-0F766E) ![OpenWeights](https://img.shields.io/badge/Open_Weights-11%2F15-2563EB) ![LastSync](https://img.shields.io/badge/Live_API_Sync-2026--12--01-D97706)

A machine-readable, CI-automated expansion of static medical VLM awesome-lists (inspired by [imran980/Multimodal-Vision-Language-Models-in-Medical-Imaging](https://github.com/imran980/Multimodal-Vision-Language-Models-in-Medical-Imaging/blob/main/README.md)). Instead of hand-edited Markdown bullets with unverified placeholder links, every model, dataset, and benchmark is stored in validated YAML (`data/*.yaml`), audited for citation integrity, cross-referenced against live **OpenAlex**, **arXiv**, and **openFDA 510(k)** APIs via GitHub Actions, and compiled deterministically into charts and tables.

## Live Ecosystem Pulse
- **Last Automated Sync (UTC):** `2026-12-01T12:23:11Z`
- **OpenAlex Matching Medical VLM Works:** `97,771`
- **openFDA Radiology AI/ML 510(k) Clearances Indexed:** `74`

## Visual Overview
![Taxonomy and Clinical Translation](charts/01_taxonomy_and_translation.png)
![Dataset Scale and Governance Access](charts/02_dataset_scale_and_access.png)
![RAG Gains and Citation Integrity](charts/03_rag_gains_and_audit.png)

## Structured Model Registry (`data/models.yaml`)

| Model | Year | Category | Modality | Open Weights | RAG | Clinical Validation | FDA Status | Citation |
| :--- | :---: | :--- | :--- | :---: | :---: | :--- | :--- | :---: |
| **MedCLIP** | 2022 | Contrastive | Chest X-ray | Yes | No | Retrospective Benchmark | Research Prototype | [Paper](https://arxiv.org/abs/2210.10163) |
| **GLoRIA** | 2021 | Contrastive | Chest X-ray | Yes | No | Retrospective Benchmark | Research Prototype | [Paper](https://openaccess.thecvf.com/content/ICCV2021/html/Huang_GLoRIA_A_Multimodal_Global-Local_Representation_Learning_Framework_for_Label-Efficient_Medical_ICCV_2021_paper.html) |
| **PMC-CLIP** | 2023 | Contrastive | Multi-Modal Biomedical | Yes | No | Retrospective Benchmark | Research Prototype | [Paper](https://arxiv.org/abs/2303.07240) |
| **ConTEXTual Net** | 2023 | Contrastive | Chest X-ray | No | No | Expert Reader Study | Research Prototype | [Paper](https://link.springer.com/article/10.1007/s10278-023-00776-5) |
| **LLaVA-Med** | 2023 | Generative | Multi-Modal Biomedical | Yes | No | Retrospective Benchmark | Research Prototype | [Paper](https://arxiv.org/abs/2306.00890) |
| **Med-Flamingo** | 2023 | Generative | Multi-Modal Biomedical | Yes | No | Expert Reader Study | Research Prototype | [Paper](https://arxiv.org/abs/2307.15189) |
| **HuatuoGPT-Vision** | 2024 | Generative | Multi-Modal Biomedical | Yes | No | Retrospective Benchmark | Research Prototype | [Paper](https://arxiv.org/abs/2406.19280) |
| **RadFound** | 2023 | Generative | Radiology | No | No | Retrospective Benchmark | Research Prototype | Flagged (Audit) |
| **MedGemma** | 2025 | Generative | Multi-Modal Biomedical | Yes | No | Retrospective Benchmark | Research Prototype | [Paper](https://developers.google.com/health-ai-developer-foundations/medgemma) |
| **MMed-RAG** | 2024 | RAG-Enhanced | Multi-Modal Biomedical | Yes | Yes | Retrospective Benchmark | Research Prototype | [Paper](https://arxiv.org/abs/2410.13085) |
| **RULE** | 2024 | RAG-Enhanced | Multi-Modal Biomedical | Yes | Yes | Retrospective Benchmark | Research Prototype | [Paper](https://arxiv.org/abs/2407.19002) |
| **MedRAG** | 2024 | RAG-Enhanced | Clinical Text + QA | Yes | Yes | Retrospective Benchmark | Research Prototype | [Paper](https://arxiv.org/abs/2402.13178) |
| **PathChat** | 2024 | Generative | Histopathology | No | No | Expert Reader Study | Research Prototype | [Paper](https://www.nature.com/articles/s41586-024-07618-3) |
| **RAMDS** | 2024 | Clinical Deployment | Breast Ultrasound | No | Yes | Prospective Clinical Study | Hospital Study (Non-510k) | Flagged (Audit) |
| **Medical Concept Bottleneck (CBM)** | 2023 | Interpretability | Radiology / Dermatology | Yes | No | Expert Reader Study | Research Prototype | Flagged (Audit) |

## Structured Dataset Registry (`data/datasets.yaml`)

| Dataset | Year | Domain | Modality | Scale | Access Governance | Source |
| :--- | :---: | :--- | :--- | :---: | :--- | :---: |
| **MIMIC-CXR** | 2019 | Radiology | Chest X-ray + Reports | 377K images | Restricted (PhysioNet DUA) | [Link](https://physionet.org/content/mimic-cxr/2.0.0/) |
| **CheXpert** | 2019 | Radiology | Chest X-ray + Labels | 224K images | Public (Registration) | [Link](https://stanfordmlgroup.github.io/competitions/chexpert/) |
| **Indiana University (Open-i)** | 2016 | Radiology | Chest X-ray + Reports | 8K reports | Public | [Link](https://openi.nlm.nih.gov/) |
| **PubMedVision** | 2024 | Multi-Domain | Multimodal VQA | 1,300K VQA pairs | Public | [Link](https://github.com/FreedomIntelligence/PubMedVision) |
| **HAM10000** | 2018 | Dermatology | Dermoscopy | 10K images | Public | [Link](https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/DBW86T) |
| **TCGA** | 2013 | Oncology | Whole-Slide Pathology + Genomics | 30K+ slides | Public / Controlled Tier | [Link](https://www.cancer.gov/ccg/research/genome-sequencing/tcga) |
| **Camelyon16 / 17** | 2016 | Pathology | Whole-Slide Pathology | 1.4K WSI | Public | [Link](https://camelyon16.grand-challenge.org/) |
| **ISIC Archive** | 2016 | Dermatology | Dermoscopy | 80K+ images | Public | [Link](https://www.isic-archive.com/) |

## Latest Live arXiv Medical VLM Preprints (`data/live_feed.json`)

- **[2026-11-30]** [Adversarial Vulnerability of Relational Reasoning in LVLMs](http://arxiv.org/abs/2611.40527v1)
- **[2026-11-26]** [Think More or Look Again? Training-Free Test-Time Scaling for Multi-Image Medical Reasoning](http://arxiv.org/abs/2611.36166v1)
- **[2026-11-23]** [Benchmarking VLM Medical Hallucination across 5 Modalities](http://arxiv.org/abs/2611.29934v1)
- **[2026-11-21]** [CLASP: Complementary Layer Selection and Profiling for Zero-Shot OOD Detection using Vision-Language Models](http://arxiv.org/abs/2611.28986v1)
- **[2026-11-20]** [Towards Text-Mask Consistency in Medical Image Segmentation](http://arxiv.org/abs/2611.27050v1)

## Automated Weekly CI Pipeline
The GitHub Actions workflow `.github/workflows/weekly-registry-sync.yml` runs every Monday at `06:00 UTC` (or manually via `workflow_dispatch`):
```bash
python3 scripts/sync_live_sources.py   # Pulls OpenAlex, arXiv, and openFDA 510(k) updates
python3 scripts/build_registry.py      # Validates YAML, regenerates 3 charts & README.md
```
