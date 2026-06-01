# Data Sources

All data sources for the project, grouped by their role in the pipeline.

---

## 🗺️ How Data Flows Into the Project

```
TRAINING DATA                    LIVE FEATURES                  OUTPUT
──────────────                   ─────────────                  ──────
TNS archive          ──┐         ANTARES  ──┐
OTTER (TDE catalog)  ──┤         Fink     ──┤
ZTF BTS catalog      ──┤  →  [ENSEMBLE]  ──┤  →  TNS AT Report
WISeREP (spectra)    ──┤         Lasair   ──┤            │
BTSbot training set  ──┘         ALeRCE   ──┘            │
                                 ASAS-SN (cross-check)    ▼
                                 ATLAS   (cross-check)  4MOST/TiDES
                                 Gaia    (cross-check)  spectroscopic
                                                        confirmation
                                                        → WISeREP/TNS
                                                        → retrain
```

> ⚠️ **Key fact:** Rubin/LSST is **photometric only** (ugrizy broadband filters, no spectrograph).
> Spectra come from dedicated follow-up telescopes — primarily **4MOST/TiDES** for LSST-era transients.
> Our model sits *upstream* of spectroscopic confirmation: we identify candidates photometrically,
> report to TNS, and 4MOST/TiDES confirms them. Those confirmations become our future training labels.

---

## 🔎 Source Map: Rubin vs LSST vs ZTF vs Brokers

The project uses several different kinds of "sources". They are not interchangeable.

### Observatories, Surveys, and Streams

| Name | What it is | What it gives us | What it does **not** give us | Role in this project |
|---|---|---|---|---|
| **Rubin Observatory / VRO** | The physical telescope facility in Chile | Images of the sky using the LSST Camera | Spectra; final transient labels by itself | Future observing facility behind LSST |
| **LSST** | The 10-year survey run by Rubin | Public alert packets, photometric measurements, image cutouts, long time-baseline light curves | Spectroscopic classifications | Future live alert stream for the classifier |
| **ZTF** | Existing Palomar time-domain survey | Mature public alerts, light curves, stamps, known broker support, many classified transients | Future LSST-scale depth/volume | Best starting point for training and pipeline development |
| **ZTF BTS** | Spectroscopic follow-up catalog from ZTF | Confirmed transient labels, especially common SNe negatives | Full alert-broker feature coverage for every object | Primary labelled training set |

### Brokers

Brokers are not telescopes. They receive alert streams from surveys such as ZTF or LSST, enrich the alerts, classify them, and expose APIs/portals.

| Broker | Input stream now / target | What we use | Notes |
|---|---|---|---|
| **ANTARES** | ZTF now; Rubin/LSST official broker | Live filtering, light-curve features, anomaly tags, thumbnails | Best target for the real-time filter architecture |
| **ALeRCE** | ZTF now; Rubin/LSST official broker | Classifier probabilities, light curves, crossmatches | Useful independent broker score |
| **Lasair** | ZTF now; Rubin/LSST official broker | NEEDLE SLSN/TDE candidate tables, host features | Requires account/API token |
| **Fink** | ZTF now; Rubin/LSST official broker | SN Ia, anomaly, SLSN/TDE-related scores where exposed | Some useful modules may not be exposed as simple public columns yet |

### Archives and Label Sources

| Source          | What it is                                     | What we use it for                                                     |
| --------------- | ---------------------------------------------- | ---------------------------------------------------------------------- |
| **TNS**         | Official transient reporting and naming system | Primary labels, AT report target, later validation                     |
| **WISeREP**     | Public spectroscopy archive                    | Verify classifications and retrieve spectra                            |
| **OTTER**       | TDE-focused multiwavelength repository         | Positive TDE examples and metadata                                     |
| **4MOST/TiDES** | Spectroscopic follow-up programme              | Future LSST-era confirmations, likely flowing back through TNS/WISeREP |

### Practical Rule

Use **ZTF + TNS/BTS/OTTER/WISeREP first** to build a labelled model now. Use **Rubin/LSST through brokers later** as the live discovery stream. Do not write "Rubin data" without saying whether you mean public alerts, broker-enriched alerts, images/catalogs, or spectroscopic labels.

---

## 🏷️ Part 1: Training Data (Labels + Ground Truth)

These sources give us confirmed, labelled objects — the ground truth used to train and evaluate the model.

---

### 1. TNS (Transient Name Server) — Primary Label Source

- **Website**: https://www.wis-tns.org/
- **Search API**: `https://www.wis-tns.org/search` (filter by type, date, survey)
- **Bulk report API**: `https://www.wis-tns.org/sites/default/files/api/tns2_manuals/TNS2.0_bulk_reports_manual.pdf`
- **Python clients**: `pip install tns-api` (temuller) · `pip install tnsquery` (emirkmo) · `pip install transientNamer`
- **Access**: Public read — account + bot required only for submitting reports
- **What we use it for**:
  - **Download all confirmed SLSNe-I** (filter: type = "SLSN-I") → positive labels
  - **Download all confirmed TDEs** (filter: type = "TDE") → positive labels
  - **Download confirmed SNe Ia, SN II, AGN** → negative labels
  - **Live validation**: after deploying our bot, check if our AT reports get spectroscopically confirmed
- **Approximate yield**: ~300–500 confirmed SLSNe + ~200–400 confirmed TDEs with ZTF coverage (2018–2026)
- **Notes**: TNS 2.0 (Jan 2025 update) now supports "Automatic Classification info as part of AT Discovery" — relevant for our reporting pipeline. Sample Python scripts available on TNS help page.

---

### 2. OTTER — Best TDE Photometric Archive

- **Website**: https://otter.astro.washington.edu/
- **GitHub org**: https://github.com/astro-otter
- **API docs**: https://otter.astro.washington.edu/api
- **Python client**: `pip install otter`
- **Paper**: Franz et al. 2026 — *The Open mulTiwavelength Transient Event Repository* | [IOP](https://iopscience.iop.org/article/10.3847/1538-4357/ae346e) · [arXiv:2509.05405](https://arxiv.org/abs/2509.05405)
- **Access**: Public — open-source, Python API + web application
- **What it provides**:
  - **240 TDE candidates** with ≥118,000 photometric observations
  - Full multiwavelength coverage: radio → optical → UV → X-ray
  - Metadata: coordinates, redshift, host galaxy, discovery date, classification
  - Data from multiple published sources aggregated into a single schema
- **What we use it for**: Best single source for TDE training data. Cross-match OTTER TDEs with ZTF alerts via broker APIs to get lightcurve + host features.
- **Notes**: Published March 2026. Infrastructure designed to expand to SNe, GRBs, FBOTs, FRBs in future releases.

---

### 3. ZTF BTS Catalog — Primary Negative Label Source

- **Website**: https://sites.astro.caltech.edu/ztf/bts/bts.php
- **Access**: Public — real-time updated catalog, downloadable table
- **Papers**:
  - Fremling et al. 2020 — *BTS Paper I: Spectroscopic Classification* | [ApJ](https://iopscience.iop.org/article/10.3847/1538-4357/ab8943)
  - Perley et al. 2020 — *BTS Paper II: Public Statistical Sample* | [ApJ](https://iopscience.iop.org/article/10.3847/1538-4357/abbd98)
- **What it provides**:
  - Every ZTF transient < 19 mag spectroscopically classified since June 2018
  - Types: SN Ia, SN Ib/c, SN II, SLSN, TDE, AGN, CV, and more
  - Columns: ZTF name, RA/Dec, peak magnitude, redshift, type, classification date
  - Real-time updated; currently 10,000+ classified events
- **What we use it for**: Our main source of **negative class labels** (SN Ia, SN II, AGN, CV). These are the contaminants our classifier must separate SLSNe/TDEs from. Can also pull confirmed SLSNe/TDEs from here as a cross-check against TNS.

---

### 4. WISeREP — Spectroscopic Archive (Historical Training Labels)

- **Website**: https://www.wiserep.org/
- **Python client**: `pip install wiserep-api` (temuller) — ✅ installed, v0.1.11
- **Access**: Public (guest download of public-domain spectra) · Free registration for full access
- **What it provides**:
  - Global archive of all published SN/TDE/SLSN spectra — optical, ASCII format (wavelength Å + flux)
  - **Every TNS classification spectrum is automatically ingested here**
  - Spectral types available: SLSN-I (type 18), TDE (type 120), SN Ia (type 3), SN II (type 10) and 40+ more
  - Metadata: redshift, classification date, telescope, instrument, phase
  - OTTER has a built-in utility to pull WISeREP spectra for its TDE catalog
- **What we use it for**:
  - Verify our positive training labels are correctly classified (spot-check)
  - Future: spectral feature extraction for Maven-style multimodal extension (Chapter 5)
  - Download spectra of confirmed SLSNe/TDEs by type: `wr.download_sn_list(spec_type='SLSN-I')`
- **Space**: ~500 SLSN+TDE spectra × ~50KB = ~25MB — negligible
- **Notes**: `wiserep-api` v0.1.11 installed and tested. `wiserep.org` returns HTTP 200. Bulk downloads can be slow — query per object rather than bulk where possible.

---

### 5. 4MOST / TiDES — Future Spectroscopic Confirmation Stream ⭐ KEY

- **Survey**: Time Domain Extragalactic Survey (TiDES) on the 4-metre Multi-Object Spectroscopic Telescope (4MOST)
- **Telescope**: ESO VISTA telescope, Paranal Observatory, Chile
- **Website**: https://www.4most.eu · https://tides.4most.eu
- **Paper**: Frohmaier et al. 2025 — *TiDES: The 4MOST Time Domain Extragalactic Survey* | [ApJ](https://iopscience.iop.org/article/10.3847/1538-4357/adff4e)
- **Status**: ✅ First light October 2025. Survey operations started.
- **What it is**:
  - The **dedicated spectroscopic follow-up programme for Rubin/LSST transients**
  - 5-year survey covering >14,000 deg² — overlapping with LSST footprint
  - Simultaneously takes spectra of LSST-discovered transients every time it observes
  - Will spectroscopically classify thousands of LSST SLSNe, TDEs, SNe Ia, and other transients
  - Spectra deposited to **WISeREP and TNS** — same flow as ZTF-era spectra today

> ⚠️ **Critical clarification: Rubin/LSST is photometric only.**
> The Vera C. Rubin Observatory has **no spectrograph**. It images in 6 broadband filters
> (ugrizy) and produces photometric alerts — no spectroscopic data whatsoever.
> Spectra require separate telescopes. 4MOST/TiDES is the primary spectroscopic
> complement for LSST-era transients.

- **Why this matters for our project**:

```
  Our ANTARES filter flags a SLSN/TDE candidate
           │
           ▼
  Submits TNS AT report
           │
           ▼
  4MOST/TiDES (or other programmes) observe it spectroscopically
           │
           ▼
  Spectrum posted to TNS + WISeREP with confirmed classification
           │
           ▼
  Our Active Learning loop picks up the new confirmed label → retrains model
```

  4MOST/TiDES is both our **validation mechanism** (did we report the right candidates?) and our **ongoing training data factory** (every confirmed LSST transient becomes a new label).

- **Data access**: Spectra flow into TNS and WISeREP as published — queryable via `tns-api` and `wiserep-api` exactly as ZTF-era spectra are today. No separate API needed.

---

### 5. BTSbot Training Set — Transfer Learning Baseline

- **Zenodo**: https://doi.org/10.5281/zenodo.1486200 (v10 training set)
- **HuggingFace**: `EiffL/btsbot` dataset
- **Models**: HuggingFace Hub (`btsbot` ConvNeXt/MaxViT)
- **License**: MIT — freely usable
- **What it provides**:
  - ~100k labelled ZTF alert examples (SN vs non-SN)
  - 24×24px image triplets (science, reference, difference) as `.npy` files
  - 25+ tabular features per alert: `magpsf`, `sigmapsf`, `classtar`, `distnr`, `fwhm`, `seeratio`, `drb`, `peakmag`, `age`, `days_since_peak`, `near_gaia`, `acai_*`
- **What we use it for**: Pre-trained image features for potential future extension. Feature schema is compatible with all ZTF broker alerts — confirms what columns to expect.

---

## 🤖 Part 2: Broker Feature Sources (Live + Historical)

These brokers provide the real-time ML classification scores and lightcurve features that form our model's input. **All four must be queried for every candidate object.**

---

### 6. Fink Broker — SLSN + TDE + SN Ia Scores

- **Website**: https://fink-broker.org · https://ztf.fink-portal.org
- **API**: `https://api.fink-portal.org/` (ZTF) · `https://api.lsst.fink-portal.org/` (LSST)
- **Documentation**: https://doc.lsst.fink-broker.org/
- **Python client**: `pip install fink-client`
- **Access**: Public — no credentials needed
- **What it provides for us**:
  - `rf_snia_vs_nonia` — Early SN Ia probability (active since Nov 2020)
  - `t2_tde` — TDE probability (Llamas Lanza & Karpov 2025; active Jan 2026)
  - NOMAI SLSN score (arXiv:2604.14761; active on ZTF stream)
  - Full ZTF lightcurve history per object
  - Anomaly detection scores
  - Catalog crossmatches
- **Historical access**: Query any ZTF object by ID via REST API — all scores available retrospectively
- **Key endpoints**: `/api/v1/objects` (by ZTF ID), `/api/v1/latests` (recent alerts by class), `/api/v1/classes` (all available classifier tags)
- **LSST status**: Transitioning to LSST stream (started Feb 2026)

---

### 7. Lasair Broker — NEEDLE SLSN + TDE Scores

- **Website**: https://lasair.lsst.ac.uk/
- **Documentation**: https://lasair.readthedocs.io/
- **Python client**: `pip install lasair` (official client)
- **Companion tool**: `pip install needle-track` (Sheng; for managing NEEDLE data locally)
- **Access**: Public — free account for API access
- **What it provides for us**:
  - `NEEDLE_SLSN_score` — SLSN-I probability from NEEDLE annotator
  - `NEEDLE_TDE_score` — TDE probability from NEEDLE annotator
  - `NEEDLE_SN_score` — Normal SN probability
  - Host galaxy association and photometry
  - ZTF lightcurve (assembled from alerts)
  - SQL-queryable filters for building custom object lists
- **Historical access**: NEEDLE annotation scores stored per-object; queryable via Lasair API
- **NEEDLE-TRACK**: New Python package by NEEDLE's author Xinyue Sheng for local management of Lasair NEEDLE data (PyPI: `needle-track`, GitHub: `XinyueSheng2019/NEEDLE-TRACK`)
- **LSST status**: Transitioning (Lasair-LSST in development)

---

### 8. ALeRCE Broker — TDE Score (4th Classifier) ⭐ NEW

- **Website**: https://alerce.online/ · https://api.alerce.online/ztf/v1
- **Documentation**: https://alerce.readthedocs.io/
- **Python client**: `pip install alerce`
- **Access**: Public — no credentials needed
- **Paper**: Pavez-Herrera et al. 2025 — *ALeRCE light curve classifier: TDE expansion pack* | [A&A](https://www.aanda.org/articles/aa/full_html/2024/12/aa50370-24/aa50370-24.html) · [arXiv:2503.19698](https://arxiv.org/abs/2503.19698)
- **What it provides for us**:
  - `lc_classifier_TDE` — TDE probability (**91% recall**, published March 2025)
  - `lc_classifier_SNIa` / `SNIbc` / `SNII` — SN subtype probabilities
  - `stamp_classifier` — real-bogus + broad type scores
  - ZTF lightcurve + variability features
  - AllWISE and ZTF color crossmatches
- **What we use it for**: 4th independent TDE score in our feature vector. Cross-broker TDE agreement analysis. Chilean-led Rubin community broker — LSST-ready.
- **Python example**:
  ```python
  from alerce.core import Alerce
  alerce = Alerce()
  # Query all objects classified as TDE
  tdes = alerce.query_objects(classifier="lc_classifier", class_name="TDE", format="pandas")
  # Get lightcurve for specific object
  lc = alerce.query_lightcurve("ZTF21abcdefg", format="pandas")
  ```
- **LSST status**: Official Rubin community broker; processing LSST alerts

---

### 9. ANTARES Broker — Features + Images + Lightcurves ✅ Fully Tested

- **Website**: https://antares.noirlab.edu/
- **API**: `https://api.antares.noirlab.edu/v1/`
- **Python client**: `pip install antares-client`
- **Access**: Public — no authentication required
- **Paper**: Matheson et al. 2021 | [AJ](https://iopscience.iop.org/article/10.3847/1538-3881/abd703)

**What ANTARES provides per locus (object):**

*156 pre-computed lightcurve features* — already calculated, no work needed:
```
Parametric fits (g + r bands each):
  feature_bazin_fit_rise_time_g/r       # rise time from Bazin model
  feature_bazin_fit_fall_time_g/r       # fade time
  feature_bazin_fit_amplitude_g/r       # peak brightness change
  feature_bazin_fit_reduced_chi2_g/r    # fit quality
  feature_villar_fit_plateau_duration_g/r   # plateau length (IIP/SLSN signal)
  feature_villar_fit_rise_time_g/r
  feature_villar_fit_plateau_rel_amplitude_g/r

Statistical features (g + r):
  feature_amplitude, feature_skew, feature_kurtosis
  feature_stetson_k, feature_eta_e, feature_cusum
  feature_beyond_1/2_std, feature_inter_percentile_range_2/10/25
  feature_mean, feature_median_absolute_deviation
  feature_linear_fit_slope, feature_linear_trend
  feature_maximum_slope, feature_duration

Periodicity (g + r):
  feature_period_0-4, feature_period_s_to_n_0-4
```

*Per-locus properties:*
- `anomaly_score` — pre-computed anomaly detection score (float)
- `anomaly_type` — Inlier / Outlier classification
- `num_alerts`, `num_mag_values`
- `oldest/newest/brightest_alert_magnitude` + observation times
- `survey` — ZTF IDs, fields, rcids
- Catalog crossmatch names: `gaia_dr3_gaia_source`, `gaia_dr2`, `gaia_dr3_variability`, `allwise`, `vsx`, `2mass_psc`, `bright_guide_star_cat`
- Tags (FAST + custom): `anomaly_color`, `anomaly_brightness`, `recent_reddening`, `lc_feature_extractor`, etc.

*Per-alert (detection-level), 48 ZTF + 10 ANTARES properties:*
```
Key ZTF features per detection:
  ztf_magpsf, ztf_sigmapsf     # PSF magnitude + error
  ztf_classtar                 # star/galaxy score (0=galaxy, 1=star)
  ztf_rb                       # real-bogus score
  ztf_distnr                   # distance to nearest source in ref image
  ztf_magnr, ztf_sigmagnr      # host/ref source magnitude
  ztf_fwhm, ztf_seeratio       # seeing quality
  ztf_chinr, ztf_elong         # source shape metrics
  ztf_isdiffpos                # is positive difference (brightening)
  ant_mjd, ant_mag, ant_magerr, ant_passband   # ANTARES photometry
```

*Thumbnail images (3 per alert):*
- **science** (target field), **reference** (template), **difference** (subtraction)
- **63×63 pixels, PNG, uint8** — served from Google Cloud Storage
- URL: `https://storage.googleapis.com/antares-production-ztf-stamps/{filename}`
- Directly downloadable, convertible to numpy array with `PIL.Image` → `np.array`
- Endpoint: `GET /v1/alerts/{alert_id}/thumbnails`

**API usage:**
```python
import requests
# Find locus by ZTF ID
r = requests.get('https://api.antares.noirlab.edu/v1/loci',
                 params={'ztf_object_id': 'ZTF19abzrhgq'})
locus_id = r.json()['data'][0]['id']

# Get full locus with 156 features
locus = requests.get(f'https://api.antares.noirlab.edu/v1/loci/{locus_id}').json()
features = locus['data']['attributes']['properties']  # 156 features
tags = locus['data']['attributes']['tags']            # FAST flags

# Get all alerts + lightcurve
alerts = requests.get(f'https://api.antares.noirlab.edu/v1/loci/{locus_id}/alerts').json()
detections = [a for a in alerts['data'] if 'upper_limit' not in a['id']]

# Get thumbnails for an alert
thumbs = requests.get(f'https://api.antares.noirlab.edu/v1/alerts/{alert_id}/thumbnails').json()
sci_url = [t for t in thumbs['data'] if t['attributes']['thumbnail_type']=='science'][0]['attributes']['src']
```

- **LSST status**: One of seven official Rubin brokers — transitioning to LSST stream

---

## 🔭 Part 3: Independent Surveys (Cross-Validation)

These are not brokers — they are independent telescopes providing photometry. Used to confirm multi-survey detections and add context features.

---

### 10. ASAS-SN — Independent Sky Survey

- **Website**: https://www.astronomy.ohio-state.edu/asassn/index.shtml
- **Sky Patrol**: https://asas-sn.github.io/skypatrol/index.html
- **Python client**: `pip install skypatrol`
- **Access**: Public — lightcurves without credentials
- **What it provides**: Historical lightcurves for 100M+ targets; nightly all-sky coverage; ~18.5 mag depth (g-band); 1000+ SN discoveries since inception
- **What we use it for**: Binary feature `asassn_match` — was this object also detected by ASAS-SN? Multi-survey agreement boosts confidence.

---

### 11. ATLAS — Independent Sky Survey

- **Website**: https://atlas.fallingstar.com/
- **Python client**: `pip install atlasapi`
- **Paper**: [arXiv:2506.06403](https://arxiv.org/abs/2506.06403)
- **Access**: Public via API
- **What it provides**: 24–48 hr cadence; ATLAS-c (cyan) + ATLAS-o (orange) filters; lightcurves + cutouts
- **What we use it for**: Binary feature `atlas_match` — was this object detected in ATLAS? Cross-survey confirmation.

---

### 12. Gaia Science Alerts — Space-Based Survey

- **Website**: https://gaia.esac.esa.int/tda-alerts/
- **Access**: Public — full archive downloadable
- **What it provides**: Full-sky homogeneous photometric alerts; good for crowded regions; continuous scanning
- **What we use it for**: Binary feature `gaia_match` — is there a Gaia alert at this position? Useful for hostless/dwarf-host SLSNe which may be missed by ground-based surveys.

---

## 📡 Part 4: ZTF Photometry Direct Access

### 13. ZTF via IRSA — Direct Lightcurve Access

- **API docs**: https://irsa.ipac.caltech.edu/docs/program_interface/ztf_lightcurve_api.html
- **Access**: Public — HTTP URL API, no credentials
- **What it provides**: ZTF lightcurves by position (cone search) or ZTF source ID; g, r, i bands; all epochs
- **What we use it for**: Backup photometry source — if a broker is unavailable or missing coverage, pull directly from IRSA. Good for computing our own lightcurve features independently of broker pre-processing.
- **Example**: `https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?POS=CIRCLE+RA+DEC+0.0003&BANDNAME=g`

---

## 🎯 Part 5: Reporting Target

### 14. TNS Bot (Output — not just input)

- **Registration**: https://www.wis-tns.org/bots
- **API manual**: https://www.wis-tns.org/sites/default/files/api/tns2_manuals/TNS2.0_bulk_reports_manual.pdf
- **Python tools**: `pip install tns-api` (temuller) · `pip install tom-tns` (TOMToolkit)
- **Access**: Requires account + registered bot (free, requires research group affiliation)
- **What we submit**:
  - **AT Report** (Astronomical Transient discovery): coordinates, ZTF photometry, discovery date, ML confidence score, which brokers flagged the object, candidate class (SLSN-I or TDE)
  - Format: JSON via Bulk API; asynchronous — submit and poll for reply
- **Validation metric**: Fraction of our AT reports that receive spectroscopic follow-up and confirmed classification on TNS

---

## 📊 Summary Table

| Source | Role | Access | Broker Scores? | Labels? | LSST Ready? |
|---|---|---|---|---|---|
| **TNS** | Training labels + reporting target | Public read; bot for write | ❌ | ✅ Spectroscopic | — |
| **OTTER** | TDE photometric archive | Public API | ❌ | ✅ TDE catalog | — |
| **ZTF BTS** | Negative labels (SN Ia, II, AGN) | Public download | ❌ | ✅ Spectroscopic | — |
| **WISeREP** | Spectral verification + future multimodal | Public (`wiserep-api` ✅ installed) | ❌ | ✅ Spectra (ASCII) | — |
| **4MOST/TiDES** | Future spectroscopic confirmations ⭐ | Public via TNS + WISeREP after publication | ❌ | ✅ Spectra for LSST transients | ✅ Dedicated LSST follow-up |
| **Rubin/LSST** | ❌ **NOT a spectroscopic source** | — | ❌ | ❌ Photometric only (ugrizy) | ✅ Alert stream only |
| **BTSbot data** | Transfer learning features | Public (MIT) | ❌ | ✅ SN vs not | — |
| **Fink** | SLSN + TDE + SN Ia scores | Public API | ✅ NOMAI, TDE, SN Ia | ❌ | ✅ Feb 2026 |
| **Lasair** | NEEDLE SLSN + TDE scores | Public + account | ✅ NEEDLE | ❌ | ✅ In progress |
| **ALeRCE** | TDE score (4th broker) ⭐ | Public API | ✅ TDE (91% recall) | ❌ | ✅ Official |
| **ANTARES** | Anomaly flags + lightcurves | Public API | ✅ FAST flags | ❌ | ✅ Official |
| **ASAS-SN** | Cross-survey confirmation | Public API | ❌ | ❌ | ❌ |
| **ATLAS** | Cross-survey confirmation | Public API | ❌ | ❌ | ❌ |
| **Gaia** | Space-based cross-check | Public download | ❌ | ❌ | ❌ |
| **ZTF IRSA** | Direct photometry backup | Public URL API | ❌ | ❌ | — |

---

## 🔧 Data Collection Workflow

```
Step 1: Build label set
  TNS search → download all SLSN-I (type filter) → ~300-500 objects
  TNS search → download all TDE (type filter)     → ~200-400 objects
  OTTER API  → 240 TDE candidates with photometry  (cross-match with TNS)
  ZTF BTS    → download all SN Ia, SN II, AGN      → 3000+ objects

Step 2: For each labelled object, query all 4 brokers
  fink-client  → NOMAI score, TDE score, SN Ia score
  lasair API   → NEEDLE SLSN score, NEEDLE TDE score
  ALeRCE       → lc_classifier TDE probability
  antares-client → FAST channel flags, lightcurve

Step 3: Compute lightcurve + host features
  From any broker: peak_mag, rise_time, duration, color, drb, n_detections
  From Lasair crossmatch: host_offset, host_mag, host_color

Step 4: Cross-survey flags
  ASAS-SN: was this object detected?
  ATLAS: was this object detected?
  Gaia: Gaia Science Alert at this position?

Step 5: Assemble training matrix
  Rows: one per labelled object (~4000-5000 total)
  Columns: all broker scores + lightcurve + host + cross-survey flags
  Label: SLSN / TDE / other
```

---

## ✅ Access Status (Tested 2026-06-01)

| # | Source | Status | Notes |
|---|---|---|---|
| 1 | **TNS account** | ✅ Account created | Bot registration pending — needed before AT reports can be submitted |
| 2 | **Fink API** | ✅ Working | `https://api.ztf.fink-portal.org/api/v1/objects` — 156 columns returned per alert. Has `d:rf_snia_vs_nonia`, `d:snn_sn_vs_all`, `d:anomaly_score`. SLSN candidate tag available via `/api/v1/latests?class=SLSN+candidate`. ⚠️ No dedicated TDE classifier column in alert output — Fink TDE module (Jan 2026) scores not yet exposed as a named column; TDE objects currently only identifiable via `(TNS) TDE` crossmatch tag |
| 3 | **Lasair API** | ✅ Working | Token confirmed working with `Authorization: Token <token>` header on POST `/api/query/`. **How NEEDLE scores are stored:** objects that pass NEEDLE's threshold appear in pre-filtered tables — `ext_NEEDLE_TH` (with host galaxy), `ext_tde` (TDE candidates), `ext_SLSN` (SLSN candidates). AT2019qiz (known TDE) confirmed present in both `ext_NEEDLE_TH` and `ext_tde`. Each table has 1000+ objects. Query format: `POST /api/query/` with `tables=ext_tde`, `selected=objectId,...`, `conditions=objectId='ZTF...'`. ⚠️ Continuous probability scores (0–1) not exposed as columns — presence in table = passed threshold. Available lightcurve columns: `magrmin`, `g_minus_r`, `dmdt_r`, `distpsnr1`, `sgscore1`, `ncandgp` etc. |
| 4 | **ALeRCE API** | ✅ Working | `https://api.alerce.online/ztf/v1/objects/{id}/probabilities` returns all classifier scores. Has `lc_classifier` with TDE, SLSN, SNIa, SNII classes. ⚠️ TDE score for AT2019qiz (a known TDE) came back at 0.020 — the new TDE expansion pack (Pavez-Herrera 2025) may not yet be the live classifier in the API. Use `LC_classifier_BHRF_forced_phot` class=TDE as backup |
| 5 | **OTTER** | ✅ Installed | Package is `astro-otter` (not `otter`) — `pip install astro-otter`. v1.2.5 installed. Requires one-time 64MB dustmaps download on first run (`from dustmaps.config import config; config.reset()`). API: `otter.Otter().query(type='TDE')` |
| 6 | **ZTF BTS catalog** | ✅ Downloaded | 20,292 rows total; 12,907 with spectroscopic type. **168 SLSNe + 77 TDEs + 7,891 SN Ia + 1,735 SN II + 684 CVs + 404 AGN** + more. Download: `https://sites.astro.caltech.edu/ztf/bts/explorer.php?f=s&subsample=full&format=csv`. ⚠️ CSV has no header row — parse manually (split by comma, assign columns: ZTFID, IAUID, RA, Dec, peakt, peakfilt, peakmag, peakabs, duration, rise, fade, type, redshift, b, A_V) |

### ⚠️ Key Findings from Testing

1. **Fink TDE scores** — the Jan 2026 TDE module does not yet appear as a named column in the alert API. Currently only `SLSN candidate` is a Fink classifier tag. TDE objects are identifiable via TNS crossmatch tag only. Monitor fink-broker.org for when `t2_tde` column is exposed.
2. **ALeRCE TDE classifier** — the March 2025 TDE expansion pack (91% recall) may not yet be the live API classifier. The `lc_classifier` TDE scores returned appear to be from an older model. Check `query_classifiers()` to confirm which version is live.
3. **Lasair registration** — this is the only blocker right now. Free account at `lasair-ztf.lsst.ac.uk/register` unlocks NEEDLE scores for all objects.
4. **ZTF BTS has 168 SLSNe + 77 TDEs** — enough for a training set starting point, even before querying TNS and OTTER.

---

## 🔗 Related Pages

- [[Project Plan]]
- [[Papers and Repositories]]
- [[Acronyms and Glossary]]

---

*Last updated: 2026-06-01*


---

## 🔄 Data Collection Strategy: Dual Approach (2026-06-01)

After initial testing, we implemented a **dual collection strategy** to maximize data availability:

### Approach 1: BTS-Based Collection (Label → Features)

**Goal:** Query brokers for ZTF BTS catalog objects  
**Process:** ZTF BTS spectroscopic labels → Query ANTARES/Lasair/ALeRCE/Fink  
**Result:** Low hit rate (~0-5%) - many BTS objects classified via targeted spectroscopic follow-up, not in broker alert streams  
**Value:** Measures broker coverage, finds high-quality objects when available

### Approach 2: Broker-Sourced Collection (Features → Labels) ⭐ PRIMARY

**Goal:** Query brokers for their SLSN/TDE candidates, then get labels  
**Process:** ALeRCE SLSN candidates → Cross-match with TNS → Full broker features  
**Result:** High hit rate (33/100 = 33% labeled, 100% have ALeRCE features)  
**Value:** Guaranteed broker features for all objects, sufficient training set

**Data flow:**
```
ALeRCE flags SLSN candidates (100 objects)
  ↓
Cross-match with TNS/BTS catalog
  ↓
33 objects with confirmed labels (8 SLSN-I, 3 TDE, 22 other types)
  ↓
Query all brokers for full features (ANTARES, Lasair, Fink)
  ↓
Training set: 33 objects × [ALeRCE features + partial other broker features]
```

### Why Dual Approach?

**BTS vs. Broker databases are separate systems:**

| System | Data Source | Selection | Coverage |
|---|---|---|---|
| **ZTF BTS** | Targeted spectroscopic follow-up | Human-curated, published objects | ~20,000 classified transients |
| **Broker databases** | ZTF alert stream (public) | Automated real-time processing | Millions of alerts, filtered candidates |

**Key insight:** Not all BTS objects trigger public alerts → Not in broker databases.  
**Solution:** Reverse the query - start with broker candidates, then find their labels.

### Final Training Set

**Broker-sourced collection (PRIMARY):**
- 33 labeled objects from ALeRCE SLSN candidate list
- 11 positives: 8 SLSN-I + 3 TDE
- 22 negatives: SN IIn, SN II, SN Ia, SLSN-II (related types for classifier robustness)
- 100% ALeRCE feature coverage
- Partial ANTARES/Lasair/Fink coverage

**BTS-based collection (SUPPLEMENTAL):**
- Ongoing query of 711 ZTF BTS objects
- Expected: 0-50 objects with broker overlap
- Value: Diversity of spectroscopic types, coverage statistics

**Combined:** 30-80 total objects with multi-broker features, sufficient for proof-of-concept Masters thesis model.

### Data Files

```
data/
├── raw/
│   ├── bts_labelled.json           # 12,100 ZTF BTS objects with spectroscopic labels
│   └── training_set.json           # 711 objects (178 SLSN-I/TDE + 533 negatives)
└── processed/
    ├── collection_progress.json    # BTS-based collection (ANTARES/Lasair/ALeRCE/Fink)
    └── broker_sourced/
        ├── broker_candidates.json  # 100 ALeRCE SLSN candidates
        └── broker_features.json    # 33 labeled objects with full broker features ⭐
```

### Collection Scripts

- `scripts/collect_training_data.py` - BTS-based (label → features)
- `scripts/collect_broker_candidates.py` - Query ALeRCE for SLSN candidates
- `scripts/collect_broker_features.py` - Broker-sourced (features → labels) ⭐
- `scripts/monitor_collection.py` - Progress tracker
- `scripts/status_dashboard.sh` - Real-time status of both collections

---
