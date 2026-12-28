# Analysis plan: ChemBench answers by person and task
Written 28 December 2026, after a pilot on the same data and before the analysis below was run. The pilot results were known, so the analysis is exploratory.

Data. App record of human answers (lamalab-org/chembench, commit 45f8bad, MIT). People: the 19 with complete answers. Tasks: questions matched by text and answered by every person and every model. Models: all with item results, random baseline left out. Only anonymous ids are used.
Scoring of people. From the app record (chosen options against the key of the app), not from the converted reports.
Rules. (1) all correct; (2) F1 of chosen options; (3) correct minus wrong choices divided by the number of keys, floor 0. The pilot rule "any correct option" is dropped: choosing every option would always earn full credit.
Other settings. Unit: mean over questions or over eight topics. Tasks: all, tools allowed, tools not allowed. People: mean or best scorer. Grid 3 x 2 x 3 x 2 = 36.
Outcomes. (a) models whose order against people changes over the grid, and when one factor alone changes from the base setting; (b) variance components of the gap for people, tasks and residual, crossed random effects by ANOVA, model answers fixed; (c) 95% half-width for k people and n tasks, checked by resampling.
Sensitivity. Multiple-choice questions only; one version per model family.
Limits fixed in advance. General chemistry questions, not spectra. Transfer of the variances to spectral tasks is an assumption. ChemBench does not join the 12 papers (exclusion E1).

Deviation, 28 December 2026, after the results were known. The plan kept the marks of the source for numerical answers. A read-through found that the source marks people and models differently on them: for five questions with a key of zero or below, the application accepts nearly any answer from people and the repository accepts none from models. All numerical answers are now marked by one rule (within 1% of the key). 61 of 798 marks of people changed. No conclusion changed.
