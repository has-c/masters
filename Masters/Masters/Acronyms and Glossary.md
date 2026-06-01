# Acronyms & Glossary

> Quick-reference for all abbreviations, acronyms, and jargon used in this project. Sorted alphabetically within each category.

---

## 📡 Surveys & Telescopes

| Acronym | Full Name | Notes |
|---|---|---|
| **ASAS-SN** | All-Sky Automated Survey for Supernovae | 24 robotic 14-cm telescopes worldwide; ~18.5 mag depth; 1000+ SNe discovered |
| **ATLAS** | Asteroid Terrestrial-impact Last Alert System | Hawaii + South Africa network; 24–48 hr cadence; ATLAS-c (orange) and ATLAS-o (blue) filters |
| **Gaia** | Global Astrometric Interferometer for Astrophysics | ESA space telescope; full-sky homogeneous coverage; Gaia Science Alerts stream |
| **LSST** | Legacy Survey of Space and Time | 10-year time-domain imaging survey run by Rubin Observatory; 6 broad photometric filters (`ugrizy`); produces public alert packets through brokers |
| **Rubin** | Vera C. Rubin Observatory | The physical observatory/telescope facility in Chile. Rubin runs LSST; it is not itself a broker or label archive |
| **VRO** | Vera C. Rubin Observatory | Same as Rubin; often used as shorthand in project notes |
| **ZTF** | Zwicky Transient Facility | Existing Palomar sky survey; public alert stream; g/r/i photometry; image stamps; main precursor dataset for LSST-style transient work |

---

## 🧭 Source Types: What Each Thing Means

| Type | Examples | What it means | What we use it for |
|---|---|---|---|
| **Observatory / telescope** | Rubin, Palomar, Gaia, ATLAS, ASAS-SN | Physical instrument or facility that observes the sky | Produces images/measurements |
| **Survey** | LSST, ZTF, ZTF BTS, ASAS-SN, ATLAS | Observing programme or catalog built from telescope data | Photometric detections, light curves, sometimes labelled catalogs |
| **Alert stream** | ZTF alerts, LSST alerts | Near-real-time packets for sources that changed brightness or position | Live candidate discovery |
| **Broker** | ANTARES, ALeRCE, Lasair, Fink | Software system that ingests alert streams, enriches them, crossmatches catalogs, and runs classifiers | Features, scores, filtering, APIs |
| **Archive / label source** | TNS, WISeREP, OTTER, ZTF BTS | Curated historical database or catalog | Training labels, spectra, validation |
| **Follow-up programme** | 4MOST/TiDES, SEDM | Telescope programme that observes candidates after discovery | Spectroscopic confirmation |

### Key Distinctions

- **Rubin vs LSST:** Rubin is the observatory; LSST is the 10-year survey Rubin runs.
- **LSST vs ZTF:** LSST is the new deeper Southern-sky survey; ZTF is the existing Palomar survey and best immediate training/development source.
- **Survey vs broker:** ZTF/LSST create alerts; ANTARES/ALeRCE/Lasair/Fink process and serve those alerts.
- **Alert vs label:** An alert says "something changed"; a label says what it was, usually after spectroscopy or expert/catalog classification.
- **Photometry vs spectroscopy:** Rubin/LSST and ZTF provide photometric time-series data. Confirmed physical classes usually require spectroscopy from TNS/WISeREP-linked follow-up.

---

## 🌌 Transient & Object Types

| Acronym    | Full Name                      | Notes                                                                                                      |
| ---------- | ------------------------------ | ---------------------------------------------------------------------------------------------------------- |
| **AGN**    | Active Galactic Nucleus        | Supermassive black hole actively accreting; major contaminant in transient searches                        |
| **AT**     | Astronomical Transient         | Formal TNS report type for photometric discoveries (before spectroscopic confirmation)                     |
| **CV**     | Cataclysmic Variable           | Binary star system with mass transfer; common contaminant in transient searches                            |
| **FRB**    | Fast Radio Burst               | Millisecond-duration radio transient; TNS now covers these                                                 |
| **GW**     | Gravitational Wave             | Detected by LIGO/Virgo; LVK events tracked on TNS                                                          |
| **KN**     | Kilonova                       | Optical transient from neutron star merger; Fink has a kilonova science module                             |
| **SN**     | Supernova                      | Stellar explosion; plural: SNe                                                                             |
| **SN Ia**  | Type Ia Supernova              | Thermonuclear SN from white dwarf; used as standard candles; primary target of Fink EarlySNIa              |
| **SN IIP** | Type IIP Supernova             | Core-collapse SN with hydrogen envelope and plateau lightcurve; e.g. SN 2024jlf (BTSbot-nearby)            |
| **SLSN**   | Superluminous Supernova        | 10–100× brighter than normal SNe; hydrogen-poor variant = SLSN-I; primary target of NEEDLE and NOMAI       |
| **SLSN-I** | Superluminous Supernova Type I | Hydrogen-poor SLSN; targeted by NEEDLE classifier                                                          |
| **TDE**    | Tidal Disruption Event         | Star torn apart by a supermassive black hole; rare, luminous flare; targeted by NEEDLE and Fink TDE module |

---

## 🤖 Classifiers & Models

| Acronym / Name | Full Name | Notes |
|---|---|---|
| **AAS2RTO** | Automated Alert Streams to Real-Time Observations | Python tool for flexible transient candidate prioritisation; accepts criteria from any broker |
| **BTSbot** | Bright Transient Survey bot | Multi-modal CNN (ConvNeXt / MaxViT) for SN identification; image triplets + 25 features; 99% completeness; first fully automated TNS reporter |
| **BTSbot-nearby** | — | Extension of BTSbot for nearby (d < 60 Mpc) infant SNe; autonomous ToO triggering |
| **ELEPHANT** | ExtragaLactic alErt Pipeline for Hostless AstroNomical Transients | Fink-based pipeline for hostless extragalactic transients |
| **Maven** | Multimodal Astrophysical Vision Encoder Network *(name, not strict acronym)* | Foundation model pre-trained on 0.5M synthetic SNe; contrastive photometry + spectroscopy alignment |
| **NEEDLE** | Neural Engine for Discovering Luminous Events | Hybrid CNN + dense network for SLSN-I and TDE classification; runs daily on Lasair; reports AstroNotes to TNS |
| **NightLANP** | Neural Process Family for Ultrafast and Class-Agnostic Light Curve Reconstruction *(working title)* | Combines Gaussian Processes with neural processes for probabilistic light-curve reconstruction |
| **NOMAI** | *(classifier name; acronym not published)* | Real-time SLSN photometric classifier within Fink; uses 30+ day ZTF light curves; no spectroscopic redshift needed |
| **SNIascore** | — | Automated spectroscopic SN Ia classifier integrated with BTSbot pipeline |

---

## 🏗️ Brokers & Platforms

| Acronym | Full Name | Notes |
|---|---|---|
| **ALeRCE** | Automatic Learning for the Rapid Classification of Events | Chilean-led Rubin community broker |
| **AMPEL** | Alert Management, Photometry, and Evaluation of Lightcurves | One of the seven official Rubin LSST community brokers |
| **ANTARES** | Arizona-NOIRLab Temporal Analysis and Response to Events System | NOIRLab/NSF broker; ingests ZTF public stream; LOCI object aggregation; FAST anomaly channels |
| **Babamul** | *(not an acronym)* | One of the seven official Rubin LSST community brokers |
| **Fink** | *(not an acronym; named after the bird)* | European ACME broker; 180M+ ZTF alerts processed; built-in AL for SN Ia; TDE module (Jan 2026) |
| **Lasair** | *(not an acronym)* | UK community broker (Scotland + QUB); integrates NEEDLE; crossmatches host galaxies |
| **Pitt-Google** | *(not an acronym)* | One of the seven official Rubin LSST community brokers |
| **SkyPortal** | *(not an acronym)* | Open-source transient management platform; full TNS integration with automated reporting |
| **TOM** | Target and Observation Manager | Toolkit (`tomtoolkit`) for managing follow-up of transients; `tom_tns` module for TNS reporting |

---

## 📋 Reporting & Archives

| Acronym | Full Name | Notes |
|---|---|---|
| **ADS** | Astrophysics Data System | NASA-hosted paper archive (ui.adsabs.harvard.edu) |
| **IAU** | International Astronomical Union | Governing body that sanctions TNS as the official transient naming mechanism |
| **OSC** | Open Supernova Catalog | Community-maintained catalog of all published SNe |
| **TNS** | Transient Name Server | Official IAU mechanism for reporting and naming astronomical transients (wis-tns.org); AT reports, Classification reports, AstroNotes |

---

## 📊 Methods & Statistics

| Acronym | Full Name | Notes |
|---|---|---|
| **AL** | Active Learning | ML strategy that queries the most informative labels first; used by Fink for SN Ia follow-up optimisation |
| **CNN** | Convolutional Neural Network | Core architecture for image-based transient classification (BTSbot, NEEDLE) |
| **DL** | Deep Learning | Umbrella term for neural network-based ML |
| **DRB** | Deep Real-Bogus score | ZTF quality metric: probability an alert is a real astrophysical source (vs artefact) |
| **FAST** | *(ANTARES anomaly channels)* | ANTARES pre-classification labels: color, brightness, variability, spatial, multi-band, catalog anomalies |
| **GP** | Gaussian Process | Probabilistic interpolation of light curves; used in NightLANP |
| **LOCI** | *(ANTARES object model)* | ANTARES model that aggregates multiple alerts into a single transient object with full lightcurve history |
| **ML** | Machine Learning | — |
| **MJD** | Modified Julian Date | Standard astronomical timestamp (days since 17 Nov 1858) |
| **RF** | Random Forest | Ensemble tree-based classifier; used in Fink EarlySNIa and AGN module |
| **ToO** | Target of Opportunity | Triggered observation request; used by BTSbot-nearby to autonomously request spectroscopy |

---

## 🌠 Photometry & Instrumentation

| Acronym | Full Name | Notes |
|---|---|---|
| **ANU** | Australian National University | Operates 2.3m telescope; used in Fink active learning follow-up campaign (92 spectra) |
| **FWHM** | Full Width at Half Maximum | Measure of image sharpness / seeing quality; ZTF alert feature |
| **mag** | Magnitude | Logarithmic scale of brightness; lower = brighter |
| **Mpc** | Megaparsec | ~3.26 million light-years; standard cosmological distance unit |
| **PSF** | Point Spread Function | Profile of how a point source (star) appears through a telescope + atmosphere |
| **RA / Dec** | Right Ascension / Declination | Celestial coordinate system (equivalent of longitude/latitude on sky) |
| **SEDM** | SED Machine | Robotic integral-field spectrograph at Palomar; primary spectroscopic follow-up instrument for BTSbot |
| **ToO** | Target of Opportunity | *(see Methods above)* |

---

## 🛠️ Software, APIs & Infrastructure

| Acronym | Full Name | Notes |
|---|---|---|
| **API** | Application Programming Interface | — |
| **CSDC** | Community Science and Data Center | NOIRLab division that develops and maintains ANTARES |
| **DESC** | Dark Energy Science Collaboration | Rubin Observatory science collaboration; produces simulation data (OpenUniverse) |
| **JSON** | JavaScript Object Notation | Data format used by TNS Bulk API and broker APIs |
| **LVK** | LIGO-Virgo-KAGRA | GW detector collaboration; events tracked on TNS |
| **NSF** | National Science Foundation | Funds NOIRLab, ANTARES, and other US astronomy infrastructure |
| **PyPI** | Python Package Index | `pip install` repository |

---

## 📚 Journals & Publication Venues

| Acronym | Full Name |
|---|---|
| **A&A** | Astronomy & Astrophysics |
| **AJ** | Astronomical Journal |
| **ApJ** | Astrophysical Journal |
| **ApJS** | Astrophysical Journal Supplement Series |
| **IOP** | Institute of Physics (publisher) |
| **MNRAS** | Monthly Notices of the Royal Astronomical Society |
| **PASA** | Publications of the Astronomical Society of Australia |

---

## 🔗 Related Pages

- [[Papers and Repositories]]
- [[Data Sources]]
- [[Project Plan]]

---

*Last updated: 2026-06-01*
