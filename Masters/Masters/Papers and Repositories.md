# Relevant Papers & Repositories

Key papers and open-source repositories relevant to automated supernova classification, alert brokers, and real-time transient discovery.

---

## Local PDF Library

Downloaded PDFs are stored inside the Obsidian vault at `Masters/Papers/`.

| Topic | Paper | Local PDF |
|---|---|---|
| BTSbot | Rehemtulla et al. 2024 — BTSbot automated identification and follow-up | [PDF](../Papers/01_btsbot_automated_identification_2401.15167.pdf) |
| BTSbot-nearby | Rehemtulla et al. 2025 — SN 2024jlf autonomous nearby-SN follow-up | [PDF](../Papers/02_btsbot_nearby_sn2024jlf_2501.18686.pdf) |
| NEEDLE | Sheng et al. 2024 — rare SLSN/TDE candidates from host images | [PDF](../Papers/03_needle_rare_transients_2312.04968.pdf) |
| ANTARES | Matheson et al. 2021 — ANTARES astronomical time-domain broker | [PDF](../Papers/04_antares_broker_2011.12385.pdf) |
| Fink | Möller et al. 2021 — Fink broker architecture | [PDF](../Papers/05_fink_broker_2009.10185.pdf) |
| Fink SN Ia | Leoni et al. 2022 — early SN Ia classification with active learning | [PDF](../Papers/06_fink_early_snia_active_learning_2111.11438.pdf) |
| Fink follow-up | Fink team 2025 — real-time active learning for spectroscopic follow-up | [PDF](../Papers/07_fink_realtime_active_learning_2502.19555.pdf) |
| Fink classifiers | Fink team 2024 — transient classifiers for Fink / LSST benchmarks | [PDF](../Papers/08_fink_transient_classifiers_lsst_2404.08798.pdf) |
| NOMAI | Russeil et al. 2026 — SLSN classifier science module for Fink | [PDF](../Papers/09_nomai_slsn_fink_2604.14761.pdf) |
| Fink TDE | Llamas Lanza et al. 2026 — early optical TDE identification | [PDF](../Papers/10_fink_tde_module_2507.17499.pdf) |
| Lasair | Smart et al. 2024 — enabling science from the Rubin alert stream with Lasair | [PDF](../Papers/11_lasair_rubin_alert_stream_2404.08315.pdf) |
| ALeRCE | Förster et al. 2021 — ALeRCE broker | [PDF](../Papers/12_alerce_broker_2008.03303.pdf) |
| ALeRCE LCC | Sánchez-Sáez et al. 2021 — ALeRCE light-curve classifier | [PDF](../Papers/13_alerce_light_curve_classifier_2008.03311.pdf) |
| ALeRCE TDE | Pavez-Herrera et al. 2025 — TDE expansion pack | [PDF](../Papers/14_alerce_tde_expansion_2503.19698.pdf) |
| Superphot+ | de Soto et al. 2024 — real-time SN light-curve fitting/classification | [PDF](../Papers/15_superphot_plus_2403.07975.pdf) |
| Maven | Zhang et al. 2024 — multimodal foundation model for supernova science | [PDF](../Papers/16_maven_foundation_model_2408.16829.pdf) |
| Follow-up tool | Sedgewick et al. 2025 — AAS2RTO prioritisation tool | [PDF](../Papers/17_aas2rto_2501.06968.pdf) |
| Multimodal classification | Junell et al. 2025 — AppleCiDEr multimodal framework | [PDF](../Papers/18_applecider_multimodal_2507.16088.pdf) |
| Noise augmentation | ZTF SN photometric classification with noise augmentation | [PDF](../Papers/19_ztf_noise_augmentation_2602.01642.pdf) |
| Broker review | Vujcic et al. 2025 — overview of Rubin-era transient brokers | [PDF](../Papers/20_rubin_broker_review_caosp_2025.pdf) |

---

## Research Angle: What We Can Add

### One-sentence thesis angle

> Existing systems are strong at **single-broker candidate ranking** or **common-supernova automation**, but there is still room for a transparent, calibrated, multi-broker ensemble that targets **rare SLSNe/TDEs** and turns candidates into formal **TNS AT reports**.

### How Existing Systems Work

| System | What it is | How it works | Inputs | Output | Why it matters for us |
|---|---|---|---|---|---|
| **BTSbot** | Automated scanner/follow-up trigger for the ZTF Bright Transient Survey | Scores individual ZTF detections with a multi-modal CNN, then sends high-scoring bright extragalactic candidates into the BTS/Fritz/Kowalski follow-up workflow | ZTF science/reference/difference image triplets + 25 tabular alert/source features | Bright-transient score; automated spectroscopic follow-up requests | Proves end-to-end automation is possible, but its target is bright/common extragalactic transients, not rare SLSNe/TDEs |
| **NEEDLE** | Rare-transient candidate classifier running through Lasair | Uses a hybrid neural network: CNN branches learn from image stamps/environment, dense branches use photometric metadata and optional host-galaxy magnitudes | ZTF science/reference/difference stamps, alert metadata, time since discovery, host/environment information | SLSN/TDE candidate score or candidate-table membership | Closest existing rare-event classifier; our gap is improving purity/reporting by combining it with other brokers |
| **Fink broker** | Real-time alert broker and science-module platform | Ingests ZTF/LSST-style alert packets, filters obvious low-quality alerts, enriches them with crossmatches/classifiers, then redistributes selected streams to users/modules | Alert packets, photometry, real-bogus scores, crossmatches, science-module outputs | Enriched alerts, class scores, filtered streams, candidate lists | One of our main broker-score sources rather than a telescope or label archive |
| **Fink Early SN Ia** | Early SN Ia classifier + active-learning follow-up strategy | Uses Random Forest classification on early alert features, then active learning prioritizes uncertain/informative candidates for spectroscopy | Early ZTF alert/light-curve features | SN Ia probability and follow-up priority | Useful negative/contaminant signal because SN Ia are common false positives for rare transient searches |
| **NOMAI / Fink SLSN** | Dedicated SLSN science module inside Fink | Waits for enough light-curve history, fits physically motivated models such as SALT2/Rainbow, then trains an XGBoost classifier on derived features | ZTF light curves with >=30 days history; model-fit features; no spectroscopic redshift required | SLSN candidate score/list | Strong SLSN-only baseline; our question is whether adding other brokers/host/context can improve ranking or catch candidates earlier |
| **Fink TDE module** | Early rising-TDE science module inside Fink | Fits the early multiband rise with Rainbow-style features and uses XGBoost to identify likely TDEs before peak | Rising ZTF photometry and model-fit features | TDE candidate score/list | Strong TDE-only baseline; our ensemble can test whether ALeRCE/Lasair/ANTARES context improves false-positive control |
| **ALeRCE broker** | Broker with image-stamp and light-curve classifiers | Uses a rapid stamp classifier early, then a balanced hierarchical Random Forest light-curve classifier once enough detections exist; the TDE expansion adds TDE as an explicit subclass | ZTF alert stream, image stamps, variability features, AllWISE/ZTF colours | Broad class probabilities including transient/periodic/stochastic subclasses and TDE in the expansion | Gives an independent probability source; useful for cross-broker agreement |
| **ANTARES** | Alert broker and real-time filtering system | Aggregates alerts into loci, annotates objects with catalogs/features/tags, applies filters, and exposes objects through API/devkit | ZTF/Rubin alerts, catalog crossmatches, light curves, anomaly/FAST features, thumbnails | Loci, tags, light-curve features, filter outputs | Best place to run the live filter because it already aggregates alerts and exposes features/images |
| **Superphot+** | Interpretable light-curve fitting and SN classifier | Fits multiband SN light curves with a parametric model using stochastic variational inference, then feeds fit parameters into a gradient-boosted classifier | Multiband light curves; optional redshift | SN class probabilities including SLSN-I | Good interpretable baseline, but it is a general SN classifier, not a rare-event reporting system |
| **Maven** | Multimodal/foundation-model approach for SN science | Pretrains representations with synthetic photometry/spectroscopy alignment, then fine-tunes on real ZTF tasks | Synthetic and real photometry/spectroscopy | Classification/redshift/representation outputs | Useful future direction, but too heavy and SN-focused for the first Masters implementation |

### Sorted by Role

| Role | Systems | How to use them in this project |
|---|---|---|
| **Automation precedent** | BTSbot | Cite as proof that automated discovery/follow-up/reporting can work |
| **Rare-event baselines** | NEEDLE, NOMAI, Fink TDE, ALeRCE TDE | Compare our ensemble against these individual signals |
| **Broker infrastructure** | ANTARES, Fink, ALeRCE, Lasair | Query these for features/scores; run live filtering through ANTARES if feasible |
| **General classifiers** | ALeRCE broad classifier, Superphot+, Maven | Use as background/baseline methods, not the core contribution |
| **Our proposed system** | Multi-broker ensemble + calibrated reporting | Combine the above signals and evaluate whether fusion improves rare-event precision/recall |

### Current Academic Space

| System / paper | Target | Inputs | Reported performance | What it already does well | Gap we can target |
|---|---|---|---|---|---|
| **BTSbot** (Rehemtulla et al. 2024) | Bright extragalactic transients, mostly common SNe | ZTF image triplets + 25 features | Recovered all bright transients in test split; real-time selected sources were 93-96% real extragalactic transients | Automates scanning and spectroscopic follow-up for the Bright Transient Survey | Not designed specifically for rare SLSNe/TDEs; not a multi-broker rare-transient ensemble |
| **NEEDLE** (Sheng et al. 2024) | SLSNe + TDEs vs ordinary SNe | ZTF science/reference images, early photometry, host magnitudes | Average/best completeness: SLSNe 73/86%, TDEs 80/87%; with thresholding can reach >95% completeness for SLSNe/TDEs at ~20% purity | Strong rare-transient candidate finder from context/host images; works early | Purity is low at high completeness; outputs candidates/annotations, not formal automated TNS AT reports |
| **NOMAI / Fink SLSN** (Russeil et al. 2026) | SLSNe | ZTF light curves after >=30 days, SALT2/Rainbow model features, XGBoost | 66% completeness, 58% purity on training sample; recovered 22/24 active TNS SLSNe in first 2-month live evaluation | Dedicated real-time SLSN module inside Fink; no spectroscopic redshift required | Needs ~30 days of light curve; SLSN-only; reports candidates to communication channels, not formal TNS AT reporting |
| **Fink TDE module** (Llamas Lanza et al. 2026) | Rising TDEs | ZTF rising alerts, Rainbow multiband fit features, XGBoost | 76% recall; half of selected known TDEs flagged before halfway through rise | Early TDE identification before peak; useful for follow-up | TDE-only; candidates still manually vetted; not fused with other brokers |
| **ALeRCE TDE expansion** (Pavez-Herrera et al. 2025) | TDE subclass inside broad taxonomy | ZTF light-curve features, AllWISE/ZTF colours, new nuclear/decay features, balanced RF | TDE class integrated with 91% recall; training labels included 60 TDEs among 219,792 sources | Strong broad broker classifier with explicit TDE class | Recall-focused; precision/purity and candidate-reporting workflow need separate evaluation for our use case |
| **Superphot+** (de Soto et al. 2024) | SN subclasses incl. SLSN-I | Parametric multiband light-curve fits, gradient boosting | Without redshift: class-averaged F1 0.61 ± 0.02, accuracy 0.83 ± 0.01; with redshift: F1 0.71 ± 0.02, accuracy 0.88 ± 0.01 | Interpretable light-curve feature baseline; runs in ANTARES | General SN classifier, not an end-to-end rare-transient reporting system |
| **Maven** (Zhang et al. 2024) | Supernova science representation learning | Synthetic photometry + spectroscopy pretraining; real ZTF fine-tuning | State-of-the-art classification/redshift estimation reported; exact metric depends on task split | Strong multimodal/foundation-model direction | Heavy model; SN-focused; less practical as first Masters baseline than tabular broker ensemble |

### The Defensible Masters Contribution

The strongest, realistic contribution is **not** "invent a better neural network than NEEDLE". The better angle is:

1. **Multi-broker fusion for rare transients**
   - Combine independent signals from ANTARES, ALeRCE, Lasair/NEEDLE, and Fink.
   - Existing systems usually operate inside one broker or one science module.
   - Research question: does cross-broker agreement improve precision at a fixed recall for SLSN/TDE candidates?

2. **Calibrated probability thresholds for reporting**
   - Rare transient classifiers often optimize candidate recovery for human vetting.
   - TNS reporting needs calibrated probabilities and defensible false-positive control.
   - Research question: what threshold gives an acceptable trade-off between missed rare events and wasted reports/follow-up?

3. **Formal TNS AT report pipeline**
   - BTSbot automated follow-up/reporting for bright common transients.
   - NEEDLE/NOMAI/Fink TDE identify rare candidates but still rely on candidate streams, AstroNotes, Slack/manual vetting, or follow-up teams.
   - Research question: can rare SLSN/TDE candidate discovery be connected to reproducible, auditable TNS AT report generation?

4. **Interpretable baseline before deep learning**
   - A LightGBM/XGBoost model using broker scores, ANTARES light-curve features, host offsets/colours, and cross-survey flags is thesis-defensible.
   - It can show feature importance, calibration curves, precision-recall curves, and ablations.
   - This is easier to defend than a black-box architecture with limited rare-class labels.

### What We Should Try to Beat

Do not aim to beat every paper on its own preferred metric. Use a narrower comparison:

| Baseline | Sensible comparison |
|---|---|
| NEEDLE alone | Does adding ALeRCE/Fink/ANTARES features increase purity at similar SLSN/TDE recall? |
| ALeRCE TDE alone | Does broker fusion reduce false positives while keeping high TDE recall? |
| NOMAI/Fink SLSN alone | Can we identify SLSN candidates earlier than 30 days using host/context and other brokers, or improve purity once 30+ days are available? |
| Fink TDE alone | Can we improve candidate ranking by adding nuclear offset, ALeRCE class probabilities, Lasair/NEEDLE flags, and ANTARES features? |
| BTSbot | Different target: use it as evidence that automation is possible, not as the rare-transient baseline to beat |

### Evaluation Plan

Use metrics that match the science goal:

- **Recall/completeness**: fraction of known SLSNe/TDEs recovered.
- **Precision/purity**: fraction of selected candidates that are genuinely SLSNe/TDEs.
- **PR-AUC**: better than accuracy for rare classes.
- **Top-k yield**: how many true SLSNe/TDEs appear in the top 10/50/100 candidates.
- **Time-to-detection**: days from first alert or discovery to first high-confidence flag.
- **Calibration**: whether predicted probabilities match observed correctness.
- **Ablation tests**: single broker vs multi-broker; broker scores only vs broker + host + light curve; with/without image features.

Avoid using plain **accuracy** as the main claim. With rare events, a model can be highly accurate by mostly predicting "not SLSN/TDE" and still be scientifically useless.

### Proposed Research Question Refinement

> Can a calibrated multi-broker ensemble improve the precision-recall trade-off for photometric SLSN/TDE candidate selection, compared with individual broker classifiers, and produce auditable candidate packages suitable for automated TNS AT reporting?

### Minimum Viable Thesis Result

A strong Masters result would be:

1. Build a labelled ZTF-era dataset from BTS/TNS/OTTER.
2. Query ANTARES, ALeRCE, Lasair, and Fink for each object.
3. Train:
   - baseline 1: single-broker scores only
   - baseline 2: light-curve/host features only
   - final: multi-broker + light-curve + host ensemble
4. Report precision-recall, PR-AUC, calibration, and top-k yield for SLSN and TDE separately.
5. Demonstrate a dry-run TNS AT report generator that outputs a reproducible candidate evidence packet.

---

## BTSbot — Automatic Supernova Discovery

### Papers

| # | Citation | Link | DOI/ArXiv | Summary |
|---|----------|------|-----------|---------|
| 1 | Rehemtulla et al. 2024 — *BTSbot: Automated identification of supernovae with multi-modal deep vision* | [AC Software](https://ui.adsabs.harvard.edu/abs/2024ascl.soft03004R/abstract) | arXiv (AC entry) | Original description of the BTSbot multi-modal CNN (ConvNeXt / MaxViT) using image triplets + 25 features for real-time SN scoring in ZTF Bright Transient Survey data. |
| 2 | Rehemtulla et al. 2025 — *The BTSbot-nearby Discovery of SN 2024jlf: Rapid, Autonomous Follow-up Probes Interaction in an 18.5 Mpc Type IIP Supernova* | [ApJ (IOP)](https://iopscience.iop.org/article/10.3847/1538-4357/adcf1e) · [arXiv](https://arxiv.org/abs/2501.18686) | `10.3847/1538-4357/adcf1e` | Case study: BTSbot-nearby discovered and autonomously followed up SN 2024jlf, collecting a spectrum just ~17 hours after first light. Demonstrates end-to-end value of automated classification + follow-up. |

### Repository

| Name | Link | Stars | License | Notes |
|------|------|-------|---------|-------|
| **nabeelre/BTSbot** | [GitHub](https://github.com/nabeelre/BTSbot) | — | MIT | Multi-modal deep vision model for automating SN identification. PyPI package: `btsbot`. Models on HuggingFace (`btsbot` ConvNeXt / MaxViT). |
| **EiffL/btsbot** (dataset) | [HuggingFace](https://huggingface.co/datasets/EiffL/btsbot) | — | — | ~100k labeled examples: metadata + 24×24 image triplets (.npy) + 25 features. Training set for transfer learning. |
| **BTSbot Training Set v10** | [Zenodo](https://doi.org/10.5281/zenodo.1486200) | — | — | Published v10 training set with labels (SN vs non-SN). |

### Key Metrics

- **99% completeness** vs. 95% for human scanners
- **7.4 hours faster** detection on average
- **Thousands of transients** discovered to date
- First fully automated detection → identification → spectroscopic classification → public reporting of a supernova

---

## NEEDLE — Neural Engine for Discovering Luminous Events

### Papers

| # | Citation | Link | DOI/ArXiv | Summary |
|---|----------|------|-----------|---------|
| 1 | Sheng et al. 2024 — *NEural Engine for Discovering Luminous Events (NEEDLE): identifying rare transient candidates in real time from host galaxy images* | [MNRAS (Oxford)](https://academic.oup.com/mnras/article/531/2/2474/7685960) · [arXiv](https://arxiv.org/abs/2312.04968) | `10.1093/mnras/stae1339` | Hybrid CNN + dense neural network classifier for rare transients (SLSNe & TDEs). Trained on ~5,400 ZTF BTS transients. Uses host galaxy images + alert features. Two variants: NEEDLE-T (no host photometry) and NEEDLE-TH (with host photometry). |

### Repository

| Name | Link | Notes |
|------|------|-------|
| **XinyueSheng2019/NEEDLE** | [GitHub](https://github.com/XinyueSheng2019/NEEDLE) | ML models for real-time SLSN & TDE candidate identification from ZTF alerts. Runs on the Lasair broker. |

### Key Details

- **Targets**: Superluminous Supernovae (SLSNe) and Tidal Disruption Events (TDEs)
- **Input**: ZTF alert features + host galaxy images + light-curve features
- **Integration**: Operates within the Lasair alert broker, producing SLSN/TDE scores > 0.5 for candidate vetting
- **Ongoing**: Regular TNS AstroNotes reporting SLSN/TDE candidates from NEEDLE on Lasair (e.g., 2024-262, 2024-322, 2025-161, 2025-259)

---

## ANTARES — Arizona-NOIRLab Temporal Analysis and Response to Events System

### Papers

| # | Citation | Link | DOI/ArXiv | Summary |
|---|----------|------|-----------|---------|
| 1 | Matheson et al. 2021 — *The ANTARES Astronomical Time-domain Event Broker* | [AJ (IOP)](https://iopscience.iop.org/article/10.3847/1538-3881/abd703) · [arXiv](https://arxiv.org/abs/2011.12385) | `10.3847/1538-3881/abd703` | Full description of ANTARES architecture: real-time alert ingestion, catalog annotation, filtering, LOCI aggregation, FAST channel labels, and system design for LSST scale. |
| 2 | ANTARES white paper (prototype) | [NOIRLab SciDoc](https://noirlab.edu/science/documents/scidoc1194) | — | Early prototype description of the ANTARES broker system. |

### Repositories

| Name | Link | Notes |
|------|------|-------|
| **antares-client** (Python) | [PyPI](https://pypi.org/project/antares-client/) · [GitLab](https://gitlab.com/nsf-noirlab/csdc/antares/client) | Official NOIRLab Python client. `pip install antares-client`. Supports cone search, `get_by_id`, lightcurve CSV, thumbnails, provenance. |  |
| **ANTARES broker** (backend) | [GitLab](https://gitlab.com/nsf-noirlab/csdc/antares/antares) | Full broker source. Developed by NSF NOIRLab CSDC. |  |
| **ANTARES Devkit** | [Docs](https://nsf-noirlab.gitlab.io/csdc/antares/devkit/) | Filter development toolkit for building custom alert filters. |  |

### Key Details

- One of seven official Rubin LSST community brokers
- Ingests ZTF (public stream) → transitioning to Rubin/LSST
- LOCI model aggregates multiple alerts into single transient objects with full lightcurves
- FAST channels: anomaly detection (color, brightness, variability, spatial, multi-band, catalog)

---

## Fink Broker — European ACME Broker

### Papers

| # | Citation | Link | DOI/ArXiv | Summary |
|---|----------|------|-----------|---------|
| 1 | Di Giacomo et al. 2021 — *Fink, a new generation of broker for the LSST community* | [MNRAS (Oxford)](https://academic.oup.com/mnras/article/501/3/3272/5992334) | `10.1093/mnras/staa3696` | White paper on Fink broker architecture, science motivation, ingestion pipeline, annotation, and early science results with ZTF data. |  |
| 2 | Leoni et al. 2022 — *Fink: Early supernovae Ia classification using active learning* | [A&A](https://ui.adsabs.harvard.edu/abs/2022A&A...663A..13L/abstract) · [arXiv](https://arxiv.org/abs/2111.11438) | `10.1051/0004-6361/202142232` | Early SN Ia classifier with Random Forest + Active Learning strategy. Optimizes follow-up by selecting alerts closest to decision boundary. |  |
| 3 | Fink team 2025 — *Real-Time Active Learning for optimised spectroscopic follow-up: enhancing early SN Ia classification with the Fink broker* | [Publ. ASP (arXiv)](https://arxiv.org/abs/2502.19555) | arXiv:2502.19555 | Follow-up optimization using real-time Fink processing of ZTF stream. 92 spectroscopically classified events from ANU 2.3m telescope. |  |
| 4 | Fink team 2024 — *Transient classifiers for Fink — Benchmarks for LSST* | [A&A (arXiv)](https://arxiv.org/abs/2404.08798) | `10.1051/0004-6361/202450370` | Infrastructure tests and classification method benchmarks in preparation for LSST. Describes all Fink classifiers and their assumptions. |  |
| 5 | NOMAI (2026) — *A real-time photometric classifier for superluminous supernovae using Fink* | [arXiv](https://arxiv.org/abs/2604.14761) | arXiv:2604.14761 | SLSN classifier using 30+ day light curves from ZTF stream, running in real time within Fink broker. No spectroscopic redshift needed. |  |

### Repositories

| Name | Link | Notes |
|------|------|-------|
| **astrolabsoftware/fink-broker** | [GitHub](https://github.com/astrolabsoftware/fink-broker) | Main Fink broker source code. |  |
| **astrolabsoftware/fink-tutorials** | [GitHub](https://github.com/astrolabsoftware/fink-tutorials) | Jupyter notebooks for exploring Fink alert data (ZTF tutorials). |  |
| **Fink Portal** | [https://portal.fink-portal.org](https://portal.fink-portal.org) | Web interface for browsing Fink data. |  |
| **fink-client** (Python) | [PyPI](https://pypi.org/project/fink-client/) | Python client for Fink API queries. |  |

### Key Details

- European ACME broker initiative member
- Processed 180M+ ZTF alerts as of Nov 2024
- Built-in classifiers: EarlySNIa (SN Ia), NOMAI (SLSN), TDE detection system
- Active Learning strategy for optimized spectroscopic follow-up
- Transitioning to Rubin/LSST (started Feb 2026)

---

## Lasair Broker — UK Community Broker

### Papers

| # | Citation | Link | DOI/ArXiv | Summary |
|---|----------|------|-----------|---------|
| 1 | Smart et al. 2024 — *Enabling Science from the Rubin Alert Stream with Lasair* | [arXiv](https://arxiv.org/abs/2404.08315) | arXiv:2404.08315 | Description of Lasair broker architecture: intelligent ranking algorithm, host galaxy association, crossmatch libraries, notification system, and integration with NEEDLE classifier. |  |

### Repositories

| Name | Link | Notes |
|------|------|-------|
| **Lasair** | [https://lasair.lsst.ac.uk](https://lasair.lsst.ac.uk) | UK community broker website. |  |
| **Lasair Docs** | [ReadTheDocs](https://lasair.readthedocs.io) | Full documentation for Lasair broker API and integration. |  |

---

## Comparative Review of Rubin Community Brokers

| # | Citation | Link | Summary |
|---|----------|------|---------|
| 1 | Review 2025 — *An overview of astronomical transient brokers in Rubin era* | [PDF](https://www.astro.sk/caosp/Eedition/FullTexts/vol55no2/pp95-105.pdf) | Compares software designs and features of all seven Rubin community brokers: ALeRCE, AMPEL, ANTARES, Babamul, Fink, Lasair, Pitt-Google. Useful for understanding the full broker ecosystem and choosing the right one for a given science case. |

---

## Other Notable Works

| # | Citation | Link | Summary |
|---|----------|------|---------|
| 1 | Maven — *Maven: a multimodal foundation model for supernova science* | [OpenReview](https://openreview.net/pdf?id=VltwtJEJWD) · [IOP](https://iopscience.iop.org/article/10.1088/2632-2153/ad990d) | Multimodal foundation model pre-trained on 0.5M synthetic SNe using contrastive objective (photometry + spectroscopy alignment). Three variants: baseline (ZTF only), Maven-lite (no synthetic pre-training), full Maven (with synthetic pre-training). |  |
| 2 | AAS2RTO — *Automated Alert Streams to Real-Time Observations* | [A&A](https://www.aanda.org/articles/aa/full_html/2025/06/aa52099-24/aa52099-24.html) | Flexible transient candidate prioritisation tool written in Python. Accepts criteria from any broker. |  |
| 3 | NightLANP — *The Neural Process Family for Ultrafast and Class-Agnostic Light Curve Reconstruction* | [ResearchGate](https://www.researchgate.net/publication/405372107) | Probabilistic framework combining Gaussian Processes with neural processes for light-curve reconstruction. |  |
| 4 | *Applying Multimodal Learning to Classify Transient Detections Early* | [ApJS (IOP)](https://iopscience.iop.org/article/10.1088/1538-3873/ae55cb) | Survey of multimodal learning approaches for transient classification. Discusses NEEDLE, Maven, and BTSbot in context of early-time classification challenges. |  |
| 5 | *Photometric classification of supernovae detected by ZTF using noise augmentation* | [arXiv](https://arxiv.org/abs/2602.01642) | Noise augmentation technique for improving photometric SN classification from ZTF data. |  |

---

## Quick Reference: What to Use For What

| Goal | Recommended Resource |
|------|---------------------|
| **Transfer learning for SN classification** | BTSbot models + training set (MIT licensed) |
| **Rare transient detection (SLSN / TDE)** | NEEDLE classifier (host galaxy + alert features) |
| **Early SN Ia classification** | Fink EarlySNIa classifier + Active Learning |
| **Light-curve based classification** | Maven foundation model + NightLANP reconstruction |
| **Data ingestion (primary)** | ANTARES client (`antares-client`) |
| **Cross-validation / second broker** | Fink broker (`fink-client`) or Lasair |
| **Understanding broker landscape** | *An overview of astronomical transient brokers in Rubin era* (2025) |

---

*Last updated: 2026-06-01*
