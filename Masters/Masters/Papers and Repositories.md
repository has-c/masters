# Relevant Papers & Repositories

Key papers and open-source repositories relevant to automated supernova classification, alert brokers, and real-time transient discovery.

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
