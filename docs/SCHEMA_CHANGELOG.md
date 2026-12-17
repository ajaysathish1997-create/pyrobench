# PyroBench schema change log

## v1.0.0 — 27 September 2026 (frozen for batch extraction)

v1.0 consolidates everything decided across the ChatGPT, Claude, Antigravity, Codex and Kimi threads (Aug–Sep 2026). The table below lists each change from v0.9, the evidence that forced it, and where it now lives.

### Sources reconciled

| Source | What it contributed |
|---|---|
| ChatGPT "PyroBench Method, Data Extraction Schema & Antigravity Execution Protocol v0.9A" (10 Sep) | Field-level v0.9A schema: numeric-value object, REPORTED/DERIVED/MODELLED/NR/NA/UNCLEAR/CONFLICT, experiment splitting rules, study classes A1/A2/A5/A6, QC flag list, freeze criteria |
| PyroBench Master Research Protocol v0.9A (10 Sep, Desktop/Pyrobench) | Relational architecture (14 tables), non-negotiable rules, gates G0–G7 |
| Antigravity Gold Papers 1–3 + ChatGPT audits (Lin 2020, Piazza 2024, Huang 2022) | schema_prompt_issues logs, CHATGPT_AUDIT_CORRECTIONS, stress tests ST-01…ST-10 |
| ChatGPT "Lessons, Bottlenecks & Operating Playbook GP1–GP3" (11 Sep) | Evidence types, value classes, validator layers 1–7, failure taxonomy F1–F14, never-again rules |
| Claude Cowork Gold Paper (Bai 2022, 23 Sep) | parameter-study tags, paper_claims, sample-prep on methods, class_definitions, derived-closure logic |
| Codex implementation guide (11 Sep) | study-family grouping, basis/phase distinctions, rights register, grouped splits |
| Kimi Data Curation Protocol v1.0 (1 Sep) | jet-range question framing, GC-area caveat, eligibility criteria |

### Structural changes (v0.9 → v1.0)

| # | Change | Why (evidence) |
|---|---|---|
| 1 | `feedstocks` → **`materials`** with mandatory `material_role` (EXPERIMENTAL_FEEDSTOCK, CATALYST_PRECURSOR, MICROWAVE_SUSCEPTOR, …). Validator fails if a non-feedstock is linked as a feed component. | GP1: corncob (catalyst precursor) was counted as a third feedstock. |
| 2 | `product_yields` + `composition_results` + `characterization_results` → one **`observations`** table with `observation_class` and `subject_type` (EXPERIMENT / MATERIAL / CATALYST). Flat views are regenerated per class. | GP3 stored 170 observations twice across tables (failure F13 duplicate storage). One canonical table makes this impossible. |
| 3 | Shared **quantity block** on conditions, observations and derived metrics: `value_text_raw`, `value`, `value_min/max`, `qualifier`, `value_category`, `unit_raw`, `unit`, `value_state`, `determination`, uncertainty (`unc_type`, `unc_value`, `unc_unit`, `n_replicates`), derivation (`method`, `formula`, `inputs`), optional `value_std/unit_std`. | v0.9A numeric-value object, flattened for CSV; GP2 fabricated-uncertainty lesson; Muniyappan copper-strip classes need `value_category`. |
| 4 | **`value_state` vs `determination` split.** `value_state` = how PyroBench got the number (REPORTED, DERIVED, DIGITIZED_FROM_FIGURE, REPORTED_NON_DETECT, NR, NA, UNCLEAR, CONFLICT). `determination` = how the authors got it (MEASURED_DIRECT, AUTHOR_BY_DIFFERENCE, AUTHOR_CALCULATED, AUTHOR_NORMALIZED, NOMINAL_SETTING). | GP1 audit relabelled printed gas yields as DERIVED, which hid that the number *is* printed. Author-by-difference is now explicit and still drives NON_INDEPENDENT closure. **Migration:** v0.9 `value_state=DERIVED, derivation_method=BY_DIFFERENCE` on a printed value → v1.0 `value_state=REPORTED, determination=AUTHOR_BY_DIFFERENCE`. |
| 5 | **`quantity_kind`** + **`basis`** controlled vocabularies; `GC_AREA_PERCENT`, `GC_RELATIVE_CONTENT_UNSPECIFIED`, `ABSOLUTE_AREA_PER_MASS` can never be a PRODUCT_YIELD (validator FAIL). | Protocol rule "area% ≠ mass yield"; GP3 a.u./mg; Wang 2024 reports GC 'content %' without saying area or mass. |
| 6 | **`derived_metrics`** table for counterfactuals, synergy values and model outputs (`metric_type`, `computed_by`, parent experiments). Physical observations only in `observations`. | GP1 Table 4 'DF/LDPE Cal.' rows; GP3 synergy Eq. 2–3; Zou CCD model R². |
| 7 | **`source_conflicts`** table: statements[] with location + verbatim + value; conflicted observations carry `value_state=CONFLICT`, `value=null`. Optional `adjudication_hypothesis` kept separate. | Playbook §12; GP2/GP3 conflicts; batch-1 found 20 more. |
| 8 | **`figure_ledger`** with `digitization_status`: NOT_REQUIRED, PENDING_DIGITIZATION, LABELS_TRANSCRIBED, LABELS_PENDING_TRANSCRIPTION, DIGITIZED. Printed data labels inside figures are REPORTED values with `FIGURE_LABEL` evidence (not digitisation). | Playbook §11; Zou Fig. 4 and Wang Figs. 1/2/4/5/8 print their numbers. |
| 9 | **`paper_claims`** table for headline/narrative numbers whose run mapping is unclear. | Cowork Bai 2022 issue 2; Zou text values with no matching run. |
| 10 | **`class_definitions`** for paper-specific lumps (jet range, MAHs, PAHs, PO1–PO3). | Cowork Bai 2022 issue 6; Wang defines MAH/PAH by carbon number, not ring count. |
| 11 | **`experiment_catalysts`** now separates `ratio_definition` (CATALYST_TO_FEED, FEED_TO_CATALYST, CATALYST_TO_TOTAL_MIXTURE…), `ratio_value` (as printed), `ratio_basis` (MASS/…/UNCLEAR) and normalised `catalyst_to_feed_mass_ratio` (filled only when definition and mass basis are explicit). | GP3 'feedstock:catalyst 1:3' vs 'catalyst-to-mixture 1:3' conflict; Zou 'BC/feedstock ratio' with no stated basis. |
| 12 | **`experiments`** gains `series_tags`, `design_roles`, `nominal_group_id`, `physical_run_status` (DISTINCT_RUN / SHARED_CONDITION_ALIAS / REPLICATE_STATUS_UNKNOWN), `alias_of`, `reuse_cycle`, and classified `heating_mode`, `reactor_type`, `catalyst_contact`, `atmosphere` with `_raw` twins. | Cowork parameter_study tag; GP2 run topology; GP1 recycling series; CCD centre points in Zou. |
| 13 | **Process conditions in long format** (`process_conditions`: one row per parameter) with 30 parameter tokens, including separate setpoint / measured / catalyst-bed temperatures and separate hold / solid / vapour residence times. | v0.9A and Codex guide distinctions; lets unreported parameters carry an explicit NR row. |
| 14 | **`provenance`** is polymorphic (`target_table`, `target_id`, `target_field`) with evidence types TABLE_CELL, VERBATIM_TEXT, CAPTION, FIGURE_LABEL, FIGURE_DIGITIZED, DOCUMENT_FILE, DERIVED, PARAPHRASED_CONTEXT. Every record in every entity table needs ≥ 1 row. | GP1 v3.3.1 FK issues; GP2 false 'VERIFIED_EXACT' prose. |
| 15 | `materials`: `polymer_type`, `origin_type`, particle size raw + µm range + state (DERIVED_FROM_MESH). | GP3 ST-06 mesh conversion. |
| 16 | `package_meta`: schema/protocol version, extractor, disposition, human_review_status, change_log. | Protocol §9 immutable run log. |

### Validator (scripts/pb_validate.py)

Layers implemented: L1 JSON Schema; L2 primary keys, all foreign keys, provenance targets; L3 value-state rules, area%/semi-quantitative misuse, unit–kind compatibility, feed-fraction sums, catalytic/co-pyrolysis consistency, feed-role check, ratio-basis rules, duplicate condition signatures (declared replicates exempt); L4 source oracle — every VERBATIM_TEXT / CAPTION / TABLE_CELL snippet must be found in the PDF text layer (layout and reading-order text, whitespace/dash/ligature normalised), table-cell values must appear on the cited page; D mass-closure diagnostic (PASS/WARN/REVIEW, NON_INDEPENDENT when a phase is by difference, and an arithmetic check that a by-difference set sums to 100). Not yet automated: cross-artifact summary checks (L5), Gold regression fixtures (L6), foreign-string contamination scans (L7).

### What v1.0 does NOT claim

- The Gold set is still smaller than the 8–12 papers the v0.9A protocol asked for: GP1 and GP2 closed, GP3 (Huang 2022) was left FAIL-BLOCKED at v1.1 by the last ChatGPT audit (11 Sep), and the four batch-1 papers here are the first run on v1.0. v1.0 is frozen for extraction, and changes follow the control rule below.
- Change control: additive, backward-compatible fields/tokens → v1.x (e.g. v1.1). Renames, removals or meaning changes → v2.0 with a migration script and a re-run of every Gold/batch package.


## v1.0.1 — tooling and recommended-token errata (27 Sep 2026)

JSON Schema unchanged; packages keep `schema_version = 1.0.0`. Triggered by the batch-1 contradiction recheck (`registry/conflict_recheck_2026-09-27.csv`).

| # | Change | Why |
|---|---|---|
| 1 | Recommended property token `H_C_EFFECTIVE_RATIO` added. | Muniyappan 2023 Table 1 reports H/Ceff = (H − 2O − 3N − 2S)/C, which the first pass had stored as `H_C_ATOMIC_RATIO`. |
| 2 | Validator L3 `CONFLICT_UNLINKED` (FAIL): a CONFLICT value must be targeted by a `source_conflicts` row. | Makes rule 9 checkable. |
| 3 | Validator L4: page text also indexed with line-break hyphens kept and with all hyphens removed. | pdftotext's reading-order mode drops the hyphen of names split across lines ('ZrBZ-BPE11' → 'ZrBZBPE11'), which had forced a mis-transcribed quote. |
| 4 | Mass-closure diagnostic: status `CONFLICT_HELD` when a phase needed for closure is held as CONFLICT; sub-phases are no longer substituted. | After rule 9 was applied, Muniyappan E11 was being closed with the oil column instead of the liquid column (false 86.39 % warning). |
| 5 | Builder: `conflict(..., hold=[…], methods=[…])`, `hold_conflict()`, `resolve_flag()`; `flag()` returns the flag id. | Applies rule 9 in the same call that records the conflict; lets figure-geometry statements carry `FIGURE_DIGITIZED` + `DIGITIZER`/`MANUAL_READ`. |
| 6 | Protocol §2a added: a table saying how rule 9 applies to each situation (no rule changed). | The first pass nulled text-vs-label conflicts in Wang but kept text-vs-table conflicts in Muniyappan as REPORTED. |
