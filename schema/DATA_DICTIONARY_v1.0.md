# PyroBench Data Dictionary — schema v1.0.0

_Generated from `scripts/build_schema.py`. Do not edit by hand._

**Unit of record:** one distinct experimental condition configuration = one `experiment_id`. Every number keeps its raw text, unit, basis and state; every record has provenance.

## Tables

- **papers** — Bibliographic identity — exactly one row per package.
- **source_files** — Every file used as evidence (main PDF, SI, data files).
- **materials** — Every material in the paper, with its ROLE (feedstock vs catalyst precursor vs susceptor…). Properties go to observations.
- **catalysts** — Catalysts / susceptors-with-catalytic-role as distinct entities (author label kept).
- **analytical_methods** — Analytical and gravimetric methods; settings only if stated.
- **experiments** — ONE distinct condition configuration = ONE experiment. Never collapse sweeps.
- **experiment_materials** — Which materials were fed in each experiment, and in what fraction.
- **experiment_catalysts** — Catalyst use per experiment, with explicit ratio semantics.
- **process_conditions** — Operating conditions in long format: one row per parameter per experiment.
- **observations** — Every measured number about a run, a material or a catalyst. One canonical table — never duplicate a value elsewhere.
- **derived_metrics** — Counterfactuals, synergy values, model predictions — kept apart from physical observations.
- **class_definitions** — Paper-specific definitions of lumped classes (jet range, MAHs, 'hydrocarbons').
- **source_conflicts** — Contradictions inside the source, preserved neutrally.
- **figure_ledger** — Every figure/panel that carries data, digitised or not.
- **paper_claims** — Headline claims (abstract/conclusion numbers) whose condition mapping must be checked.
- **provenance** — Where each record/field came from. Every record in every table needs ≥1 row.
- **qc_flags** — Warnings and failures; never deletes data.

## package_meta

| field | type | req | vocabulary | description |
|---|---|---|---|---|
| schema_version | string | Y |  | Must equal the schema file version. |
| protocol_version | string | Y |  | e.g. 'PyroBench Master Protocol v1.0'. |
| paper_id | string | Y |  |  |
| extractor | string | Y |  | Agent/model/person that produced the package. |
| extraction_date | string | Y |  | ISO date. |
| disposition | string | Y | disposition |  |
| human_review_status | string | Y | human_review_status |  |
| change_log | array |  |  | [{date, change}] |
| notes | string|null |  |  |  |

## papers

Bibliographic identity — exactly one row per package.

Primary key: `paper_id`

| field | type | req | vocabulary | description |
|---|---|---|---|---|
| paper_id | string | Y |  | Stable ID: FIRSTAUTHORSURNAME + YEAR + '_' + DOI suffix token, e.g. ZOU2022_133971. |
| matrix_id | string|null |  |  | Row ID in PyroBench_Literature_Matrix.xlsx (e.g. P0148). |
| doi | string | Y |  | Lower-case DOI without https://doi.org/. |
| title | string | Y |  | Exact article title. |
| authors | array | Y | string | Author names in source order. |
| year | integer | Y |  | Publication year (volume year). |
| journal | string | Y |  | Journal name. |
| volume | string|null |  |  |  |
| issue | string|null |  |  |  |
| article_number_or_pages | string|null |  |  |  |
| publisher | string|null |  |  |  |
| study_class | string | Y | study_class | Screening class. |
| slice_tags | array | Y | slice_tag | Slice membership tags. |
| si_status | string | Y | si_status | Supplementary-information status. |
| is_review | boolean | Y |  | True if the article is a review (reviews are not extracted as experiments). |
| notes | string|null |  |  |  |

## source_files

Every file used as evidence (main PDF, SI, data files).

Primary key: `source_file_id`

| field | type | req | vocabulary | description |
|---|---|---|---|---|
| source_file_id | string | Y |  | e.g. SF_MAIN, SF_SI1. |
| paper_id | string | Y |  | FK papers. |
| file_role | string | Y | file_role |  |
| file_name | string | Y |  | File name on disk. |
| device_path | string|null |  |  | Absolute path on the curator's PC. |
| sha256 | string | Y |  | SHA-256 of the file. |
| size_bytes | integer|null |  |  |  |
| page_count | integer|null |  |  |  |
| identity_verified | boolean | Y |  | Title/DOI/authors on page 1 checked against papers row. |
| identity_check_note | string|null |  |  |  |

## materials

Every material in the paper, with its ROLE (feedstock vs catalyst precursor vs susceptor…). Properties go to observations.

Primary key: `material_id`

| field | type | req | vocabulary | description |
|---|---|---|---|---|
| material_id | string | Y |  | e.g. M_BAMBOO, M_PE. |
| paper_id | string | Y |  | FK papers. |
| material_role | string | Y | material_role |  |
| name_raw | string | Y |  | Name exactly as the authors use it. |
| material_class | string | Y | material_class |  |
| polymer_type | string | Y | polymer_type | Polymer identity; NA for non-plastics. |
| species_or_grade_raw | string|null |  |  | Species, cultivar, polymer grade, as stated. |
| origin_type | string | Y | origin_type |  |
| supplier_raw | string|null |  |  | Supplier/origin location as stated (NR if absent). |
| product_code_raw | string|null |  |  |  |
| particle_size_raw | string|null |  |  | As printed (e.g. '180–200 mesh', '<1 mm'). |
| particle_size_min_um | number|null |  |  |  |
| particle_size_max_um | number|null |  |  |  |
| particle_size_state | string | Y | particle_size_state |  |
| pretreatment_raw | string|null |  |  | Drying, washing, grinding, as stated. |
| notes | string|null |  |  |  |

## catalysts

Catalysts / susceptors-with-catalytic-role as distinct entities (author label kept).

Primary key: `catalyst_id`

| field | type | req | vocabulary | description |
|---|---|---|---|---|
| catalyst_id | string | Y |  | e.g. C_HZSM5_P, C_BC_FE. |
| paper_id | string | Y |  | FK papers. |
| label_raw | string | Y |  | Author label exactly (e.g. '10Fe/AC'). |
| catalyst_family | string | Y | catalyst_family |  |
| framework_or_support_raw | string|null |  |  |  |
| active_components_raw | array|null |  | string | Metals/oxides as stated. |
| si_al_ratio_raw | string|null |  |  |  |
| origin_type | string | Y | origin_type |  |
| supplier_raw | string|null |  |  |  |
| preparation_raw | string|null |  |  | Source-bounded preparation summary; unstated steps stay out. |
| precursor_material_ids | array|null |  | string | FK materials with role CATALYST_PRECURSOR/SUPPORT/REAGENT. |
| catalyst_state | string | Y | catalyst_state |  |
| functions | array | Y | catalyst_function |  |
| notes | string|null |  |  |  |

## analytical_methods

Analytical and gravimetric methods; settings only if stated.

Primary key: `method_id`

| field | type | req | vocabulary | description |
|---|---|---|---|---|
| method_id | string | Y |  | e.g. AM_GCMS. |
| paper_id | string | Y |  | FK papers. |
| technique | string | Y | technique |  |
| technique_raw | string | Y |  | As named in the paper. |
| instrument_raw | string|null |  |  | Make/model as stated, else NR. |
| target_phase | string|null |  | sample_phase | Main sample phase analysed. |
| sample_prep_raw | string|null |  |  | e.g. 'diluted in dichloromethane'. |
| quantification | string | Y | quantification |  |
| quantification_raw | string|null |  |  |  |
| settings_raw | string|null |  |  | Column, programme, carrier gas… only as stated. |
| standard_raw | string|null |  |  | ASTM/ISO standard cited. |
| notes | string|null |  |  |  |

## experiments

ONE distinct condition configuration = ONE experiment. Never collapse sweeps.

Primary key: `experiment_id`

| field | type | req | vocabulary | description |
|---|---|---|---|---|
| experiment_id | string | Y |  | paper_id + '-E' + 3 digits (+ optional letter), e.g. ZOU2022_133971-E004. |
| paper_id | string | Y |  | FK papers. |
| label_raw | string|null |  |  | Authors' run/sample label (e.g. 'B5P5-BC'). |
| experiment_type | string | Y | experiment_type |  |
| heating_mode | string | Y | heating_mode |  |
| heating_mode_raw | string|null |  |  |  |
| pyrolysis_mode | string | Y | pyrolysis_mode |  |
| reactor_type | string | Y | reactor_type |  |
| reactor_type_raw | string|null |  |  | Reactor description as stated. |
| reactor_scale | string | Y | reactor_scale |  |
| feed_mode | string | Y | feed_mode |  |
| is_copyrolysis | boolean | Y |  | ≥2 feedstock components intentionally co-fed. |
| is_catalytic | boolean | Y |  |  |
| catalyst_contact | string | Y | catalyst_contact |  |
| atmosphere | string | Y | atmosphere |  |
| atmosphere_raw | string|null |  |  |  |
| series_tags | array |  | string | Sweeps this run belongs to (e.g. TEMPERATURE_SWEEP, BLEND_RATIO_SWEEP, CATALYST_TYPE_SWEEP). |
| design_roles | array |  | design_role |  |
| nominal_group_id | string|null |  |  | Groups physical runs that share a nominal condition (e.g. multi-rate TGA). |
| physical_run_status | string | Y | physical_run_status |  |
| alias_of | string|null |  |  | experiment_id this configuration aliases (SHARED_CONDITION_ALIAS). |
| replicate_reporting | string | Y | replicate_reporting |  |
| n_replicates | integer|null |  |  |  |
| reuse_cycle | integer|null |  |  | 0 = fresh catalyst; 1,2… = reuse cycles. |
| notes | string|null |  |  |  |

## experiment_materials

Which materials were fed in each experiment, and in what fraction.

Primary key: `link_id`

| field | type | req | vocabulary | description |
|---|---|---|---|---|
| link_id | string | Y |  |  |
| experiment_id | string | Y |  | FK experiments. |
| material_id | string | Y |  | FK materials. |
| link_role | string | Y | link_role |  |
| ratio_raw_text | string|null |  |  | Ratio exactly as printed (e.g. 'B:P = 1:1', '75:25'). |
| fraction | number|null | Y |  | Component fraction of the FEED (0–1), excluding catalyst. |
| fraction_basis | string | Y | fraction_basis |  |
| fraction_state | string | Y | fraction_state |  |
| blend_group | string|null |  |  | For nested blends: name of the sub-blend this component sits in. |
| fraction_within_group | number|null |  |  | Fraction inside blend_group (0–1). |
| notes | string|null |  |  |  |

## experiment_catalysts

Catalyst use per experiment, with explicit ratio semantics.

Primary key: `link_id`

| field | type | req | vocabulary | description |
|---|---|---|---|---|
| link_id | string | Y |  |  |
| experiment_id | string | Y |  | FK experiments. |
| catalyst_id | string | Y |  | FK catalysts. |
| placement | string | Y | placement |  |
| loading_raw_text | string|null |  |  | Loading exactly as printed. |
| ratio_definition | string | Y | ratio_definition | What the printed ratio compares. |
| ratio_value | number|null | Y |  | Ratio number in the direction of ratio_definition, as reported (e.g. 4 for 'BC/feedstock = 4'; 0.3333 for FEED_TO_CATALYST 'feed:cat = 1:3'). |
| ratio_basis | string | Y | fraction_basis | Mass/molar/volume basis of the ratio; UNCLEAR if not stated. |
| ratio_state | string | Y | ratio_state |  |
| catalyst_to_feed_mass_ratio | number|null | Y |  | Normalised catalyst mass / feed mass. Filled ONLY when definition and mass basis are both explicit (or derived from reported masses). |
| bed_order | integer|null |  |  | 1 = first bed the vapours meet. |
| reuse_cycle | integer|null |  |  |  |
| notes | string|null |  |  |  |

## process_conditions

Operating conditions in long format: one row per parameter per experiment.

Primary key: `condition_id`

| field | type | req | vocabulary | description |
|---|---|---|---|---|
| condition_id | string | Y |  |  |
| experiment_id | string | Y |  | FK experiments. |
| parameter | string | Y | condition_parameter |  |
| parameter_raw | string|null |  |  | Parameter name as the authors wrote it. |
| value_text_raw | string|null | Y |  | Number exactly as printed (e.g. '44.67 ± 0.67', '1.26×10^8', '<0.1', '–'). Null only for NR/NA. |
| value | number|null | Y |  | Numeric value as reported (not converted). Null for NR/NA/UNCLEAR/non-detect or pure ranges. |
| value_min | number|null |  |  | Lower bound when a range is reported. |
| value_max | number|null |  |  | Upper bound when a range is reported. |
| value_category | string|null |  |  | Categorical result when the finding is a class, not a number (e.g. copper-strip corrosion '1A', isotherm 'type IV'). |
| qualifier | string |  | qualifier | Comparison qualifier; default EQ. |
| unit_raw | string|null | Y |  | Unit exactly as printed. |
| unit | string|null | Y | unit | Normalised unit token. |
| value_state | string | Y | value_state | How PyroBench obtained this number. |
| determination | string |  | determination | How the AUTHORS obtained it (measured, by difference…). |
| unc_type | string|null |  | uncertainty_type | Uncertainty statistic. |
| unc_value | number|null |  |  | Uncertainty magnitude (same unit unless unc_unit given). |
| unc_unit | string|null |  | unit | Uncertainty unit if different. |
| n_replicates | integer|null |  |  | Number of replicates behind the value, if reported. |
| derivation_method | string|null |  | derivation_method | Required when value_state = DERIVED. |
| derivation_formula | string|null |  |  | Formula / rule in words or symbols. |
| derivation_inputs | array|null |  | string | IDs of the records used as inputs. |
| value_std | number|null |  |  | Optional standardised value (never replaces value). |
| unit_std | string|null |  | unit | Unit of value_std. |
| notes | string|null |  |  |  |

## observations

Every measured number about a run, a material or a catalyst. One canonical table — never duplicate a value elsewhere.

Primary key: `observation_id`

| field | type | req | vocabulary | description |
|---|---|---|---|---|
| observation_id | string | Y |  |  |
| paper_id | string | Y |  | FK papers. |
| subject_type | string | Y | subject_type |  |
| subject_id | string | Y |  | FK experiments / materials / catalysts. |
| observation_class | string | Y | observation_class |  |
| sample_phase | string | Y | sample_phase |  |
| property | string | Y |  | Controlled token (YIELD, CONTENT, HHV, ULTIMATE_C…); new tokens allowed but flagged. |
| property_raw | string | Y |  | Row/column/axis label as printed. |
| analyte_level | string | Y | analyte_level |  |
| analyte_raw | string|null |  |  | Compound/class name as printed. |
| analyte | string|null |  |  | Normalised analyte (H2, CO, benzene, MAHs, C8-C16…). |
| class_definition_id | string|null |  |  | FK class_definitions when analyte is a paper-defined lump. |
| quantity_kind | string | Y | quantity_kind |  |
| basis | string | Y | basis |  |
| basis_raw | string|null |  |  | Basis wording as printed. |
| value_text_raw | string|null | Y |  | Number exactly as printed (e.g. '44.67 ± 0.67', '1.26×10^8', '<0.1', '–'). Null only for NR/NA. |
| value | number|null | Y |  | Numeric value as reported (not converted). Null for NR/NA/UNCLEAR/non-detect or pure ranges. |
| value_min | number|null |  |  | Lower bound when a range is reported. |
| value_max | number|null |  |  | Upper bound when a range is reported. |
| value_category | string|null |  |  | Categorical result when the finding is a class, not a number (e.g. copper-strip corrosion '1A', isotherm 'type IV'). |
| qualifier | string |  | qualifier | Comparison qualifier; default EQ. |
| unit_raw | string|null | Y |  | Unit exactly as printed. |
| unit | string|null | Y | unit | Normalised unit token. |
| value_state | string | Y | value_state | How PyroBench obtained this number. |
| determination | string |  | determination | How the AUTHORS obtained it (measured, by difference…). |
| unc_type | string|null |  | uncertainty_type | Uncertainty statistic. |
| unc_value | number|null |  |  | Uncertainty magnitude (same unit unless unc_unit given). |
| unc_unit | string|null |  | unit | Uncertainty unit if different. |
| n_replicates | integer|null |  |  | Number of replicates behind the value, if reported. |
| derivation_method | string|null |  | derivation_method | Required when value_state = DERIVED. |
| derivation_formula | string|null |  |  | Formula / rule in words or symbols. |
| derivation_inputs | array|null |  | string | IDs of the records used as inputs. |
| value_std | number|null |  |  | Optional standardised value (never replaces value). |
| unit_std | string|null |  | unit | Unit of value_std. |
| method_id | string|null |  |  | FK analytical_methods. |
| qualifiers | array|null |  | qualifier_obj | Extra context: [{name, value, unit}] e.g. conversion alpha, time on stream, TGA heating rate. |
| observation_role | string | Y | observation_role | Physical observations only; counterfactuals/models go to derived_metrics. |
| notes | string|null |  |  |  |

## derived_metrics

Counterfactuals, synergy values, model predictions — kept apart from physical observations.

Primary key: `metric_id`

| field | type | req | vocabulary | description |
|---|---|---|---|---|
| metric_id | string | Y |  |  |
| paper_id | string | Y |  | FK papers. |
| metric_type | string | Y | metric_type |  |
| computed_by | string | Y | computed_by |  |
| target_experiment_id | string|null |  |  | Blend run the metric refers to. |
| parent_experiment_ids | array|null |  | string | Pure-feed runs used for expectations. |
| target_property | string | Y |  | e.g. 'YIELD:LIQUID_TOTAL', 'CONTENT:OIL_ORGANIC:AROMATICS'. |
| formula_raw | string|null |  |  | Formula as printed (typos preserved). |
| value_text_raw | string|null | Y |  | Number exactly as printed (e.g. '44.67 ± 0.67', '1.26×10^8', '<0.1', '–'). Null only for NR/NA. |
| value | number|null | Y |  | Numeric value as reported (not converted). Null for NR/NA/UNCLEAR/non-detect or pure ranges. |
| value_min | number|null |  |  | Lower bound when a range is reported. |
| value_max | number|null |  |  | Upper bound when a range is reported. |
| value_category | string|null |  |  | Categorical result when the finding is a class, not a number (e.g. copper-strip corrosion '1A', isotherm 'type IV'). |
| qualifier | string |  | qualifier | Comparison qualifier; default EQ. |
| unit_raw | string|null | Y |  | Unit exactly as printed. |
| unit | string|null | Y | unit | Normalised unit token. |
| value_state | string | Y | value_state | How PyroBench obtained this number. |
| determination | string |  | determination | How the AUTHORS obtained it (measured, by difference…). |
| unc_type | string|null |  | uncertainty_type | Uncertainty statistic. |
| unc_value | number|null |  |  | Uncertainty magnitude (same unit unless unc_unit given). |
| unc_unit | string|null |  | unit | Uncertainty unit if different. |
| n_replicates | integer|null |  |  | Number of replicates behind the value, if reported. |
| derivation_method | string|null |  | derivation_method | Required when value_state = DERIVED. |
| derivation_formula | string|null |  |  | Formula / rule in words or symbols. |
| derivation_inputs | array|null |  | string | IDs of the records used as inputs. |
| value_std | number|null |  |  | Optional standardised value (never replaces value). |
| unit_std | string|null |  | unit | Unit of value_std. |
| notes | string|null |  |  |  |

## class_definitions

Paper-specific definitions of lumped classes (jet range, MAHs, 'hydrocarbons').

Primary key: `class_definition_id`

| field | type | req | vocabulary | description |
|---|---|---|---|---|
| class_definition_id | string | Y |  |  |
| paper_id | string | Y |  | FK papers. |
| label_raw | string | Y |  |  |
| definition_raw | string | Y |  | Definition as stated; 'NR' if the paper never defines it. |
| normalized_label | string|null |  |  | e.g. JET_RANGE_C8_C16, MAH, PAH, PHENOLICS. |
| notes | string|null |  |  |  |

## source_conflicts

Contradictions inside the source, preserved neutrally.

Primary key: `conflict_id`

| field | type | req | vocabulary | description |
|---|---|---|---|---|
| conflict_id | string | Y |  |  |
| paper_id | string | Y |  | FK papers. |
| conflict_type | string | Y | conflict_type |  |
| target_table | string|null |  | target_table |  |
| target_ids | array|null |  | string |  |
| target_property | string | Y |  |  |
| statements | array | Y | statement_obj | [{location, verbatim, value_text}] — one per source statement. |
| status | string | Y | conflict_status |  |
| adjudication_hypothesis | string|null |  |  | Optional, clearly separate from raw evidence. |
| notes | string|null |  |  |  |

## figure_ledger

Every figure/panel that carries data, digitised or not.

Primary key: `figure_entry_id`

| field | type | req | vocabulary | description |
|---|---|---|---|---|
| figure_entry_id | string | Y |  |  |
| paper_id | string | Y |  | FK papers. |
| figure_label | string | Y |  | e.g. 'Fig. 3a'. |
| content_raw | string | Y |  | What is plotted (axes, series). |
| is_quantitative | boolean | Y |  |  |
| data_in_text_or_table | string | Y | data_in_text_or_table |  |
| digitization_status | string | Y | digitization_status |  |
| related_experiment_ids | array|null |  | string |  |
| notes | string|null |  |  |  |

## paper_claims

Headline claims (abstract/conclusion numbers) whose condition mapping must be checked.

Primary key: `claim_id`

| field | type | req | vocabulary | description |
|---|---|---|---|---|
| claim_id | string | Y |  |  |
| paper_id | string | Y |  | FK papers. |
| claim_raw | string | Y |  | Claim wording (short). |
| location | string | Y |  |  |
| status | string | Y | claim_status |  |
| observation_ids | array|null |  | string |  |
| notes | string|null |  |  |  |

## provenance

Where each record/field came from. Every record in every table needs ≥1 row.

Primary key: `provenance_id`

| field | type | req | vocabulary | description |
|---|---|---|---|---|
| provenance_id | string | Y |  |  |
| target_table | string | Y | target_table |  |
| target_id | string | Y |  | PK of the target record. |
| target_field | string | Y |  | '*' for the whole record, or a field name. |
| source_file_id | string | Y |  | FK source_files. |
| page | integer|null | Y |  | PDF page number (1-based, physical page of the file). |
| section_raw | string|null |  |  | Section heading/number as printed. |
| locator | string|null |  |  | 'Table 2', 'Fig. 5b', 'Eq. 3'. |
| row_label | string|null |  |  |  |
| column_label | string|null |  |  |  |
| evidence_type | string | Y | evidence_type |  |
| verbatim_text | string|null |  |  | Exact source text (≤ 300 chars). Required for VERBATIM_TEXT/CAPTION/TABLE_CELL. Internal use only — not redistributed. |
| extraction_method | string | Y | extraction_method |  |
| notes | string|null |  |  |  |

## qc_flags

Warnings and failures; never deletes data.

Primary key: `flag_id`

| field | type | req | vocabulary | description |
|---|---|---|---|---|
| flag_id | string | Y |  |  |
| target_table | string | Y |  | Table name or 'package'. |
| target_id | string | Y |  |  |
| flag_code | string | Y |  | e.g. QC_BASIS_UNKNOWN, QC_SI_NOT_ACQUIRED, QC_FIGURE_ONLY_DATA. |
| severity | string | Y | severity |  |
| message | string | Y |  |  |
| raised_by | string | Y | raised_by |  |
| status | string | Y | flag_status |  |
| resolution | string|null |  |  |  |

## Controlled vocabularies

### value_state

- `REPORTED` — Number printed in the source (table cell, text, caption).
- `DERIVED` — Computed by PyroBench from reported values; needs derivation_method + inputs.
- `DIGITIZED_FROM_FIGURE` — Read from plot geometry in a separately authorised digitisation step.
- `REPORTED_NON_DETECT` — Source prints a dash / n.d. / 'not detected' instead of a number.
- `NR` — Not reported in main paper or SI.
- `NA` — Not applicable to this experiment type.
- `UNCLEAR` — Mentioned but not extractable unambiguously (e.g. basis or run mapping unknown).
- `CONFLICT` — Two source locations disagree; see source_conflicts.

### determination

- `MEASURED_DIRECT` — Authors measured the quantity directly (weighed, analysed).
- `AUTHOR_BY_DIFFERENCE` — Authors obtained it as 100 minus other fractions (typical for gas yield, O by difference).
- `AUTHOR_CALCULATED` — Authors calculated it from other measurements (not by difference).
- `AUTHOR_NORMALIZED` — Authors normalised a set of values (e.g. gas composition to 100 %).
- `NOMINAL_SETTING` — Programmed/set value of an operating parameter (setpoint, nominal power).
- `NR` — How the value was obtained is not stated.

### qualifier

- `EQ` — =
- `LT` — <
- `LE` — <=
- `GT` — >
- `GE` — >=
- `APPROX` — about / ~
- `RANGE` — value_min..value_max

### uncertainty_type

- `SD` — standard deviation
- `SE` — standard error
- `CI95` — 95 % confidence interval half-width
- `RANGE` — min-max of replicates
- `PLUS_MINUS_UNSPECIFIED` — ± printed without stating statistic
- `RELATIVE_PCT` — relative uncertainty in %
- `NR` — not reported
- `NA` — not applicable

### derivation_method

- `RATIO_TO_FRACTION` — blend ratio text (e.g. 1:3) converted to component fraction
- `UNIT_CONVERSION` — deterministic unit conversion
- `MESH_TO_MICRON` — sieve mesh converted to particle size
- `SUM_OF_REPORTED` — sum of reported sub-values
- `DIFFERENCE_OF_REPORTED` — difference of reported values
- `PRODUCT_OF_REPORTED` — product of reported values (e.g. mass = ratio × sample mass)
- `WEIGHTED_ADDITIVE` — mass-weighted additive expectation from pure-feed runs
- `OTHER` — explain in derivation_formula

### study_class

- `A1_REACTOR` — reactor-scale runs with collected product yields
- `A2_ANALYTICAL` — TGA, Py-GC/MS, TGA-FTIR/MS analytical experiments
- `A5_EXPERIMENT_PLUS_MODEL` — experiments plus modelling/optimisation (RSM, ML, kinetics fitting)
- `A6_OTHER_EXPERIMENTAL` — other experimental pyrolysis

### slice_tag

- `COPYROLYSIS_BIOMASS_PLASTIC`
- `COPYROLYSIS_OTHER`
- `BIOMASS_ONLY`
- `PLASTIC_ONLY`
- `CATALYTIC`
- `NON_CATALYTIC`
- `MICROWAVE`
- `CONVENTIONAL_HEATING`
- `H2_SYNGAS`
- `JET_RANGE`
- `AROMATICS`
- `KINETICS_TGA`
- `PY_GCMS`

### si_status

- `ACQUIRED` — SI file(s) on disk and read
- `REFERENCED_NOT_ACQUIRED` — paper cites SI/appendix but file not on disk
- `NOT_REFERENCED` — no SI mentioned in the article
- `UNKNOWN` — not yet checked

### file_role

- `MAIN_ARTICLE`
- `SUPPLEMENTARY`
- `DATA_FILE`
- `ERRATUM`
- `OTHER`

### material_role

- `EXPERIMENTAL_FEEDSTOCK` — fed to the pyrolysis reactor as reactant
- `CATALYST_PRECURSOR` — raw material used only to make a catalyst (e.g. corncob for activated carbon)
- `CATALYST_SUPPORT` — support material bought/used for catalyst synthesis
- `SYNTHESIS_REAGENT` — chemicals used in catalyst/sample preparation
- `MICROWAVE_SUSCEPTOR` — microwave absorber mixed with feed (SiC, graphite, char) when not acting as catalyst
- `SOLVENT` — extraction/analysis solvent
- `ADDITIVE` — other additive
- `REFERENCE_STANDARD` — calibration standard

### material_class

- `BIOMASS_WOODY`
- `BIOMASS_HERBACEOUS_AGRI_RESIDUE` — straws, stalks, husks, shells, bagasse, bamboo
- `BIOMASS_OILSEED_CAKE` — de-oiled cakes, seed residues
- `BIOMASS_MODEL_COMPOUND` — cellulose, xylan/hemicellulose, lignin
- `BIOMASS_ALGAE`
- `BIOMASS_FOOD_WASTE`
- `BIOMASS_MANURE_SLUDGE`
- `BIOMASS_OTHER`
- `PLASTIC` — polymer identity in polymer_type
- `TYRE_RUBBER`
- `E_WASTE_PLASTIC` — WEEE plastics (mixed engineering polymers)
- `MSW_MIXED`
- `COAL_PETCOKE`
- `BIOCHAR_OR_CARBON`
- `INORGANIC` — SiC, oxides, salts
- `CHEMICAL_REAGENT`
- `OTHER`

### polymer_type

- `LDPE`
- `HDPE`
- `LLDPE`
- `PE_UNSPECIFIED`
- `PP`
- `PS`
- `PET`
- `PVC`
- `ABS`
- `PC`
- `PMMA`
- `PA`
- `PU`
- `EPS`
- `MIXED`
- `OTHER`
- `NA` — not a plastic

### origin_type

- `VIRGIN_POLYMER`
- `POST_CONSUMER_WASTE`
- `INDUSTRIAL_WASTE`
- `AGRI_FORESTRY_RESIDUE`
- `COMMERCIAL_REAGENT`
- `SYNTHESIZED`
- `WASTE_DERIVED`
- `COMMERCIAL`
- `NR`

### particle_size_state

- `REPORTED`
- `DERIVED_FROM_MESH`
- `NR`
- `NA`

### catalyst_family

- `ZEOLITE`
- `METAL_MODIFIED_ZEOLITE`
- `MESOPOROUS_SILICA`
- `METAL_OXIDE`
- `SUPPORTED_METAL`
- `ACTIVATED_CARBON`
- `BIOCHAR_BASED`
- `CARBON_METAL_COMPOSITE`
- `CLAY_MINERAL`
- `ALKALI_ALKALINE_EARTH`
- `WASTE_DERIVED_INORGANIC` — e.g. spent toner, red mud, fly ash
- `MOF_DERIVED`
- `OTHER`
- `NONE`

### catalyst_state

- `FRESH`
- `SPENT`
- `REGENERATED`
- `NR`

### catalyst_function

- `CATALYST`
- `MICROWAVE_SUSCEPTOR`
- `ADSORBENT`
- `HEAT_CARRIER`

### technique

- `GC_MS`
- `GC_FID`
- `GC_TCD`
- `MICRO_GC`
- `PY_GC_MS`
- `TGA`
- `TGA_FTIR`
- `TGA_MS`
- `ELEMENTAL_ANALYSIS`
- `PROXIMATE_ANALYSIS`
- `CALORIMETRY`
- `KARL_FISCHER`
- `COMPONENT_ANALYSIS` — fibre/lignocellulose analysis
- `N2_PHYSISORPTION`
- `NH3_TPD`
- `XRD`
- `XPS`
- `FTIR`
- `RAMAN`
- `SEM_EDS`
- `TEM`
- `ICP`
- `NMR`
- `SIMDIST_GC`
- `DENSITY_VISCOSITY`
- `GRAVIMETRIC` — mass-based product yield determination
- `OTHER`

### quantification

- `AREA_PERCENT_RELATIVE` — peak area % of total identified area (semi-quantitative)
- `ABSOLUTE_AREA_PER_MASS` — absolute peak area per sample mass (a.u./mg)
- `EXTERNAL_STANDARD`
- `INTERNAL_STANDARD`
- `CALIBRATED_GAS_STANDARD`
- `GRAVIMETRIC`
- `INSTRUMENT_DIRECT` — direct instrument readout (EA, BET, calorimeter)
- `NR`

### experiment_type

- `REACTOR`
- `TGA`
- `TGA_COUPLED` — TGA-FTIR / TGA-MS
- `PY_GCMS`
- `OTHER_ANALYTICAL`

### heating_mode

- `CONVENTIONAL_ELECTRIC`
- `MICROWAVE`
- `INDUCTION`
- `INFRARED`
- `SOLAR`
- `PLASMA`
- `OTHER`
- `NR`

### pyrolysis_mode

- `SLOW`
- `INTERMEDIATE`
- `FAST`
- `FLASH`
- `ANALYTICAL`
- `NR`

### reactor_type

- `FIXED_BED`
- `FLUIDIZED_BED`
- `AUGER_SCREW`
- `ROTARY_KILN`
- `BATCH_VESSEL`
- `SEMI_BATCH`
- `TUBULAR`
- `DROP_TUBE`
- `PYROPROBE`
- `TGA`
- `TWO_STAGE` — pyrolysis stage + separate catalytic stage
- `OTHER`
- `NR`

### reactor_scale

- `MICRO_ANALYTICAL` — < 1 g
- `LAB` — ~1-500 g batch
- `BENCH`
- `PILOT`
- `NR`

### feed_mode

- `BATCH`
- `SEMI_CONTINUOUS`
- `CONTINUOUS`
- `NR`

### catalyst_contact

- `IN_SITU` — catalyst mixed with feed
- `EX_SITU` — catalyst in separate bed/reactor
- `IN_SITU_AND_EX_SITU`
- `NONE`
- `NR`

### atmosphere

- `N2`
- `AR`
- `HE`
- `VACUUM`
- `CO2`
- `STEAM`
- `H2`
- `AIR_LIMITED`
- `SELF_GENERATED`
- `NR`

### physical_run_status

- `DISTINCT_RUN` — a physical run distinct from every other experiment in the package
- `SHARED_CONDITION_ALIAS` — same condition set as another experiment (e.g. centre point reused by several sweeps); points to alias_of
- `REPLICATE_STATUS_UNKNOWN` — cannot tell from the source whether this is its own run

### replicate_reporting

- `INDIVIDUAL`
- `MEAN_SD`
- `MEAN_SE`
- `MEAN_ONLY`
- `RANGE`
- `UNSPECIFIED`
- `NR`

### design_role

- `SINGLE_FEED_CONTROL`
- `BLEND`
- `NON_CATALYTIC_CONTROL`
- `CATALYTIC`
- `BLANK`
- `OPTIMUM_CONFIRMATION`
- `CATALYST_REUSE`
- `PARAMETER_SWEEP_POINT`

### link_role

- `FEED_COMPONENT`
- `SUSCEPTOR`
- `ADDITIVE`

### fraction_basis

- `MASS`
- `MOLAR`
- `VOLUME`
- `UNCLEAR`
- `NA`

### fraction_state

- `REPORTED`
- `DERIVED`
- `UNCLEAR`
- `NR`

### placement

- `IN_SITU_MIXED`
- `EX_SITU_SEPARATE_BED`
- `EX_SITU_SEPARATE_REACTOR`
- `LAYERED`
- `NR`

### ratio_definition

- `CATALYST_TO_FEED` — catalyst amount / feedstock amount
- `FEED_TO_CATALYST` — feedstock amount / catalyst amount (ratio_value stored in this direction)
- `CATALYST_TO_TOTAL_MIXTURE` — catalyst / (feed + catalyst)
- `CATALYST_WT_PCT_OF_FEED`
- `CATALYST_MASS_ONLY` — only absolute catalyst mass given
- `SOURCE_CONFLICT`
- `UNCLEAR`
- `NR`

### ratio_state

- `REPORTED`
- `DERIVED`
- `UNCLEAR`
- `CONFLICT`
- `NR`
- `NA`

### condition_parameter

- `TEMPERATURE_SETPOINT` — nominal/programmed pyrolysis temperature
- `TEMPERATURE_MEASURED_SAMPLE` — measured bed/sample temperature (thermocouple, IR)
- `TEMPERATURE_CATALYST_BED`
- `TEMPERATURE_FINAL_TGA`
- `TEMPERATURE_INITIAL_TGA`
- `HEATING_RATE`
- `HOLD_TIME` — isothermal hold at final temperature
- `REACTION_TIME_UNSPECIFIED` — time stated without saying which time it is
- `SOLID_RESIDENCE_TIME`
- `VAPOR_RESIDENCE_TIME`
- `PRESSURE`
- `CARRIER_GAS_FLOW`
- `PURGE_TIME`
- `SAMPLE_MASS_FEED` — mass of feedstock charged
- `SAMPLE_MASS_TOTAL_LOADED` — feed + catalyst (+susceptor) loaded
- `CATALYST_MASS`
- `SUSCEPTOR_MASS`
- `FEED_RATE`
- `MICROWAVE_POWER`
- `MICROWAVE_FREQUENCY`
- `SPECIFIC_ENERGY_INPUT`
- `CONDENSER_TEMPERATURE`
- `TIME_ON_STREAM`
- `WHSV`
- `STEAM_TO_FEED_RATIO`
- `OTHER` — explain in parameter_raw

### subject_type

- `EXPERIMENT`
- `MATERIAL`
- `CATALYST`

### observation_class

- `PRODUCT_YIELD` — amount of a product per amount of feed (mass yield, specific gas yield)
- `PRODUCT_COMPOSITION` — what a product phase is made of (GC area %, vol %, mol %)
- `PRODUCT_PROPERTY` — bulk property of a product (HHV, density, water content, pH)
- `FEED_PROPERTY` — proximate, ultimate, component, HHV of a material
- `CATALYST_PROPERTY` — BET, acidity, metal loading, crystallinity, coke of a catalyst
- `KINETIC_PARAMETER` — Ea, A, reaction order, thermodynamic parameters
- `THERMAL_ANALYSIS_FEATURE` — TGA/DTG onset, peak, residue, max rate
- `PROCESS_PERFORMANCE` — conversion, energy efficiency, heating time to setpoint

### sample_phase

- `FEED`
- `FRESH_CATALYST`
- `SPENT_CATALYST`
- `LIQUID_TOTAL` — total condensate / 'bio-oil' as a whole
- `OIL_ORGANIC` — organic (oil) phase
- `AQUEOUS` — aqueous phase / water-rich liquid
- `WATER` — reaction water
- `WAX`
- `OIL_PLUS_WAX`
- `CHAR` — char / biochar / solid residue excluding coke
- `SOLID_RESIDUE_TOTAL` — char + ash + catalyst residue when not separable
- `COKE` — coke deposited on catalyst
- `GAS` — non-condensable gas
- `TAR`
- `LOSS` — unaccounted
- `NA`

### analyte_level

- `BULK` — whole phase
- `COMPOUND`
- `COMPOUND_CLASS`
- `CARBON_NUMBER_RANGE`
- `ELEMENT`
- `NA`

### quantity_kind

- `MASS_YIELD` — mass of product / mass of feed (or stated denominator)
- `SPECIFIC_GAS_YIELD` — volume or moles of gas per mass of feed (mL/g, mmol/g)
- `GC_AREA_PERCENT` — GC/MS relative peak area % — NEVER a mass yield
- `GC_RELATIVE_CONTENT_UNSPECIFIED` — GC/MS 'relative content' in % where the paper never says area% or mass% — semi-quantitative, NEVER a mass yield
- `ABSOLUTE_AREA_PER_MASS` — absolute peak area per sample mass (a.u./mg) — semi-quantitative
- `VOLUME_FRACTION`
- `MOLE_FRACTION`
- `MASS_FRACTION`
- `SELECTIVITY`
- `CONVERSION`
- `CONCENTRATION`
- `HEATING_VALUE`
- `DENSITY`
- `VISCOSITY`
- `PH`
- `SURFACE_AREA`
- `PORE_VOLUME`
- `PORE_SIZE`
- `ACIDITY`
- `TEMPERATURE`
- `TIME`
- `ENERGY_PER_MOLE`
- `RATE`
- `RATIO`
- `DIMENSIONLESS`
- `MASS` — absolute mass (g, mg)
- `OTHER`

### basis

- `FEED_AS_RECEIVED`
- `FEED_DRY`
- `FEED_DAF`
- `FEED_UNSPECIFIED` — per feed, moisture state not stated
- `FEED_PLUS_CATALYST` — denominator includes catalyst mass
- `SAMPLE_MASS_AS_LOADED` — denominator = loaded sample (Py-GC/MS)
- `PRODUCT_PHASE_MASS` — fraction of the product phase's own mass (e.g. water in bio-oil)
- `TOTAL_IDENTIFIED_PEAK_AREA` — GC area % basis
- `WITHIN_PARENT_CLASS` — share inside a parent class (e.g. % of total aromatics); name the class in qualifiers
- `GAS_VOLUME_DRY`
- `GAS_VOLUME_UNSPECIFIED`
- `GAS_MOLES`
- `CARBON_BASIS`
- `MATERIAL_DRY` — property of a material on dry basis
- `MATERIAL_DAF`
- `MATERIAL_AS_RECEIVED`
- `MATERIAL_UNSPECIFIED`
- `CATALYST_MASS` — per g catalyst
- `NOT_APPLICABLE` — intensive property (T, Ea, density…)
- `UNCLEAR`

### unit

- `wt_pct`
- `vol_pct`
- `mol_pct`
- `area_pct`
- `pct` — unspecified %
- `au_per_mg`
- `ppm`
- `g`
- `mg`
- `kg`
- `mL_per_g`
- `L_per_kg`
- `mmol_per_g`
- `mol_per_kg`
- `umol_per_g`
- `mmol_per_g_cat`
- `degC`
- `K`
- `degC_per_min`
- `degC_per_s`
- `degC_per_ms`
- `K_per_min`
- `s`
- `min`
- `h`
- `mL_per_min`
- `L_per_min`
- `g_per_min`
- `g_per_h`
- `kg_per_h`
- `h_inv`
- `W`
- `kW`
- `GHz`
- `MHz`
- `kJ_per_g`
- `MJ_per_kg`
- `kWh_per_kg`
- `kJ_per_mol`
- `J_per_mol_K`
- `min_inv`
- `s_inv`
- `m2_per_g`
- `cm3_per_g`
- `nm`
- `angstrom`
- `um`
- `mm`
- `mesh`
- `g_per_mL`
- `kg_per_m3`
- `cP`
- `mPa_s`
- `mm2_per_s`
- `MPa`
- `bar`
- `kPa`
- `atm`
- `mg_KOH_per_g`
- `wt_pct_per_min`
- `pct_per_min`
- `dimensionless`
- `ratio`
- `other` — explain in unit_raw

### observation_role

- `PHYSICAL_OBSERVATION` — measured on a physical run or material

### metric_type

- `EXPECTED_ADDITIVE_VALUE` — mass-weighted expectation from pure-feed runs (a counterfactual, never a physical run)
- `SYNERGY_ABSOLUTE_DIFFERENCE` — experimental minus expected
- `SYNERGY_RELATIVE_PCT`
- `SYNERGY_RATIO`
- `MODEL_PREDICTION` — RSM/ML/kinetic model output
- `PREDICTED_OPTIMUM`
- `OTHER_AUTHOR_CALCULATED`

### computed_by

- `AUTHOR`
- `PYROBENCH`

### conflict_type

- `TEXT_VS_TABLE`
- `TEXT_VS_FIGURE`
- `TABLE_VS_FIGURE`
- `TABLE_VS_TABLE`
- `TEXT_VS_TEXT`
- `MAIN_VS_SI`
- `INTERNAL_ARITHMETIC` — stated totals/closures do not add up
- `UNIT_OR_EXPONENT`
- `OTHER`

### conflict_status

- `UNRESOLVED_SOURCE_CONFLICT`
- `RESOLVED_BY_CORRIGENDUM`
- `ADJUDICATION_HYPOTHESIS_RECORDED`

### data_in_text_or_table

- `YES`
- `PARTIAL`
- `NO`

### digitization_status

- `NOT_REQUIRED` — values already in text/table or figure is non-quantitative
- `PENDING_DIGITIZATION` — quantitative values only in the figure geometry
- `DIGITIZED`
- `LABELS_PENDING_TRANSCRIPTION` — figure prints its numbers (data labels) but they are not yet transcribed
- `LABELS_TRANSCRIBED` — printed data labels transcribed as REPORTED values (FIGURE_LABEL evidence)
- `NOT_DIGITIZABLE`

### claim_status

- `MAPPED_TO_OBSERVATION`
- `UNMAPPED_CONDITION_UNCLEAR`
- `NARRATIVE_ONLY`

### target_table

- `papers`
- `source_files`
- `materials`
- `catalysts`
- `analytical_methods`
- `experiments`
- `experiment_materials`
- `experiment_catalysts`
- `process_conditions`
- `observations`
- `derived_metrics`
- `class_definitions`
- `source_conflicts`
- `figure_ledger`
- `paper_claims`

### evidence_type

- `TABLE_CELL` — exact cell of a source table (row/column labels given)
- `VERBATIM_TEXT` — exact sentence/phrase copied from the source
- `CAPTION` — exact figure/table caption text
- `FIGURE_LABEL` — printed legend/axis/label inside a figure
- `FIGURE_DIGITIZED` — value read from plot geometry
- `DOCUMENT_FILE` — file identity (hash, pages)
- `DERIVED` — computed by PyroBench from other records
- `PARAPHRASED_CONTEXT` — summary in the extractor's words — never counts as verbatim

### extraction_method

- `MANUAL_READ`
- `TEXT_LAYER`
- `OCR`
- `DIGITIZER`
- `COMPUTED`

### severity

- `INFO`
- `WARN`
- `FAIL`

### raised_by

- `EXTRACTOR`
- `VALIDATOR`
- `AUDITOR`

### flag_status

- `OPEN`
- `RESOLVED`
- `ACCEPTED_AS_IS`

### disposition

- `PASS`
- `PASS_WITH_REVIEW`
- `FAIL_BLOCKED`

### human_review_status

- `UNREVIEWED`
- `SPOT_CHECKED`
- `FULLY_VERIFIED`

### recommended property tokens (observations.property)

`YIELD`, `CONTENT`, `SELECTIVITY`, `CONVERSION`, `ULTIMATE_C`, `ULTIMATE_H`, `ULTIMATE_N`, `ULTIMATE_S`, `ULTIMATE_O`, `ULTIMATE_CL`, `H_C_ATOMIC_RATIO`, `H_C_EFFECTIVE_RATIO`, `O_C_ATOMIC_RATIO`, `PROXIMATE_MOISTURE`, `PROXIMATE_VOLATILE_MATTER`, `PROXIMATE_FIXED_CARBON`, `PROXIMATE_ASH`, `COMPONENT_CELLULOSE`, `COMPONENT_HEMICELLULOSE`, `COMPONENT_LIGNIN`, `COMPONENT_EXTRACTIVES`, `HHV`, `LHV`, `DENSITY`, `VISCOSITY`, `PH`, `WATER_CONTENT`, `ACID_NUMBER`, `FLASH_POINT`, `BET_SURFACE_AREA`, `MICROPORE_AREA`, `EXTERNAL_SURFACE_AREA`, `TOTAL_PORE_VOLUME`, `MICROPORE_VOLUME`, `MESOPORE_VOLUME`, `AVERAGE_PORE_SIZE`, `ACID_SITES_TOTAL`, `ACID_SITES_WEAK`, `ACID_SITES_STRONG`, `METAL_LOADING`, `SI_AL_RATIO`, `COKE_DEPOSIT`, `CRYSTALLITE_SIZE`, `RAMAN_ID_IG`, `ACTIVATION_ENERGY`, `PRE_EXPONENTIAL_FACTOR`, `REACTION_ORDER`, `DELTA_H`, `DELTA_G`, `DELTA_S`, `T_ONSET`, `T_PEAK`, `T_END`, `MAX_MASS_LOSS_RATE`, `RESIDUAL_MASS`, `MASS_LOSS`, `HEATING_TIME_TO_SETPOINT`, `ENERGY_EFFICIENCY`, `SYNGAS_H2_CO_RATIO`, `GAS_LHV`, `ELEMENT_CONTENT`, `PREPARATION_YIELD`, `CATALYST_MASS_CHANGE`, `CARBON_NUMBER_DISTRIBUTION`, `BOILING_RANGE_FRACTION`, `MAH_PAH_RATIO`, `AROMATICS_TO_PHENOLICS_RATIO`, `SPECIES_COUNT`, `SHARE_C12_PLUS`, `KINEMATIC_VISCOSITY`, `COPPER_STRIP_CORROSION`, `CONRADSON_CARBON_RESIDUE`, `AVERAGE_PARTICLE_DIAMETER`, `POLYMER_CONTENT`, `EMPIRICAL_FORMULA`
