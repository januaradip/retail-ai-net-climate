# Data and code: net environmental benefits of AI and digital technologies in food retail

Supporting data and code for the systematic review

> Putra, J. A., Ahmad, J. S. M., Suciati, N., Fatichah, C. *Do AI and digital technologies in food retail deliver net climate benefits? A systematic review of claimed savings, embodied burdens and rebound effects.* Submitted to *Sustainable Production and Consumption*.

Protocol (registered on OSF): https://doi.org/10.17605/OSF.IO/NU2T9

## Contents

### `data/`
| File | Content |
|---|---|
| `S1_search_strings.md` | Verbatim search strings for Scopus, Web of Science and IEEE Xplore (searches run 27–28 November 2026). |
| `screening_log.csv` | All 668 deduplicated records with title/abstract and full-text decisions. `tiab_decision`: Include / Uncertain / Exclude; `fulltext_decision`: Include or the exclusion code (X1 setting, X2 intervention, X3 outcome, X5 device not used in retail; see Table 3 of the article). |
| `S2_extraction.csv` | Extraction table for all 149 included studies (116 strand A benefit studies; 33 strand B burden studies, cluster "Burden (B)"): technology cluster, evidence level, own environmental figure, technology footprint, rebound, full-text access, membership of the quantitative set and, for the quantitative set, the country of origin of field or retailer data (`data_origin`). |
| `S3_appraisal_quantitative_studies.csv` | Appraisal codes for the 27 quantitative benefit studies (yes / partly / no), after adjudication of the double extraction. Scope is coded yes only when the study itself covers a whole store or a store network. |
| `S4_appraisal_lifecycle_studies.csv` | ISO 14040/44 reporting elements for the 15 strand B life-cycle studies (yes / partly / no / not reported). |
| `S5_harmonisation.csv` | Harmonised benefit of each store-level estimate in t CO₂e per store-year for the archetype store (low, high, mid), with evidence level, mechanism and conversion path. |
| `quantitative_set_fulltext_notes.csv` | Full-text check of the quantitative set: whether the full text was read and what was found on the reported figure, device footprint and baseline. |

### `reliability/`
Blind re-screening of a stratified 20% sample by a second reviewer and adjudication by a third reviewer (seed 42).

| File | Content |
|---|---|
| `title_abstract_sample.csv` | 133 title/abstract records: decisions of both reviewers, agreement, adjudicated outcome. |
| `fulltext_sample.csv` | 35 full texts: decisions, agreement on inclusion and on the exclusion code, adjudicated outcome. |
| `extraction_sample.csv` | Four extraction fields for six quantitative studies (24 comparisons). |

Agreement: title/abstract 93% (Cohen's κ = 0.83 for forwarding to full text; κ = 0.75 across include/uncertain/exclude), full text 94% (κ = 0.80), extraction fields 88%. Reviewer notes are kept in the original language (Indonesian).

### `double_extraction/`
Independent second extraction of the 27 quantitative studies by a co-author (J.S.M.A.), blind to the first author's codes, and adjudication of all disagreements by the corresponding author (N.S.).

| File | Content |
|---|---|
| `second_extractor_JSMA.xlsx` | The second extractor's workbook (instructions, extraction sheet, codebook); notes in Indonesian. |
| `first_extractor_S2_quantitative.csv`, `first_extractor_S3.csv` | The first author's codes for the 27 studies before adjudication. |
| `compare_double_extraction.py` | Agreement per field (percent agreement, Cohen's κ, PABAK) between the two extractors; run inside `double_extraction/` as `python compare_double_extraction.py second_extractor_JSMA.xlsx`. |
| `agreement_summary.csv` | Agreement before adjudication (294 paired codes in 12 fields; 84% overall). |
| `Adjudikasi_ekstraksi_ganda.xlsx` | The 46 disagreements with both codes, the proposed resolution, its reason and the adjudicator's final decision (Indonesian). |

### `code/`
Python 3 (numpy, pandas, matplotlib). Run the scripts from inside `code/` in this order:

| Script | Output |
|---|---|
| `netbenefit.py` | Monte Carlo net-benefit model (100,000 draws, seed 42): stack burdens, break-even reductions, margins of safety and scenarios A–C (base case C: sell-more substitution share s ~ U(0.5, 1) for markdown and pricing, rebound 0–30% and evidence deflator) → `netbenefit_results.json`, `netbenefit_results.csv` |
| `sensitivity.py` | One-at-a-time and compound robustness tests of the net-benefit map, including alternative food-waste emission factors, s = 1 and s = 0.25, and a cloud/SaaS and data layer of 0.5–5 MWh per store-year → `sensitivity_results.json` |
| `robustness2.py` | Alternative probability thresholds, share of each claim that must be realised, wider evidence deflator, set without conference papers → `robustness2_results.json` |
| `substitution.py` | Classification of the 19 estimates under alternative substitution shares (s = 1, U(0.5, 1), 0.5, 0.25, U(0, 1)) → `substitution_results.json` |
| `fig1_framework.py` | Fig. 1 (conceptual framework) |
| `fig23.py` | Fig. 2 (PRISMA flow) and Supplementary Fig. S1 (included studies) |
| `fig_gapmap.py` | Fig. 3 (evidence gap map); reads `../data/S2_extraction.csv` |
| `fig4.py` | Fig. 4 (harmonised benefits and ESL break-even); reads `../data/S5_harmonisation.csv` copied as `harmonisation_v2.csv` |
| `fig5.py` | Fig. 5 (break-even sensitivity, measured edge camera vs GPU computer vision) |
| `fig6.py` | Fig. 6 (net-benefit map); reads `netbenefit_results.json` |
| `figstyle.py` | Shared plotting style |

To reproduce Fig. 4, copy `data/S5_harmonisation.csv` to `code/harmonisation_v2.csv` first.

### `results/`
Outputs of `netbenefit.py`, `sensitivity.py`, `robustness2.py` and `substitution.py` as used in the article (Tables 7–8, Supplementary material S6–S8).

### `gpu_power/`
Measurement of GPU power for the in-store computer-vision case (Box 1).

- `T4_power_full_pipeline.ipynb`: Google Colab notebook that runs the full CARR activity-recognition pipeline (GSW-YOLO detection on every frame, CMA-StrongSORT tracking with OSNet re-identification, Farneback optical flow and trajectory features, YOLOv8n-pose every fourth frame, multiple-instance recognition head) on 2,893 frames of 11 CARR test videos, and logs board power every 0.1 s (60 s idle, 3 min at one real-time 15 fps stream, 90 s at maximum throughput; three repetitions). Notebook comments are in Indonesian.
- `run_*/summary.json`: per-run power, throughput, GPU utilisation and time per pipeline component.
- `run_*/power_log.csv`: raw power log (time, phase, W, utilisation, temperature).

Result (mean of three runs): 30.9 W for one 15 fps stream; at most 13.3 frames/s at 2.33 J per frame; GPU utilisation 28% (optical flow and trajectory features ran on the host CPU, which was not metered).

### `edge_power/`
Measurement of an edge camera and an equal-task GPU comparison for Box 1.

- `maixcam/Buat_Video_Uji_MaixCAM.ipynb`: Colab notebook that re-encodes the same 2,893 CARR test frames as one H.264 baseline video (15 fps, 1280x720) for the camera. Notebook comments are in Indonesian.
- `maixcam/carr_edge_bench.py`: MaixPy script for a MaixCAM 2 (Axera AX630C) that decodes the video, runs YOLO11n person detection (device-supplied COCO model, 640x480, NPU) and ByteTrack on every frame, paced at 15 fps (`MODE = "realtime"`) or unpaced (`"max"`), and logs frame rate and time per stage every 10 s.
- `edge_power_log.csv`: whole-device power from an FNIRSI FNB48P USB meter, computed as the difference in accumulated energy (Wh) between two readings 256-262 s apart, battery full and not charging; `meter_photos/` holds the start and end readings.
- `t4_same_task/`: the same YOLO11n + ByteTrack task on a Tesla T4 (notebook, three runs with `summary.json` and `power_log.csv`, GPU board power every 0.1 s).
- `same_task_comparison.csv`: summary of both devices.

Result: the camera drew 1.36 W idle, 1.67 W at 15 frames/s and 1.93 W at 45.2 frames/s (0.043 J per frame); the T4 drew 31.6 W for one 15 fps stream and 0.67 J per frame at 50.4 frames/s.

## Notes
- Full texts of the included studies are not redistributed for copyright reasons; DOIs are given in `S2_extraction.csv`.
- The CARR dataset and pipeline code are described in the authors' related publications and are not part of this repository.

## Contact
Nanik Suciati (corresponding author), Department of Informatics, Institut Teknologi Sepuluh Nopember, Surabaya, Indonesia — nanik@its.ac.id
