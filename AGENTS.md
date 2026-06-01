# AGENTS.md

Guidance for AI/code agents working in this repository.

## Project Context

This is a Masters research workspace focused on detecting and classifying rare transient events in the night sky, especially:

- SLSNe / SLSN-I: superluminous supernovae
- TDEs: tidal disruption events

Working thesis direction:

> Automated TNS reporting of rare transients via multi-broker ensemble classification in the Rubin LSST era.

The practical system should identify high-confidence SLSN/TDE candidates from photometric alerts, combine evidence from multiple brokers, and prepare candidates for Transient Name Server reporting and later spectroscopic validation.

## Source Priority

Use sources in this order unless there is a strong reason not to.

1. ZTF-era labelled data for immediate training
   - TNS: primary spectroscopic labels and final validation target.
   - ZTF BTS: strong labelled baseline, especially negatives and common SN contaminants.
   - OTTER: best TDE-focused archive.
   - WISeREP: spectra and label verification.

2. Broker data for live and historical feature extraction
   - ANTARES: primary live-ingestion target and source of light-curve features, tags, alerts, and thumbnails.
   - ALeRCE: classifier probabilities and ZTF light curves.
   - Lasair: NEEDLE SLSN/TDE candidate tables and host features.
   - Fink: SN Ia, SLSN, TDE/anomaly modules where exposed by the public APIs.

3. Rubin/LSST for the forward-looking live stream
   - Rubin alerts are world-public via community brokers.
   - Treat Rubin as the main future alert source, not as the first training-label source.
   - Do not assume Rubin supplies spectra. Rubin/LSST is an imaging survey using broad photometric filters; spectroscopic labels must come from follow-up and archives such as TNS/WISeREP.

4. Independent survey checks
   - ASAS-SN, ATLAS, and Gaia are cross-survey context features, not primary labels.

## Current Advice

Rubin data is likely to become the most important live alert source for this project, but it is not the best first source for supervised model training.

Start with ZTF-era data because it already has mature broker coverage, public labels, known contaminants, and enough confirmed SLSNe/TDEs to build a first model. Design the pipeline so the feature schema can migrate to Rubin broker alerts later.

Recommended immediate sequence:

1. Build a clean labelled table from ZTF BTS, TNS, and OTTER.
2. Cross-match each labelled object into ANTARES, ALeRCE, Lasair, and Fink.
3. Train a tabular baseline first using broker scores, light-curve features, host features, and cross-survey flags.
4. Calibrate probabilities before using any threshold for reporting.
5. Add image triplets only after the tabular baseline and labels are stable.
6. Use Rubin alerts through brokers for live candidate discovery once the alert stream and broker fields are stable enough for this science case.

## Research Rules

- Prefer official project documentation and primary papers over blog posts.
- When using current Rubin, broker, or API claims, verify them against current web docs before editing project notes.
- Record the access date for time-sensitive claims.
- Separate three concepts clearly:
  - alert availability
  - image/catalog availability
  - spectroscopic label availability
- Avoid writing that Rubin data is "readily available" without specifying which data product. Public alerts are available through brokers; Rubin Science Platform access and some processed images/catalogs require data rights or embargo handling.

## Coding Rules

- Keep scripts simple, reproducible, and resumable.
- Save intermediate results after each object or small batch.
- Do not commit API tokens or credentials. Use `.env` and keep `.env.example` updated.
- Prefer structured JSON/CSV outputs under `data/raw` and `data/processed` when those directories exist.
- Log source, query time, object ID, and failure reason for every broker query.
- Use conservative retry logic for public APIs.
- Treat missing broker features as expected data, not as fatal errors.

## Useful Local Docs

- `Masters/Masters/Project Plan.md`
- `Masters/Masters/Data Sources.md`
- `Masters/Masters/Papers and Repositories.md`
- `Masters/Masters/Acronyms and Glossary.md`

## Current Web Sources To Recheck

- Rubin data policy: https://rubinobservatory.org/for-scientists/data-products/data-policy
- Rubin alerts and brokers: https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers
- Rubin prompt-products access: https://prompt-products.lsst.io/access/index.html
- Rubin Early Science Program RTN-011: https://rtn-011.lsst.io/
- ANTARES: https://antares.noirlab.edu/
- ALeRCE: https://alerce.online/
- Lasair: https://lasair.lsst.ac.uk/
- Fink: https://fink-broker.org/
- TNS: https://www.wis-tns.org/
