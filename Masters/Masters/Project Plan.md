# Masters Project Plan

---

## 🎯 Working Title

> **Automated TNS Reporting of Rare Transients via Multi-Broker Ensemble Classification in the Rubin LSST Era**

*Alternative (shorter):*
> A Multi-Broker Ensemble Classifier for Automated Real-Time Photometric Discovery of Rare Extragalactic Transients with Transient Name Server Integration

---

## 📌 Research Question

> **"Does combining real-time classification scores from multiple alert brokers improve photometric identification of rare transients (SLSNe and TDEs), and can the resulting system reliably submit automated discovery reports to the Transient Name Server?"**

---

## 🔍 The Gap This Fills

| What exists today | Who built it | What's missing |
|---|---|---|
| Automated end-to-end TNS reporting | BTSbot (Rehemtulla 2024) | Only for **common SNe** — not rare transients |
| SLSN/TDE photometric classifier | NEEDLE (Sheng 2024, Lasair) | Posts **informal AstroNotes** only — no formal AT reports |
| TDE early classifier | Fink TDE module (Jan 2026) | Just deployed — **no TNS reporting yet** |
| SLSN photometric classifier | NOMAI in Fink (2026) | **No TNS reporting** |
| Multi-broker fusion for rare transients | **Nobody** | ❌ Does not exist |

**This project builds the missing piece:** the first system to automatically submit formal TNS AT reports for photometrically-identified SLSNe and TDEs, using a multi-broker ensemble classifier.

---

## 🤖 The Model

**Architecture:** Two-branch model — XGBoost/LightGBM on tabular features + optional CNN on image triplets.

*Why this architecture:*
- Tabular branch is interpretable (feature importance for thesis defence), fast to train, handles missing features
- Image branch (optional) uses the 63×63 science/reference/difference thumbnails confirmed available from ANTARES — same format as BTSbot
- Outputs calibrated probabilities — needed for a reliable TNS reporting threshold
- Precedent: Fink classifiers use gradient boosting; BTSbot uses CNN on same image format

### Input Feature Vector

```
── Broker classifier scores (core novel contribution) ────────────────
  NEEDLE_SLSN_score           from Lasair ext_SLSN table
  NEEDLE_TDE_score            from Lasair ext_tde table
  NEEDLE_SLSN_in_table        binary: object present in ext_SLSN?
  NEEDLE_TDE_in_table         binary: object present in ext_tde?
  Fink_SLSN_candidate         binary: tagged "SLSN candidate" in Fink?
  Fink_snn_sn_vs_all          Fink SN vs non-SN score
  Fink_rf_snia_vs_nonia       Fink SN Ia probability
  ALeRCE_TDE_prob             from lc_classifier class=TDE
  ALeRCE_SLSN_prob            from lc_classifier class=SLSN
  ALeRCE_transient_top        from lc_classifier_top class=Transient

── ANTARES pre-computed lightcurve features (156 total, key subset) ──
  feature_bazin_fit_rise_time_g/r      Bazin model rise time (g + r)
  feature_bazin_fit_fall_time_g/r      Bazin model fade time
  feature_bazin_fit_amplitude_g/r      Bazin amplitude
  feature_villar_fit_plateau_duration_g/r  plateau length (IIP/SLSN signal)
  feature_villar_fit_rise_time_g/r
  feature_duration_magn_g/r            total duration above detection threshold
  feature_linear_fit_slope_magn_g/r    rising vs fading
  feature_skew_magn_g/r                lightcurve asymmetry
  feature_kurtosis_magn_g/r
  feature_stetson_k_magn_g/r           variability regularity
  feature_eta_e_magn_g/r               variability index
  feature_mean_magn_g/r, feature_amplitude_magn_g/r
  anomaly_score                        ANTARES pre-computed outlier score

── Per-alert ZTF features (from ANTARES detection-level) ─────────────
  ztf_classtar       star/galaxy score (0=galaxy — TDEs nuclear)
  ztf_distnr         distance to nearest ref source (host offset proxy)
  ztf_rb             real-bogus score
  ztf_magnr          host/reference source magnitude
  ztf_chinr          chi2 vs nearest ref source

── Host galaxy features (Lasair / ANTARES catalog crossmatch) ────────
  host_offset_arcsec       TDEs = nuclear; SLSNe = offset
  has_allwise_match        AllWISE host detection?
  has_gaia_match           Gaia host detection?
  gaia_host_gmag           host brightness
  g_minus_r_host           host colour (dwarf = blue = SLSN)

── Cross-survey flags ────────────────────────────────────────────────
  asassn_match             detected in ASAS-SN?
  atlas_match              detected in ATLAS?

── Image triplet (optional CNN branch) ──────────────────────────────
  science_img              63×63px PNG from ANTARES/Google Cloud
  reference_img            63×63px PNG (host galaxy template)
  difference_img           63×63px PNG (transient only)
  → same format as BTSbot training data — direct transfer learning
```

### Output
- `P(SLSN)` and `P(TDE)` as calibrated probabilities
- If either > **0.8 threshold** → submit formal TNS AT report via bot

---

## 📊 Data

### Training Data

| Dataset | Source | Approx. Size | Label |
|---|---|---|---|
| Confirmed SLSNe-I | TNS archive 2018–2026, cross-matched to ZTF | ~200–400 objects | Positive (SLSN) |
| Confirmed TDEs | TNS archive 2018–2026, cross-matched to ZTF | ~100–200 objects | Positive (TDE) |
| Confirmed SN Ia | TNS + Fink (1,847 objects reported) | ~3,000+ | Negative |
| Confirmed SN II / Ibc | TNS + ZTF BTS | ~1,000+ | Negative |
| AGN / CVs / artefacts | ANTARES FAST + TNS | ~500+ | Negative |

*For each training object, pull from all three brokers simultaneously: NEEDLE score (Lasair), Fink TDE + NOMAI score (Fink), ANTARES FAST flags + lightcurve features.*

### Validation / Test Data
- 20% held-out split of historical TNS-confirmed objects (stratified by class)
- Live deployment on ZTF stream: TNS spectroscopic confirmations as ground truth

### Transfer Learning Baseline
- BTSbot v10 training set (Zenodo, MIT licensed): ~100k labelled ZTF examples
- Use as pre-trained feature extractor for image-based features (optional / Chapter 5 extension)

---

## 🔁 System Pipeline

The system runs in two modes: **training** (historical data) and **live** (real-time via ANTARES).

### Mode 1 — Training (Historical)

```
TNS archive (confirmed SLSNe + TDEs + common SNe as negatives)
         │
         │  For each labelled object:
         ├── ANTARES cone search → locus → 156 features + 3 images
         ├── Lasair query        → ext_tde / ext_SLSN membership
         ├── Fink query          → SLSN tag + snn scores
         └── ALeRCE query        → TDE + SLSN probabilities
         │
         ▼
  Assemble training matrix (~4,000–5,000 rows)
         │
         ▼
  Train XGBoost ensemble → calibrated P(SLSN) + P(TDE)
         │
         ▼
  Validate on held-out TNS set → precision / recall / AUC
```

### Mode 2 — Live Deployment (ANTARES Devkit Filter)

> **Key finding (confirmed by testing):** ANTARES ingests **100% of the ZTF public alert
> stream** (~400,000 alerts/night, entire Northern sky — tagged AND untagged objects).
> The ANTARES Devkit lets you submit Python code that **runs on every single alert
> in real-time**. No polling. No cron jobs. One filter = whole sky.

```
ZTF alert stream (ALL ~400k alerts/night — full Northern sky)
         │
         ▼
   ANTARES ingestion — every alert, tagged or not
         │
         ▼
┌─────────────────────────────────────────────────────┐
│  OUR ANTARES FILTER (submitted via Devkit)          │
│                                                     │
│  def classify(locus):                               │
│    feats  = locus.properties   # 156 features       │
│    images = get_thumbnails(locus)  # 3×63×63px      │
│    scores = query_broker_scores(locus.ztf_id)       │
│    p_slsn, p_tde = model.predict(feats, scores)     │
│                                                     │
│    if p_slsn > 0.8 or p_tde > 0.8:                 │
│      locus.tag("rare_transient_candidate")          │
│      submit_tns_at_report(locus, p_slsn, p_tde) ───────┐
└─────────────────────────────────────────────────────┘   │
                                                          │
                                               ┌──────────┴──────────┐
                                               │   TNS AT Report     │
                                               │  - Coordinates      │
                                               │  - ZTF photometry   │
                                               │  - P(SLSN)/P(TDE)   │
                                               │  - Broker sources   │
                                               └──────────┬──────────┘
                                                          │
                                             Community spectroscopy
                                             confirms / rejects
                                                          │
                                               ┌──────────┴──────────┐
                                               │ New label → retrain │
                                               │  (Active Learning)  │
                                               └─────────────────────┘
```

**Why ANTARES filter beats nightly polling:**
- Runs on 100% of ZTF sky — not just objects other brokers already scored
- 156 lightcurve features + 3 images already computed — no extra work
- Real-time: fires within minutes of alert ingestion
- Community-visible: others can subscribe to your filter's output stream
- LSST-ready: same filter code runs on LSST stream when ANTARES transitions

---

## 📖 Thesis Structure

### Chapter 1 — Introduction & Literature Review
- Time-domain astronomy and the alert broker landscape
- ZTF era → Rubin/LSST transition
- Existing classifiers: BTSbot, NEEDLE, Fink, NOMAI, Maven
- TNS and the role of automated reporting
- The gap: no formal TNS reporting for rare transients
- Research question and contributions

*Key papers:* Rehemtulla 2024, Sheng 2024, Möller 2021, Matheson 2021, Smart 2024, NOMAI 2026, Broker review 2025

---

### Chapter 2 — Data Collection & Feature Engineering
- Pull historical SLSNe/TDEs from TNS (2018–2026) and OTTER TDE catalog
- For each object: ANTARES cone search → 156 features + 3 images; Lasair → ext_tde/ext_SLSN; Fink → SLSN tag + scores; ALeRCE → TDE/SLSN probabilities
- ZTF BTS catalog for negative classes (7,891 SN Ia, 1,735 SN II, 684 CVs, 404 AGN — confirmed downloaded)
- **Novel finding:** broker score cross-agreement analysis — how often do NEEDLE, Fink, ALeRCE, ANTARES agree on the same object? First published comparison.
- Class imbalance (~10:1 common SNe to rare): addressed with upsampling + ANTARES image augmentation
- Feature importance: which of the 156 ANTARES features best discriminate SLSNe/TDEs?

*This chapter alone is a publishable result (broker agreement has never been formally measured)*

---

### Chapter 3 — The Ensemble Classifier
- Feature importance analysis across all 156 ANTARES features + broker scores
- Model training and cross-validation
- Comparison against five baselines:
  - Baseline 1: NEEDLE alone (Lasair ext_tde / ext_SLSN)
  - Baseline 2: Fink SLSN tag alone
  - Baseline 3: ALeRCE TDE score alone
  - Baseline 4: ANTARES anomaly_score alone
  - Baseline 5: Simple weighted vote across all four brokers
  - **Our model:** XGBoost on full feature vector (broker scores + 156 ANTARES features + images optional)
- Metrics: precision, recall, F1, AUC-ROC at high-precision operating point
- Threshold selection: what confidence justifies a TNS AT report?
- Optional: CNN branch on 63×63 image triplets (same format as BTSbot) — compare tabular-only vs tabular+image

*Target: beat NEEDLE 2.0 baseline of 75% purity / 75% completeness at 0.8 confidence*

---

### Chapter 4 — ANTARES Filter Deployment & TNS Reporting
- Submit classifier as an **ANTARES Devkit filter** — runs on 100% of ZTF stream in real-time (no polling)
- Filter receives every alert: loads 156 pre-computed features + 3 thumbnail images from ANTARES, pulls Lasair/ALeRCE scores, runs model
- When P(SLSN) > 0.8 or P(TDE) > 0.8: tag locus as `rare_transient_candidate` + submit TNS AT report via bot
- TNS report format: coordinates, ZTF photometry, ML confidence, broker provenance, candidate class
- Live results: how many AT reports submitted? Spectroscopic confirmation rate?
- Comparison to NEEDLE AstroNotes for same period: does formal AT reporting attract faster follow-up?
- Community can subscribe to the filter's output stream on ANTARES

*Proof the system works: spectroscopic confirmation rate on submitted TNS AT reports*

---

### Chapter 5 — Active Learning & LSST Readiness
- TNS spectroscopic confirmations → new training labels → retrain XGBoost
- Active Learning loop: does model improve over 3–6 months of live operation?
- LSST transition: ANTARES filter runs on LSST stream unchanged — same code, same API, 10× more alerts/night
- Discussion: what breaks at LSST scale? Latency of Lasair/ALeRCE score queries? Image download bandwidth?
- Limitations and future work: image branch (CNN), multi-class extension (KN, FBOT), photometric redshift

---

### Chapter 6 — Conclusions
- Summary of contributions
- Research question answered
- Broader impact on time-domain astronomy community

---

## 📅 Indicative Timeline

| Phase | Months | Milestones |
|---|---|---|
| **Literature & setup** | 1–2 | All papers read; all APIs tested ✅; TNS bot registered; ANTARES Devkit account approved |
| **Data collection** | 2–4 | TNS SLSNe/TDEs pulled; ANTARES 156 features extracted per object; broker scores joined; training matrix assembled |
| **Model training** | 4–6 | XGBoost trained + validated; broker agreement analysis done; Chapter 2 & 3 drafted |
| **Filter build** | 6–8 | ANTARES Devkit filter written + tested; TNS bot tested in sandbox; filter submitted for NOIRLab review |
| **Live deployment** | 8–11 | Filter live on ZTF stream; AT reports submitting to TNS; active learning loop running |
| **Write-up** | 10–12 | Full thesis draft; live deployment results; spectroscopic confirmation stats |

---

## ✅ Success Metrics

| Metric | Target | Notes |
|---|---|---|
| **Precision on held-out test set** | > 75% (beat NEEDLE 2.0) | At P > 0.8 confidence threshold |
| **Recall on held-out test set** | > 75% | At P > 0.8 confidence threshold |
| **TNS AT reports submitted** | > 20 in live deployment period | Over ~3 months on ZTF stream |
| **Spectroscopic confirmation rate** | > 50% of submitted reports | Community follow-up validates candidates |
| **Broker agreement analysis** | Published as standalone result | Novel cross-broker comparison |
| **Active learning improvement** | Measurable gain over 3 iterations | F1 improvement on expanding training set |

---

## 🛠️ Technical Stack

| Component | Tool | Status |
|---|---|---|
| **Primary data source** | ANTARES REST API (`antares-client`) | ✅ Tested — 156 features + images confirmed |
| **Broker scores** | `fink-client`, Lasair API (token ✅), ALeRCE API | ✅ All tested |
| **Training labels** | TNS API (`tns-api`), ZTF BTS catalog | ✅ BTS downloaded (20k rows) |
| **TDE archive** | `astro-otter` v1.2.5 | ✅ Installed |
| **TNS reporting** | `tns-api`, TNS 2.0 Bulk API | ⏳ Bot registration pending |
| **Live deployment** | ANTARES Devkit filter (Python submitted to NOIRLab) | ⏳ Filter to be written |
| **Model training** | `xgboost`, `lightgbm`, `scikit-learn` | — |
| **Image features** | `PIL`, `numpy` (63×63 PNG → array confirmed) | ✅ Tested |
| **Optional CNN** | PyTorch / BTSbot ConvNeXt transfer learning | — |
| **Secrets** | `.env` file (gitignored) | ✅ Lasair token stored |
| **Feature engineering** | `pandas`, `numpy`, `astropy` | — |
| **Notebooks** | Jupyter | — |
| **Version control** | Git (repo at `/Users/hasnain.cheena/masters`) | ✅ |

---

## ❓ Open Questions to Resolve

**People & admin:**
- [ ] Which university supervisor? (NEEDLE team at QUB / Sheng & Nicholl would be ideal — our project extends theirs)
- [ ] Thesis length and assessment format?
- [ ] TNS bot name + research group affiliation for registration

**Technical decisions:**
- [ ] Image branch (CNN) — include from start or add in Chapter 5 as extension? 63×63 images are confirmed accessible; BTSbot transfer learning is feasible
- [ ] ANTARES Devkit filter approval — NOIRLab reviews submitted filters; allow lead time (~2–4 weeks) before live deployment
- [ ] Lasair/ALeRCE query latency inside ANTARES filter — if too slow, pre-cache broker scores nightly instead
- [ ] TNS reporting threshold — start at 0.9 (very conservative, high precision) and lower if recall too poor
- [ ] ZTF vs LSST for live phase — ZTF is safer for Masters timeline; LSST as future work

**Confirmed / resolved:**
- [x] ANTARES covers full sky — 100% ZTF stream, all objects tagged and untagged ✅
- [x] ANTARES images accessible — 63×63px PNG, Google Cloud Storage, valid numpy arrays ✅
- [x] Lasair token working — `ext_tde`, `ext_SLSN`, `ext_NEEDLE_TH` tables queryable ✅
- [x] ALeRCE API working — TDE + SLSN probabilities confirmed ✅
- [x] Fink API working — SLSN candidate tag + SNN scores confirmed ✅
- [x] ZTF BTS downloaded — 20,292 rows, 168 SLSNe + 77 TDEs + 7,891 SN Ia ✅
- [x] OTTER installed (`astro-otter`) — 240 TDE candidates with multiwavelength photometry ✅
- [x] Secrets managed — `.env` gitignored, Lasair token stored ✅

---

## 🔗 Related Pages

- [[Papers and Repositories]]
- [[Data Sources]]
- [[Acronyms and Glossary]]

---

*Last updated: 2026-06-01 — APIs tested, ANTARES coverage confirmed, pipeline architecture updated*
