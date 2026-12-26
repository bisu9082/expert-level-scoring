# Data and code: scoring rules behind expert-level claims in chemical identification

Material for the manuscript "Which expert? Scoring rules behind expert-level claims in chemical identification" (J. Yoo, D.-H. Lee, J. Kim, K. Kang).

## Reproduce

Run everything from the repository root with Python 3.

```
pip install -r requirements.txt
python code/opcw_estimands.py                       # OPCW tests 46 to 58, four definitions
python code/fish_estimands.py data/fish_fig3_counts.csv
python code/secs_which_expert.py                    # who is counted as an expert
python code/recover_scores.py                       # scores recovered from means and deviations
python code/a3_a7_rescale.py                        # one human data set used in two papers
python code/miss_clustering.py                      # do misses gather in few laboratories?
python code/figures.py                              # Figs 1 to 5 and Supplementary Fig. 1
python code/check_results.py [path/to/main.tex]     # recomputes the numbers in the Results
```

Without a path, `check_results.py` recomputes the numbers and compares them with the values quoted in the paper. With the LaTeX source it also checks that the text states them.

## Data

| File | Content | Source |
|---|---|---|
| `data/opcw_pt.csv` | 225 laboratory results in 13 proficiency tests | public notes of the OPCW Director-General; document numbers in column `doc` |
| `data/ice_rounds_estimands.csv` | accuracy in seven UNODC rounds under six definitions, 95% bootstrap intervals | UNODC summary reports, seized materials, 2022/1 to 2025/1 |
| `data/ice_rounds_misses.csv` | laboratories that missed each target, and laboratories with every target, by round | same reports |
| `data/fish_fig3_counts.csv` | compounds found by each participant | read from Fig. 3 of Duerig et al. 2023, doi 10.1016/j.envint.2023.108288, CC BY 4.0 |
| `data/reporting_items.csv`, `data/reporting_codes.csv` | 12 items extracted from eight AI papers; 2 stated, 1 partly stated, 0 not found | the papers named in the file |
| `data/*_output.txt` | printed output of the scripts | |
| `search/` | search scripts and record counts | |
| `third_party/LLM-NMR/` | mixed-model output released by the NMR-Challenge study, unchanged | github.com/ATOMSLab/LLM-NMR, MIT licence |

**OPCW laboratories** are given as codes. The notes themselves name every laboratory. The paper also gives the four accuracies without the authors' institute; that line needs the names and is not reproduced here.

**UNODC results by laboratory** are not included, because the reports are under copyright. To rebuild them, download the seven summary reports from https://www.unodc.org/documents/scientific/ (`Summary_report_<round>_SM.pdf`; `_SM_final.pdf` for 2023-2, 2024-2 and 2025-1), convert each with `pdftotext -layout` to `data/src/ice/<round>.txt`, then run from `data/`:

```
python ../code/ice_extract2.py src/ice ice_all
python ../code/ice_isomers.py
python ../code/ice_rounds.py
```

## Use of AI

Claude Opus 5.6 (Anthropic) was used to search, extract and write the code. The Methods of the paper describe this.

## Licence

Code: MIT (`LICENSE`). Data tables: CC BY 4.0.
