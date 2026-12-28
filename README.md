# Data and code: sensitivity of human–AI performance comparisons to scoring and study design in chemistry

Material for the manuscript "Sensitivity of human–AI performance comparisons to scoring and study design in chemistry" (J. Yoo, D.-H. Lee, J. Kim, K. Kang).

## Reproduce

Run everything from the repository root with Python 3.

```
pip install -r requirements.txt
python code/gap_sensitivity.py > data/gap_output.txt     # model minus people, every setting with both scores
python code/secs_which_expert.py                          # who is counted as an expert
python code/recover_scores.py                             # scores recovered from means and deviations
python code/a3_a7_rescale.py                              # one human data set used in two papers
python code/opcw_estimands.py                             # OPCW tests 46 to 58, four definitions
python code/opcw_rules.py                                 # the same tests, effects by chemical and by laboratory
python code/fish_estimands.py data/fish_fig3_counts.csv
python code/miss_clustering.py                            # do misses gather in few laboratories?
git clone https://github.com/lamalab-org/chembench third_party/chembench && git -C third_party/chembench checkout 45f8bad
python code/chembench_gap.py third_party/chembench > data/chembench_output.txt   # rescoring of ChemBench
python code/figures_main.py                               # Figs 1 to 3 and 5, Supplementary Figs 1 to 4
python code/fig_chembench.py                              # Fig. 4
python code/check_results.py [path/to/main.tex]           # recomputes the numbers in the paper
```

Without a path, `check_results.py` prints the statements it computes. With the LaTeX source it checks that the text contains them. Checks that need UNODC results by laboratory are skipped if these have not been rebuilt (see below).

## Data

| File | Content | Source |
|---|---|---|
| `data/opcw_pt.csv` | 225 laboratory results in 13 proficiency tests | public notes of the OPCW Director-General; document numbers in column `doc` |
| `data/gap_scores.csv` | scores of model and people for every setting in which a paper gives both | the papers named in the file, with table |
| `data/unodc_estimates.csv` | accuracy in seven UNODC rounds under seven definitions, 95% bootstrap intervals; the only source of these values in the paper | UNODC summary reports, seized materials, 2022/1 to 2025/1 |
| `data/rule_combinations.csv` | the same rounds under every combination of four rules | same reports |
| `data/unodc_expected.csv` | share of laboratories expected to find every target if misses were independent | same reports |
| `data/ice_rounds_misses.csv` | laboratories that missed each target, and laboratories with every target, by round | same reports |
| `data/fish_fig3_counts.csv` | compounds found by each participant | read from Fig. 3 of Duerig et al. 2023, doi 10.1016/j.envint.2023.108288, CC BY 4.0 |
| `data/reporting_items.csv`, `data/reporting_codes.csv` | 12 items extracted from eight AI papers; 2 stated, 1 partly stated, 0 not found | the papers named in the file |
| `data/reporting_differs.csv` | stated conditions that differ between people and model | the same papers |
| `data/secs_panels.csv` | gap and equivalence test for all 57 panels of two to six SECS chemists | scores in github.com/lamalab-org/secs |
| `data/chembench_gaps.csv` | gap between 32 model versions and 19 chemists, with the range over 36 settings | github.com/lamalab-org/chembench, commit 45f8bad, MIT licence |
| `data/chembench_variance.csv`, `data/chembench_summary.json` | variance components of the gap, and the values used in the paper | same source |
| `docs/PLAN_chembench.md` | analysis plan for ChemBench and one deviation | |
| `data/*_output.txt` | printed output of the scripts | |
| `search/` | search scripts and record counts | |
| `third_party/LLM-NMR/` | mixed-model output released by the NMR-Challenge study, unchanged | github.com/ATOMSLab/LLM-NMR, MIT licence |

**OPCW laboratories** are given as codes. The notes themselves name every laboratory. The paper also gives the four accuracies without the authors' institute; that line needs the names and is not reproduced here.

**UNODC results by laboratory** are not included, because the reports are under copyright. To rebuild them, download the seven summary reports from https://www.unodc.org/documents/scientific/ (`Summary_report_<round>_SM.pdf`; `_SM_final.pdf` for 2023-2, 2024-2 and 2025-1), convert each with `pdftotext -layout` to `data/src/ice/<round>.txt`, then run from `data/`:

```
python ../code/ice_extract2.py src/ice ice_all
python ../code/ice_isomers.py
python ../code/ice_rounds.py
python ../code/ice_status.py
cd ..
python code/rule_interactions.py > data/rule_output.txt
```

**ChemBench answers** are not copied here. The script reads them from the clone above. It scores people from the answers recorded by the application and marks numerical answers by one rule for people and models. No information on individuals is written out.

## Use of AI

Claude Opus 5.6 (Anthropic) was used to search, extract and write the code. The Methods of the paper describe this.

## Licence

Code: MIT (`LICENSE`). Data tables: CC BY 4.0.

## Versions

1.2.0 adds the rescoring of ChemBench and a new Fig. 4, and moves the former Fig. 5 to Supplementary Fig. 4. 1.1.0 adds the gaps between model and people, the combinations of scoring rules, three levels of the isomer rule and new figures. UNODC values and intervals now come from one bootstrap run. Versions 1.0.0 to 1.0.2 belong to an earlier form of the manuscript.
