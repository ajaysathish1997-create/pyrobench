#!/usr/bin/env python3
"""
PyroBench schema v1.0 — single source of truth.

Running this script regenerates, from the spec below:
  schema/pyrobench_schema_v1.0.json         JSON Schema (draft-07) for one paper package
  schema/controlled_vocabularies_v1.0.json  every enum, in one file
  schema/DATA_DICTIONARY_v1.0.md            human-readable dictionary
  schema/table_headers_v1.0.csv             table,field order for CSV exports

Never hand-edit the generated files. Change the spec here, bump SCHEMA_VERSION,
log the change in docs/SCHEMA_CHANGELOG.md, then re-run and re-validate the Gold set.
"""
import json, csv, os, sys

SCHEMA_VERSION = "1.0.0"
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "schema")

# ----------------------------------------------------------------------------
# 1. Controlled vocabularies
# ----------------------------------------------------------------------------
V = {
 # value semantics -----------------------------------------------------------
 "value_state": {
   "REPORTED": "Number printed in the source (table cell, text, caption).",
   "DERIVED": "Computed by PyroBench from reported values; needs derivation_method + inputs.",
   "DIGITIZED_FROM_FIGURE": "Read from plot geometry in a separately authorised digitisation step.",
   "REPORTED_NON_DETECT": "Source prints a dash / n.d. / 'not detected' instead of a number.",
   "NR": "Not reported in main paper or SI.",
   "NA": "Not applicable to this experiment type.",
   "UNCLEAR": "Mentioned but not extractable unambiguously (e.g. basis or run mapping unknown).",
   "CONFLICT": "Two source locations disagree; see source_conflicts."},
 "determination": {
   "MEASURED_DIRECT": "Authors measured the quantity directly (weighed, analysed).",
   "AUTHOR_BY_DIFFERENCE": "Authors obtained it as 100 minus other fractions (typical for gas yield, O by difference).",
   "AUTHOR_CALCULATED": "Authors calculated it from other measurements (not by difference).",
   "AUTHOR_NORMALIZED": "Authors normalised a set of values (e.g. gas composition to 100 %).",
   "NOMINAL_SETTING": "Programmed/set value of an operating parameter (setpoint, nominal power).",
   "NR": "How the value was obtained is not stated."},
 "qualifier": {"EQ": "=", "LT": "<", "LE": "<=", "GT": ">", "GE": ">=", "APPROX": "about / ~", "RANGE": "value_min..value_max"},
 "uncertainty_type": {
   "SD": "standard deviation", "SE": "standard error", "CI95": "95 % confidence interval half-width",
   "RANGE": "min-max of replicates", "PLUS_MINUS_UNSPECIFIED": "± printed without stating statistic",
   "RELATIVE_PCT": "relative uncertainty in %", "NR": "not reported", "NA": "not applicable"},
 "derivation_method": {
   "RATIO_TO_FRACTION": "blend ratio text (e.g. 1:3) converted to component fraction",
   "UNIT_CONVERSION": "deterministic unit conversion", "MESH_TO_MICRON": "sieve mesh converted to particle size",
   "SUM_OF_REPORTED": "sum of reported sub-values", "DIFFERENCE_OF_REPORTED": "difference of reported values",
   "PRODUCT_OF_REPORTED": "product of reported values (e.g. mass = ratio × sample mass)",
   "WEIGHTED_ADDITIVE": "mass-weighted additive expectation from pure-feed runs", "OTHER": "explain in derivation_formula"},
 # papers / sources ------------------------------------------------------------
 "study_class": {
   "A1_REACTOR": "reactor-scale runs with collected product yields",
   "A2_ANALYTICAL": "TGA, Py-GC/MS, TGA-FTIR/MS analytical experiments",
   "A5_EXPERIMENT_PLUS_MODEL": "experiments plus modelling/optimisation (RSM, ML, kinetics fitting)",
   "A6_OTHER_EXPERIMENTAL": "other experimental pyrolysis"},
 "slice_tag": {
   "COPYROLYSIS_BIOMASS_PLASTIC": "", "COPYROLYSIS_OTHER": "", "BIOMASS_ONLY": "", "PLASTIC_ONLY": "",
   "CATALYTIC": "", "NON_CATALYTIC": "", "MICROWAVE": "", "CONVENTIONAL_HEATING": "",
   "H2_SYNGAS": "", "JET_RANGE": "", "AROMATICS": "", "KINETICS_TGA": "", "PY_GCMS": ""},
 "si_status": {
   "ACQUIRED": "SI file(s) on disk and read", "REFERENCED_NOT_ACQUIRED": "paper cites SI/appendix but file not on disk",
   "NOT_REFERENCED": "no SI mentioned in the article", "UNKNOWN": "not yet checked"},
 "file_role": {"MAIN_ARTICLE": "", "SUPPLEMENTARY": "", "DATA_FILE": "", "ERRATUM": "", "OTHER": ""},
 # materials -------------------------------------------------------------------
 "material_role": {
   "EXPERIMENTAL_FEEDSTOCK": "fed to the pyrolysis reactor as reactant",
   "CATALYST_PRECURSOR": "raw material used only to make a catalyst (e.g. corncob for activated carbon)",
   "CATALYST_SUPPORT": "support material bought/used for catalyst synthesis",
   "SYNTHESIS_REAGENT": "chemicals used in catalyst/sample preparation",
   "MICROWAVE_SUSCEPTOR": "microwave absorber mixed with feed (SiC, graphite, char) when not acting as catalyst",
   "SOLVENT": "extraction/analysis solvent", "ADDITIVE": "other additive", "REFERENCE_STANDARD": "calibration standard"},
 "material_class": {
   "BIOMASS_WOODY": "", "BIOMASS_HERBACEOUS_AGRI_RESIDUE": "straws, stalks, husks, shells, bagasse, bamboo",
   "BIOMASS_OILSEED_CAKE": "de-oiled cakes, seed residues", "BIOMASS_MODEL_COMPOUND": "cellulose, xylan/hemicellulose, lignin",
   "BIOMASS_ALGAE": "", "BIOMASS_FOOD_WASTE": "", "BIOMASS_MANURE_SLUDGE": "", "BIOMASS_OTHER": "",
   "PLASTIC": "polymer identity in polymer_type", "TYRE_RUBBER": "", "E_WASTE_PLASTIC": "WEEE plastics (mixed engineering polymers)",
   "MSW_MIXED": "", "COAL_PETCOKE": "", "BIOCHAR_OR_CARBON": "", "INORGANIC": "SiC, oxides, salts", "CHEMICAL_REAGENT": "", "OTHER": ""},
 "polymer_type": {"LDPE": "", "HDPE": "", "LLDPE": "", "PE_UNSPECIFIED": "", "PP": "", "PS": "", "PET": "", "PVC": "",
   "ABS": "", "PC": "", "PMMA": "", "PA": "", "PU": "", "EPS": "", "MIXED": "", "OTHER": "", "NA": "not a plastic"},
 "origin_type": {"VIRGIN_POLYMER": "", "POST_CONSUMER_WASTE": "", "INDUSTRIAL_WASTE": "", "AGRI_FORESTRY_RESIDUE": "",
   "COMMERCIAL_REAGENT": "", "SYNTHESIZED": "", "WASTE_DERIVED": "", "COMMERCIAL": "", "NR": ""},
 "particle_size_state": {"REPORTED": "", "DERIVED_FROM_MESH": "", "NR": "", "NA": ""},
 # catalysts -------------------------------------------------------------------
 "catalyst_family": {
   "ZEOLITE": "", "METAL_MODIFIED_ZEOLITE": "", "MESOPOROUS_SILICA": "", "METAL_OXIDE": "", "SUPPORTED_METAL": "",
   "ACTIVATED_CARBON": "", "BIOCHAR_BASED": "", "CARBON_METAL_COMPOSITE": "", "CLAY_MINERAL": "", "ALKALI_ALKALINE_EARTH": "",
   "WASTE_DERIVED_INORGANIC": "e.g. spent toner, red mud, fly ash", "MOF_DERIVED": "", "OTHER": "", "NONE": ""},
 "catalyst_state": {"FRESH": "", "SPENT": "", "REGENERATED": "", "NR": ""},
 "catalyst_function": {"CATALYST": "", "MICROWAVE_SUSCEPTOR": "", "ADSORBENT": "", "HEAT_CARRIER": ""},
 # methods -----------------------------------------------------------------------
 "technique": {
   "GC_MS": "", "GC_FID": "", "GC_TCD": "", "MICRO_GC": "", "PY_GC_MS": "", "TGA": "", "TGA_FTIR": "", "TGA_MS": "",
   "ELEMENTAL_ANALYSIS": "", "PROXIMATE_ANALYSIS": "", "CALORIMETRY": "", "KARL_FISCHER": "", "COMPONENT_ANALYSIS": "fibre/lignocellulose analysis",
   "N2_PHYSISORPTION": "", "NH3_TPD": "", "XRD": "", "XPS": "", "FTIR": "", "RAMAN": "", "SEM_EDS": "", "TEM": "", "ICP": "",
   "NMR": "", "SIMDIST_GC": "", "DENSITY_VISCOSITY": "", "GRAVIMETRIC": "mass-based product yield determination", "OTHER": ""},
 "quantification": {
   "AREA_PERCENT_RELATIVE": "peak area % of total identified area (semi-quantitative)",
   "ABSOLUTE_AREA_PER_MASS": "absolute peak area per sample mass (a.u./mg)",
   "EXTERNAL_STANDARD": "", "INTERNAL_STANDARD": "", "CALIBRATED_GAS_STANDARD": "",
   "GRAVIMETRIC": "", "INSTRUMENT_DIRECT": "direct instrument readout (EA, BET, calorimeter)", "NR": ""},
 # experiments ---------------------------------------------------------------------
 "experiment_type": {"REACTOR": "", "TGA": "", "TGA_COUPLED": "TGA-FTIR / TGA-MS", "PY_GCMS": "", "OTHER_ANALYTICAL": ""},
 "heating_mode": {"CONVENTIONAL_ELECTRIC": "", "MICROWAVE": "", "INDUCTION": "", "INFRARED": "", "SOLAR": "", "PLASMA": "", "OTHER": "", "NR": ""},
 "pyrolysis_mode": {"SLOW": "", "INTERMEDIATE": "", "FAST": "", "FLASH": "", "ANALYTICAL": "", "NR": ""},
 "reactor_type": {"FIXED_BED": "", "FLUIDIZED_BED": "", "AUGER_SCREW": "", "ROTARY_KILN": "", "BATCH_VESSEL": "",
   "SEMI_BATCH": "", "TUBULAR": "", "DROP_TUBE": "", "PYROPROBE": "", "TGA": "", "TWO_STAGE": "pyrolysis stage + separate catalytic stage", "OTHER": "", "NR": ""},
 "reactor_scale": {"MICRO_ANALYTICAL": "< 1 g", "LAB": "~1-500 g batch", "BENCH": "", "PILOT": "", "NR": ""},
 "feed_mode": {"BATCH": "", "SEMI_CONTINUOUS": "", "CONTINUOUS": "", "NR": ""},
 "catalyst_contact": {"IN_SITU": "catalyst mixed with feed", "EX_SITU": "catalyst in separate bed/reactor", "IN_SITU_AND_EX_SITU": "", "NONE": "", "NR": ""},
 "atmosphere": {"N2": "", "AR": "", "HE": "", "VACUUM": "", "CO2": "", "STEAM": "", "H2": "", "AIR_LIMITED": "", "SELF_GENERATED": "", "NR": ""},
 "physical_run_status": {
   "DISTINCT_RUN": "a physical run distinct from every other experiment in the package",
   "SHARED_CONDITION_ALIAS": "same condition set as another experiment (e.g. centre point reused by several sweeps); points to alias_of",
   "REPLICATE_STATUS_UNKNOWN": "cannot tell from the source whether this is its own run"},
 "replicate_reporting": {"INDIVIDUAL": "", "MEAN_SD": "", "MEAN_SE": "", "MEAN_ONLY": "", "RANGE": "", "UNSPECIFIED": "", "NR": ""},
 "design_role": {"SINGLE_FEED_CONTROL": "", "BLEND": "", "NON_CATALYTIC_CONTROL": "", "CATALYTIC": "", "BLANK": "",
   "OPTIMUM_CONFIRMATION": "", "CATALYST_REUSE": "", "PARAMETER_SWEEP_POINT": ""},
 "link_role": {"FEED_COMPONENT": "", "SUSCEPTOR": "", "ADDITIVE": ""},
 "fraction_basis": {"MASS": "", "MOLAR": "", "VOLUME": "", "UNCLEAR": "", "NA": ""},
 "fraction_state": {"REPORTED": "", "DERIVED": "", "UNCLEAR": "", "NR": ""},
 "placement": {"IN_SITU_MIXED": "", "EX_SITU_SEPARATE_BED": "", "EX_SITU_SEPARATE_REACTOR": "", "LAYERED": "", "NR": ""},
 "ratio_definition": {
   "CATALYST_TO_FEED": "catalyst amount / feedstock amount", "FEED_TO_CATALYST": "feedstock amount / catalyst amount (ratio_value stored in this direction)",
   "CATALYST_TO_TOTAL_MIXTURE": "catalyst / (feed + catalyst)",
   "CATALYST_WT_PCT_OF_FEED": "", "CATALYST_MASS_ONLY": "only absolute catalyst mass given",
   "SOURCE_CONFLICT": "", "UNCLEAR": "", "NR": ""},
 "ratio_state": {"REPORTED": "", "DERIVED": "", "UNCLEAR": "", "CONFLICT": "", "NR": "", "NA": ""},
 "condition_parameter": {
   "TEMPERATURE_SETPOINT": "nominal/programmed pyrolysis temperature",
   "TEMPERATURE_MEASURED_SAMPLE": "measured bed/sample temperature (thermocouple, IR)",
   "TEMPERATURE_CATALYST_BED": "", "TEMPERATURE_FINAL_TGA": "", "TEMPERATURE_INITIAL_TGA": "",
   "HEATING_RATE": "", "HOLD_TIME": "isothermal hold at final temperature",
   "REACTION_TIME_UNSPECIFIED": "time stated without saying which time it is",
   "SOLID_RESIDENCE_TIME": "", "VAPOR_RESIDENCE_TIME": "", "PRESSURE": "",
   "CARRIER_GAS_FLOW": "", "PURGE_TIME": "", "SAMPLE_MASS_FEED": "mass of feedstock charged",
   "SAMPLE_MASS_TOTAL_LOADED": "feed + catalyst (+susceptor) loaded", "CATALYST_MASS": "", "SUSCEPTOR_MASS": "",
   "FEED_RATE": "", "MICROWAVE_POWER": "", "MICROWAVE_FREQUENCY": "", "SPECIFIC_ENERGY_INPUT": "",
   "CONDENSER_TEMPERATURE": "", "TIME_ON_STREAM": "", "WHSV": "", "STEAM_TO_FEED_RATIO": "", "OTHER": "explain in parameter_raw"},
 # observations ------------------------------------------------------------------
 "subject_type": {"EXPERIMENT": "", "MATERIAL": "", "CATALYST": ""},
 "observation_class": {
   "PRODUCT_YIELD": "amount of a product per amount of feed (mass yield, specific gas yield)",
   "PRODUCT_COMPOSITION": "what a product phase is made of (GC area %, vol %, mol %)",
   "PRODUCT_PROPERTY": "bulk property of a product (HHV, density, water content, pH)",
   "FEED_PROPERTY": "proximate, ultimate, component, HHV of a material",
   "CATALYST_PROPERTY": "BET, acidity, metal loading, crystallinity, coke of a catalyst",
   "KINETIC_PARAMETER": "Ea, A, reaction order, thermodynamic parameters",
   "THERMAL_ANALYSIS_FEATURE": "TGA/DTG onset, peak, residue, max rate",
   "PROCESS_PERFORMANCE": "conversion, energy efficiency, heating time to setpoint"},
 "sample_phase": {
   "FEED": "", "FRESH_CATALYST": "", "SPENT_CATALYST": "",
   "LIQUID_TOTAL": "total condensate / 'bio-oil' as a whole", "OIL_ORGANIC": "organic (oil) phase",
   "AQUEOUS": "aqueous phase / water-rich liquid", "WATER": "reaction water", "WAX": "", "OIL_PLUS_WAX": "",
   "CHAR": "char / biochar / solid residue excluding coke", "SOLID_RESIDUE_TOTAL": "char + ash + catalyst residue when not separable",
   "COKE": "coke deposited on catalyst", "GAS": "non-condensable gas", "TAR": "", "LOSS": "unaccounted", "NA": ""},
 "analyte_level": {"BULK": "whole phase", "COMPOUND": "", "COMPOUND_CLASS": "", "CARBON_NUMBER_RANGE": "", "ELEMENT": "", "NA": ""},
 "quantity_kind": {
   "MASS_YIELD": "mass of product / mass of feed (or stated denominator)",
   "SPECIFIC_GAS_YIELD": "volume or moles of gas per mass of feed (mL/g, mmol/g)",
   "GC_AREA_PERCENT": "GC/MS relative peak area % — NEVER a mass yield",
   "GC_RELATIVE_CONTENT_UNSPECIFIED": "GC/MS 'relative content' in % where the paper never says area% or mass% — semi-quantitative, NEVER a mass yield",
   "ABSOLUTE_AREA_PER_MASS": "absolute peak area per sample mass (a.u./mg) — semi-quantitative",
   "VOLUME_FRACTION": "", "MOLE_FRACTION": "", "MASS_FRACTION": "", "SELECTIVITY": "", "CONVERSION": "",
   "CONCENTRATION": "", "HEATING_VALUE": "", "DENSITY": "", "VISCOSITY": "", "PH": "",
   "SURFACE_AREA": "", "PORE_VOLUME": "", "PORE_SIZE": "", "ACIDITY": "", "TEMPERATURE": "", "TIME": "",
   "ENERGY_PER_MOLE": "", "RATE": "", "RATIO": "", "DIMENSIONLESS": "", "MASS": "absolute mass (g, mg)", "OTHER": ""},
 "basis": {
   "FEED_AS_RECEIVED": "", "FEED_DRY": "", "FEED_DAF": "", "FEED_UNSPECIFIED": "per feed, moisture state not stated",
   "FEED_PLUS_CATALYST": "denominator includes catalyst mass", "SAMPLE_MASS_AS_LOADED": "denominator = loaded sample (Py-GC/MS)",
   "PRODUCT_PHASE_MASS": "fraction of the product phase's own mass (e.g. water in bio-oil)",
   "TOTAL_IDENTIFIED_PEAK_AREA": "GC area % basis", "WITHIN_PARENT_CLASS": "share inside a parent class (e.g. % of total aromatics); name the class in qualifiers", "GAS_VOLUME_DRY": "", "GAS_VOLUME_UNSPECIFIED": "", "GAS_MOLES": "",
   "CARBON_BASIS": "", "MATERIAL_DRY": "property of a material on dry basis", "MATERIAL_DAF": "", "MATERIAL_AS_RECEIVED": "",
   "MATERIAL_UNSPECIFIED": "", "CATALYST_MASS": "per g catalyst", "NOT_APPLICABLE": "intensive property (T, Ea, density…)", "UNCLEAR": ""},
 "unit": {
   "wt_pct": "", "vol_pct": "", "mol_pct": "", "area_pct": "", "pct": "unspecified %", "au_per_mg": "", "ppm": "",
   "g": "", "mg": "", "kg": "", "mL_per_g": "", "L_per_kg": "", "mmol_per_g": "", "mol_per_kg": "", "umol_per_g": "", "mmol_per_g_cat": "",
   "degC": "", "K": "", "degC_per_min": "", "degC_per_s": "", "degC_per_ms": "", "K_per_min": "",
   "s": "", "min": "", "h": "", "mL_per_min": "", "L_per_min": "", "g_per_min": "", "g_per_h": "", "kg_per_h": "", "h_inv": "",
   "W": "", "kW": "", "GHz": "", "MHz": "", "kJ_per_g": "", "MJ_per_kg": "", "kWh_per_kg": "", "kJ_per_mol": "", "J_per_mol_K": "", "min_inv": "", "s_inv": "",
   "m2_per_g": "", "cm3_per_g": "", "nm": "", "angstrom": "", "um": "", "mm": "", "mesh": "",
   "g_per_mL": "", "kg_per_m3": "", "cP": "", "mPa_s": "", "mm2_per_s": "", "MPa": "", "bar": "", "kPa": "", "atm": "",
   "mg_KOH_per_g": "", "wt_pct_per_min": "", "pct_per_min": "", "dimensionless": "", "ratio": "", "other": "explain in unit_raw"},
 "observation_role": {"PHYSICAL_OBSERVATION": "measured on a physical run or material"},
 # derived / conflicts / figures ------------------------------------------------------
 "metric_type": {
   "EXPECTED_ADDITIVE_VALUE": "mass-weighted expectation from pure-feed runs (a counterfactual, never a physical run)",
   "SYNERGY_ABSOLUTE_DIFFERENCE": "experimental minus expected", "SYNERGY_RELATIVE_PCT": "", "SYNERGY_RATIO": "",
   "MODEL_PREDICTION": "RSM/ML/kinetic model output", "PREDICTED_OPTIMUM": "", "OTHER_AUTHOR_CALCULATED": ""},
 "computed_by": {"AUTHOR": "", "PYROBENCH": ""},
 "conflict_type": {"TEXT_VS_TABLE": "", "TEXT_VS_FIGURE": "", "TABLE_VS_FIGURE": "", "TABLE_VS_TABLE": "", "TEXT_VS_TEXT": "",
   "MAIN_VS_SI": "", "INTERNAL_ARITHMETIC": "stated totals/closures do not add up", "UNIT_OR_EXPONENT": "", "OTHER": ""},
 "conflict_status": {"UNRESOLVED_SOURCE_CONFLICT": "", "RESOLVED_BY_CORRIGENDUM": "", "ADJUDICATION_HYPOTHESIS_RECORDED": ""},
 "data_in_text_or_table": {"YES": "", "PARTIAL": "", "NO": ""},
 "digitization_status": {"NOT_REQUIRED": "values already in text/table or figure is non-quantitative",
   "PENDING_DIGITIZATION": "quantitative values only in the figure geometry", "DIGITIZED": "",
   "LABELS_PENDING_TRANSCRIPTION": "figure prints its numbers (data labels) but they are not yet transcribed",
   "LABELS_TRANSCRIBED": "printed data labels transcribed as REPORTED values (FIGURE_LABEL evidence)", "NOT_DIGITIZABLE": ""},
 "claim_status": {"MAPPED_TO_OBSERVATION": "", "UNMAPPED_CONDITION_UNCLEAR": "", "NARRATIVE_ONLY": ""},
 # provenance / QC --------------------------------------------------------------------
 "target_table": {t: "" for t in ["papers", "source_files", "materials", "catalysts", "analytical_methods", "experiments",
   "experiment_materials", "experiment_catalysts", "process_conditions", "observations", "derived_metrics",
   "class_definitions", "source_conflicts", "figure_ledger", "paper_claims"]},
 "evidence_type": {
   "TABLE_CELL": "exact cell of a source table (row/column labels given)", "VERBATIM_TEXT": "exact sentence/phrase copied from the source",
   "CAPTION": "exact figure/table caption text", "FIGURE_LABEL": "printed legend/axis/label inside a figure",
   "FIGURE_DIGITIZED": "value read from plot geometry", "DOCUMENT_FILE": "file identity (hash, pages)",
   "DERIVED": "computed by PyroBench from other records", "PARAPHRASED_CONTEXT": "summary in the extractor's words — never counts as verbatim"},
 "extraction_method": {"MANUAL_READ": "", "TEXT_LAYER": "", "OCR": "", "DIGITIZER": "", "COMPUTED": ""},
 "severity": {"INFO": "", "WARN": "", "FAIL": ""},
 "raised_by": {"EXTRACTOR": "", "VALIDATOR": "", "AUDITOR": ""},
 "flag_status": {"OPEN": "", "RESOLVED": "", "ACCEPTED_AS_IS": ""},
 "disposition": {"PASS": "", "PASS_WITH_REVIEW": "", "FAIL_BLOCKED": ""},
 "human_review_status": {"UNREVIEWED": "", "SPOT_CHECKED": "", "FULLY_VERIFIED": ""},
}

# Recommended (not enforced) tokens for observations.property. Unmapped tokens raise QC_UNMAPPED_TERM (WARN).
PROPERTY_TOKENS = [
 "YIELD", "CONTENT", "SELECTIVITY", "CONVERSION",
 "ULTIMATE_C", "ULTIMATE_H", "ULTIMATE_N", "ULTIMATE_S", "ULTIMATE_O", "ULTIMATE_CL", "H_C_ATOMIC_RATIO", "H_C_EFFECTIVE_RATIO", "O_C_ATOMIC_RATIO",
 "PROXIMATE_MOISTURE", "PROXIMATE_VOLATILE_MATTER", "PROXIMATE_FIXED_CARBON", "PROXIMATE_ASH",
 "COMPONENT_CELLULOSE", "COMPONENT_HEMICELLULOSE", "COMPONENT_LIGNIN", "COMPONENT_EXTRACTIVES",
 "HHV", "LHV", "DENSITY", "VISCOSITY", "PH", "WATER_CONTENT", "ACID_NUMBER", "FLASH_POINT",
 "BET_SURFACE_AREA", "MICROPORE_AREA", "EXTERNAL_SURFACE_AREA", "TOTAL_PORE_VOLUME", "MICROPORE_VOLUME", "MESOPORE_VOLUME",
 "AVERAGE_PORE_SIZE", "ACID_SITES_TOTAL", "ACID_SITES_WEAK", "ACID_SITES_STRONG", "METAL_LOADING", "SI_AL_RATIO",
 "COKE_DEPOSIT", "CRYSTALLITE_SIZE", "RAMAN_ID_IG",
 "ACTIVATION_ENERGY", "PRE_EXPONENTIAL_FACTOR", "REACTION_ORDER", "DELTA_H", "DELTA_G", "DELTA_S",
 "T_ONSET", "T_PEAK", "T_END", "MAX_MASS_LOSS_RATE", "RESIDUAL_MASS", "MASS_LOSS",
 "HEATING_TIME_TO_SETPOINT", "ENERGY_EFFICIENCY", "SYNGAS_H2_CO_RATIO", "GAS_LHV",
 "ELEMENT_CONTENT", "PREPARATION_YIELD", "CATALYST_MASS_CHANGE", "CARBON_NUMBER_DISTRIBUTION", "BOILING_RANGE_FRACTION",
 "MAH_PAH_RATIO", "AROMATICS_TO_PHENOLICS_RATIO", "SPECIES_COUNT", "SHARE_C12_PLUS",
 "KINEMATIC_VISCOSITY", "COPPER_STRIP_CORROSION", "CONRADSON_CARBON_RESIDUE", "AVERAGE_PARTICLE_DIAMETER", "POLYMER_CONTENT", "EMPIRICAL_FORMULA"]

# ----------------------------------------------------------------------------
# 2. Field helpers
# ----------------------------------------------------------------------------
def F(name, typ, req=False, desc="", enum=None, pattern=None, items=None, minimum=None, maximum=None):
    return dict(name=name, type=typ, req=req, desc=desc, enum=enum, pattern=pattern, items=items, minimum=minimum, maximum=maximum)

ID = r"^[A-Za-z0-9][A-Za-z0-9_.\-]{1,80}$"
PAPER_ID = r"^[A-Z][A-Z0-9]+[0-9]{4}_[A-Za-z0-9]+$"

# Quantity block (flat) — shared by process_conditions, observations, derived_metrics
Q = [
 F("value_text_raw", "string|null", True, "Number exactly as printed (e.g. '44.67 ± 0.67', '1.26×10^8', '<0.1', '–'). Null only for NR/NA."),
 F("value", "number|null", True, "Numeric value as reported (not converted). Null for NR/NA/UNCLEAR/non-detect or pure ranges."),
 F("value_min", "number|null", False, "Lower bound when a range is reported."),
 F("value_max", "number|null", False, "Upper bound when a range is reported."),
 F("value_category", "string|null", False, "Categorical result when the finding is a class, not a number (e.g. copper-strip corrosion '1A', isotherm 'type IV')."),
 F("qualifier", "string", False, "Comparison qualifier; default EQ.", enum="qualifier"),
 F("unit_raw", "string|null", True, "Unit exactly as printed."),
 F("unit", "string|null", True, "Normalised unit token.", enum="unit"),
 F("value_state", "string", True, "How PyroBench obtained this number.", enum="value_state"),
 F("determination", "string", False, "How the AUTHORS obtained it (measured, by difference…).", enum="determination"),
 F("unc_type", "string|null", False, "Uncertainty statistic.", enum="uncertainty_type"),
 F("unc_value", "number|null", False, "Uncertainty magnitude (same unit unless unc_unit given)."),
 F("unc_unit", "string|null", False, "Uncertainty unit if different.", enum="unit"),
 F("n_replicates", "integer|null", False, "Number of replicates behind the value, if reported."),
 F("derivation_method", "string|null", False, "Required when value_state = DERIVED.", enum="derivation_method"),
 F("derivation_formula", "string|null", False, "Formula / rule in words or symbols."),
 F("derivation_inputs", "array|null", False, "IDs of the records used as inputs.", items="string"),
 F("value_std", "number|null", False, "Optional standardised value (never replaces value)."),
 F("unit_std", "string|null", False, "Unit of value_std.", enum="unit"),
]

TABLES = {
 "papers": dict(pk="paper_id", desc="Bibliographic identity — exactly one row per package.", fields=[
   F("paper_id", "string", True, "Stable ID: FIRSTAUTHORSURNAME + YEAR + '_' + DOI suffix token, e.g. ZOU2022_133971.", pattern=PAPER_ID),
   F("matrix_id", "string|null", False, "Row ID in PyroBench_Literature_Matrix.xlsx (e.g. P0148)."),
   F("doi", "string", True, "Lower-case DOI without https://doi.org/.", pattern=r"^10\.\d{4,9}/\S+$"),
   F("title", "string", True, "Exact article title."),
   F("authors", "array", True, "Author names in source order.", items="string"),
   F("year", "integer", True, "Publication year (volume year).", minimum=1950, maximum=2100),
   F("journal", "string", True, "Journal name."),
   F("volume", "string|null", False, ""), F("issue", "string|null", False, ""),
   F("article_number_or_pages", "string|null", False, ""),
   F("publisher", "string|null", False, ""),
   F("study_class", "string", True, "Screening class.", enum="study_class"),
   F("slice_tags", "array", True, "Slice membership tags.", items="slice_tag"),
   F("si_status", "string", True, "Supplementary-information status.", enum="si_status"),
   F("is_review", "boolean", True, "True if the article is a review (reviews are not extracted as experiments)."),
   F("notes", "string|null", False, "")]),
 "source_files": dict(pk="source_file_id", desc="Every file used as evidence (main PDF, SI, data files).", fields=[
   F("source_file_id", "string", True, "e.g. SF_MAIN, SF_SI1.", pattern=ID),
   F("paper_id", "string", True, "FK papers."),
   F("file_role", "string", True, "", enum="file_role"),
   F("file_name", "string", True, "File name on disk."),
   F("device_path", "string|null", False, "Absolute path on the curator's PC."),
   F("sha256", "string", True, "SHA-256 of the file.", pattern=r"^[0-9a-f]{64}$"),
   F("size_bytes", "integer|null", False, ""), F("page_count", "integer|null", False, ""),
   F("identity_verified", "boolean", True, "Title/DOI/authors on page 1 checked against papers row."),
   F("identity_check_note", "string|null", False, "")]),
 "materials": dict(pk="material_id", desc="Every material in the paper, with its ROLE (feedstock vs catalyst precursor vs susceptor…). Properties go to observations.", fields=[
   F("material_id", "string", True, "e.g. M_BAMBOO, M_PE.", pattern=ID),
   F("paper_id", "string", True, "FK papers."),
   F("material_role", "string", True, "", enum="material_role"),
   F("name_raw", "string", True, "Name exactly as the authors use it."),
   F("material_class", "string", True, "", enum="material_class"),
   F("polymer_type", "string", True, "Polymer identity; NA for non-plastics.", enum="polymer_type"),
   F("species_or_grade_raw", "string|null", False, "Species, cultivar, polymer grade, as stated."),
   F("origin_type", "string", True, "", enum="origin_type"),
   F("supplier_raw", "string|null", False, "Supplier/origin location as stated (NR if absent)."),
   F("product_code_raw", "string|null", False, ""),
   F("particle_size_raw", "string|null", False, "As printed (e.g. '180–200 mesh', '<1 mm')."),
   F("particle_size_min_um", "number|null", False, ""), F("particle_size_max_um", "number|null", False, ""),
   F("particle_size_state", "string", True, "", enum="particle_size_state"),
   F("pretreatment_raw", "string|null", False, "Drying, washing, grinding, as stated."),
   F("notes", "string|null", False, "")]),
 "catalysts": dict(pk="catalyst_id", desc="Catalysts / susceptors-with-catalytic-role as distinct entities (author label kept).", fields=[
   F("catalyst_id", "string", True, "e.g. C_HZSM5_P, C_BC_FE.", pattern=ID),
   F("paper_id", "string", True, "FK papers."),
   F("label_raw", "string", True, "Author label exactly (e.g. '10Fe/AC')."),
   F("catalyst_family", "string", True, "", enum="catalyst_family"),
   F("framework_or_support_raw", "string|null", False, ""),
   F("active_components_raw", "array|null", False, "Metals/oxides as stated.", items="string"),
   F("si_al_ratio_raw", "string|null", False, ""),
   F("origin_type", "string", True, "", enum="origin_type"),
   F("supplier_raw", "string|null", False, ""),
   F("preparation_raw", "string|null", False, "Source-bounded preparation summary; unstated steps stay out."),
   F("precursor_material_ids", "array|null", False, "FK materials with role CATALYST_PRECURSOR/SUPPORT/REAGENT.", items="string"),
   F("catalyst_state", "string", True, "", enum="catalyst_state"),
   F("functions", "array", True, "", items="catalyst_function"),
   F("notes", "string|null", False, "")]),
 "analytical_methods": dict(pk="method_id", desc="Analytical and gravimetric methods; settings only if stated.", fields=[
   F("method_id", "string", True, "e.g. AM_GCMS.", pattern=ID),
   F("paper_id", "string", True, "FK papers."),
   F("technique", "string", True, "", enum="technique"),
   F("technique_raw", "string", True, "As named in the paper."),
   F("instrument_raw", "string|null", False, "Make/model as stated, else NR."),
   F("target_phase", "string|null", False, "Main sample phase analysed.", enum="sample_phase"),
   F("sample_prep_raw", "string|null", False, "e.g. 'diluted in dichloromethane'."),
   F("quantification", "string", True, "", enum="quantification"),
   F("quantification_raw", "string|null", False, ""),
   F("settings_raw", "string|null", False, "Column, programme, carrier gas… only as stated."),
   F("standard_raw", "string|null", False, "ASTM/ISO standard cited."),
   F("notes", "string|null", False, "")]),
 "experiments": dict(pk="experiment_id", desc="ONE distinct condition configuration = ONE experiment. Never collapse sweeps.", fields=[
   F("experiment_id", "string", True, "paper_id + '-E' + 3 digits (+ optional letter), e.g. ZOU2022_133971-E004.", pattern=r"^[A-Z][A-Z0-9]+[0-9]{4}_[A-Za-z0-9]+-E[0-9]{3}[A-Z]?$"),
   F("paper_id", "string", True, "FK papers."),
   F("label_raw", "string|null", False, "Authors' run/sample label (e.g. 'B5P5-BC')."),
   F("experiment_type", "string", True, "", enum="experiment_type"),
   F("heating_mode", "string", True, "", enum="heating_mode"),
   F("heating_mode_raw", "string|null", False, ""),
   F("pyrolysis_mode", "string", True, "", enum="pyrolysis_mode"),
   F("reactor_type", "string", True, "", enum="reactor_type"),
   F("reactor_type_raw", "string|null", False, "Reactor description as stated."),
   F("reactor_scale", "string", True, "", enum="reactor_scale"),
   F("feed_mode", "string", True, "", enum="feed_mode"),
   F("is_copyrolysis", "boolean", True, "≥2 feedstock components intentionally co-fed."),
   F("is_catalytic", "boolean", True, ""),
   F("catalyst_contact", "string", True, "", enum="catalyst_contact"),
   F("atmosphere", "string", True, "", enum="atmosphere"),
   F("atmosphere_raw", "string|null", False, ""),
   F("series_tags", "array", False, "Sweeps this run belongs to (e.g. TEMPERATURE_SWEEP, BLEND_RATIO_SWEEP, CATALYST_TYPE_SWEEP).", items="string"),
   F("design_roles", "array", False, "", items="design_role"),
   F("nominal_group_id", "string|null", False, "Groups physical runs that share a nominal condition (e.g. multi-rate TGA)."),
   F("physical_run_status", "string", True, "", enum="physical_run_status"),
   F("alias_of", "string|null", False, "experiment_id this configuration aliases (SHARED_CONDITION_ALIAS)."),
   F("replicate_reporting", "string", True, "", enum="replicate_reporting"),
   F("n_replicates", "integer|null", False, ""),
   F("reuse_cycle", "integer|null", False, "0 = fresh catalyst; 1,2… = reuse cycles."),
   F("notes", "string|null", False, "")]),
 "experiment_materials": dict(pk="link_id", desc="Which materials were fed in each experiment, and in what fraction.", fields=[
   F("link_id", "string", True, "", pattern=ID),
   F("experiment_id", "string", True, "FK experiments."),
   F("material_id", "string", True, "FK materials."),
   F("link_role", "string", True, "", enum="link_role"),
   F("ratio_raw_text", "string|null", False, "Ratio exactly as printed (e.g. 'B:P = 1:1', '75:25')."),
   F("fraction", "number|null", True, "Component fraction of the FEED (0–1), excluding catalyst.", minimum=0, maximum=1),
   F("fraction_basis", "string", True, "", enum="fraction_basis"),
   F("fraction_state", "string", True, "", enum="fraction_state"),
   F("blend_group", "string|null", False, "For nested blends: name of the sub-blend this component sits in."),
   F("fraction_within_group", "number|null", False, "Fraction inside blend_group (0–1).", minimum=0, maximum=1),
   F("notes", "string|null", False, "")]),
 "experiment_catalysts": dict(pk="link_id", desc="Catalyst use per experiment, with explicit ratio semantics.", fields=[
   F("link_id", "string", True, "", pattern=ID),
   F("experiment_id", "string", True, "FK experiments."),
   F("catalyst_id", "string", True, "FK catalysts."),
   F("placement", "string", True, "", enum="placement"),
   F("loading_raw_text", "string|null", False, "Loading exactly as printed."),
   F("ratio_definition", "string", True, "What the printed ratio compares.", enum="ratio_definition"),
   F("ratio_value", "number|null", True, "Ratio number in the direction of ratio_definition, as reported (e.g. 4 for 'BC/feedstock = 4'; 0.3333 for FEED_TO_CATALYST 'feed:cat = 1:3')."),
   F("ratio_basis", "string", True, "Mass/molar/volume basis of the ratio; UNCLEAR if not stated.", enum="fraction_basis"),
   F("ratio_state", "string", True, "", enum="ratio_state"),
   F("catalyst_to_feed_mass_ratio", "number|null", True, "Normalised catalyst mass / feed mass. Filled ONLY when definition and mass basis are both explicit (or derived from reported masses)."),
   F("bed_order", "integer|null", False, "1 = first bed the vapours meet."),
   F("reuse_cycle", "integer|null", False, ""),
   F("notes", "string|null", False, "")]),
 "process_conditions": dict(pk="condition_id", desc="Operating conditions in long format: one row per parameter per experiment.", fields=[
   F("condition_id", "string", True, "", pattern=ID),
   F("experiment_id", "string", True, "FK experiments."),
   F("parameter", "string", True, "", enum="condition_parameter"),
   F("parameter_raw", "string|null", False, "Parameter name as the authors wrote it."),
   *Q,
   F("notes", "string|null", False, "")]),
 "observations": dict(pk="observation_id", desc="Every measured number about a run, a material or a catalyst. One canonical table — never duplicate a value elsewhere.", fields=[
   F("observation_id", "string", True, "", pattern=ID),
   F("paper_id", "string", True, "FK papers."),
   F("subject_type", "string", True, "", enum="subject_type"),
   F("subject_id", "string", True, "FK experiments / materials / catalysts."),
   F("observation_class", "string", True, "", enum="observation_class"),
   F("sample_phase", "string", True, "", enum="sample_phase"),
   F("property", "string", True, "Controlled token (YIELD, CONTENT, HHV, ULTIMATE_C…); new tokens allowed but flagged.", pattern=r"^[A-Z][A-Z0-9_]*$"),
   F("property_raw", "string", True, "Row/column/axis label as printed."),
   F("analyte_level", "string", True, "", enum="analyte_level"),
   F("analyte_raw", "string|null", False, "Compound/class name as printed."),
   F("analyte", "string|null", False, "Normalised analyte (H2, CO, benzene, MAHs, C8-C16…)."),
   F("class_definition_id", "string|null", False, "FK class_definitions when analyte is a paper-defined lump."),
   F("quantity_kind", "string", True, "", enum="quantity_kind"),
   F("basis", "string", True, "", enum="basis"),
   F("basis_raw", "string|null", False, "Basis wording as printed."),
   *Q,
   F("method_id", "string|null", False, "FK analytical_methods."),
   F("qualifiers", "array|null", False, "Extra context: [{name, value, unit}] e.g. conversion alpha, time on stream, TGA heating rate.", items="qualifier_obj"),
   F("observation_role", "string", True, "Physical observations only; counterfactuals/models go to derived_metrics.", enum="observation_role"),
   F("notes", "string|null", False, "")]),
 "derived_metrics": dict(pk="metric_id", desc="Counterfactuals, synergy values, model predictions — kept apart from physical observations.", fields=[
   F("metric_id", "string", True, "", pattern=ID),
   F("paper_id", "string", True, "FK papers."),
   F("metric_type", "string", True, "", enum="metric_type"),
   F("computed_by", "string", True, "", enum="computed_by"),
   F("target_experiment_id", "string|null", False, "Blend run the metric refers to."),
   F("parent_experiment_ids", "array|null", False, "Pure-feed runs used for expectations.", items="string"),
   F("target_property", "string", True, "e.g. 'YIELD:LIQUID_TOTAL', 'CONTENT:OIL_ORGANIC:AROMATICS'."),
   F("formula_raw", "string|null", False, "Formula as printed (typos preserved)."),
   *Q,
   F("notes", "string|null", False, "")]),
 "class_definitions": dict(pk="class_definition_id", desc="Paper-specific definitions of lumped classes (jet range, MAHs, 'hydrocarbons').", fields=[
   F("class_definition_id", "string", True, "", pattern=ID),
   F("paper_id", "string", True, "FK papers."),
   F("label_raw", "string", True, ""),
   F("definition_raw", "string", True, "Definition as stated; 'NR' if the paper never defines it."),
   F("normalized_label", "string|null", False, "e.g. JET_RANGE_C8_C16, MAH, PAH, PHENOLICS."),
   F("notes", "string|null", False, "")]),
 "source_conflicts": dict(pk="conflict_id", desc="Contradictions inside the source, preserved neutrally.", fields=[
   F("conflict_id", "string", True, "", pattern=ID),
   F("paper_id", "string", True, "FK papers."),
   F("conflict_type", "string", True, "", enum="conflict_type"),
   F("target_table", "string|null", False, "", enum="target_table"),
   F("target_ids", "array|null", False, "", items="string"),
   F("target_property", "string", True, ""),
   F("statements", "array", True, "[{location, verbatim, value_text}] — one per source statement.", items="statement_obj"),
   F("status", "string", True, "", enum="conflict_status"),
   F("adjudication_hypothesis", "string|null", False, "Optional, clearly separate from raw evidence."),
   F("notes", "string|null", False, "")]),
 "figure_ledger": dict(pk="figure_entry_id", desc="Every figure/panel that carries data, digitised or not.", fields=[
   F("figure_entry_id", "string", True, "", pattern=ID),
   F("paper_id", "string", True, "FK papers."),
   F("figure_label", "string", True, "e.g. 'Fig. 3a'."),
   F("content_raw", "string", True, "What is plotted (axes, series)."),
   F("is_quantitative", "boolean", True, ""),
   F("data_in_text_or_table", "string", True, "", enum="data_in_text_or_table"),
   F("digitization_status", "string", True, "", enum="digitization_status"),
   F("related_experiment_ids", "array|null", False, "", items="string"),
   F("notes", "string|null", False, "")]),
 "paper_claims": dict(pk="claim_id", desc="Headline claims (abstract/conclusion numbers) whose condition mapping must be checked.", fields=[
   F("claim_id", "string", True, "", pattern=ID),
   F("paper_id", "string", True, "FK papers."),
   F("claim_raw", "string", True, "Claim wording (short)."),
   F("location", "string", True, ""),
   F("status", "string", True, "", enum="claim_status"),
   F("observation_ids", "array|null", False, "", items="string"),
   F("notes", "string|null", False, "")]),
 "provenance": dict(pk="provenance_id", desc="Where each record/field came from. Every record in every table needs ≥1 row.", fields=[
   F("provenance_id", "string", True, "", pattern=ID),
   F("target_table", "string", True, "", enum="target_table"),
   F("target_id", "string", True, "PK of the target record."),
   F("target_field", "string", True, "'*' for the whole record, or a field name."),
   F("source_file_id", "string", True, "FK source_files."),
   F("page", "integer|null", True, "PDF page number (1-based, physical page of the file)."),
   F("section_raw", "string|null", False, "Section heading/number as printed."),
   F("locator", "string|null", False, "'Table 2', 'Fig. 5b', 'Eq. 3'."),
   F("row_label", "string|null", False, ""), F("column_label", "string|null", False, ""),
   F("evidence_type", "string", True, "", enum="evidence_type"),
   F("verbatim_text", "string|null", False, "Exact source text (≤ 300 chars). Required for VERBATIM_TEXT/CAPTION/TABLE_CELL. Internal use only — not redistributed."),
   F("extraction_method", "string", True, "", enum="extraction_method"),
   F("notes", "string|null", False, "")]),
 "qc_flags": dict(pk="flag_id", desc="Warnings and failures; never deletes data.", fields=[
   F("flag_id", "string", True, "", pattern=ID),
   F("target_table", "string", True, "Table name or 'package'."),
   F("target_id", "string", True, ""),
   F("flag_code", "string", True, "e.g. QC_BASIS_UNKNOWN, QC_SI_NOT_ACQUIRED, QC_FIGURE_ONLY_DATA.", pattern=r"^QC_[A-Z0-9_]+$"),
   F("severity", "string", True, "", enum="severity"),
   F("message", "string", True, ""),
   F("raised_by", "string", True, "", enum="raised_by"),
   F("status", "string", True, "", enum="flag_status"),
   F("resolution", "string|null", False, "")]),
}

PACKAGE_META = [
 F("schema_version", "string", True, "Must equal the schema file version."),
 F("protocol_version", "string", True, "e.g. 'PyroBench Master Protocol v1.0'."),
 F("paper_id", "string", True, "", pattern=PAPER_ID),
 F("extractor", "string", True, "Agent/model/person that produced the package."),
 F("extraction_date", "string", True, "ISO date."),
 F("disposition", "string", True, "", enum="disposition"),
 F("human_review_status", "string", True, "", enum="human_review_status"),
 F("change_log", "array", False, "[{date, change}]", items="changelog_obj"),
 F("notes", "string|null", False, ""),
]

SUBOBJECTS = {
 "qualifier_obj": {"type": "object", "required": ["name"], "additionalProperties": False,
   "properties": {"name": {"type": "string"}, "value": {"type": ["number", "string", "null"]}, "unit": {"type": ["string", "null"]}}},
 "statement_obj": {"type": "object", "required": ["location", "verbatim"], "additionalProperties": False,
   "properties": {"location": {"type": "string"}, "verbatim": {"type": "string"}, "value_text": {"type": ["string", "null"]}}},
 "changelog_obj": {"type": "object", "required": ["date", "change"], "additionalProperties": False,
   "properties": {"date": {"type": "string"}, "change": {"type": "string"}}},
}

# ----------------------------------------------------------------------------
# 3. Generators
# ----------------------------------------------------------------------------
def js_type(f):
    t = f["type"]
    types = t.split("|")
    out = {}
    jt = [("null" if x == "null" else x) for x in types]
    out["type"] = jt if len(jt) > 1 else jt[0]
    if f["enum"]:
        vals = list(V[f["enum"]].keys())
        if "null" in types: vals = vals + [None]
        out["enum"] = vals
    if f["pattern"]: out["pattern"] = f["pattern"]
    if f["minimum"] is not None: out["minimum"] = f["minimum"]
    if f["maximum"] is not None: out["maximum"] = f["maximum"]
    if "array" in types and f["items"]:
        it = f["items"]
        if it == "string": out["items"] = {"type": "string"}
        elif it in SUBOBJECTS: out["items"] = {"$ref": f"#/definitions/{it}"}
        elif it in V: out["items"] = {"type": "string", "enum": list(V[it].keys())}
    if f["desc"]: out["description"] = f["desc"]
    return out

def table_schema(fields):
    return {"type": "object", "additionalProperties": False,
            "required": [f["name"] for f in fields if f["req"]],
            "properties": {f["name"]: js_type(f) for f in fields}}

def build():
    os.makedirs(OUT, exist_ok=True)
    schema = {
      "$schema": "http://json-schema.org/draft-07/schema#",
      "$id": f"https://pyrobench.org/schema/{SCHEMA_VERSION}/paper_package.json",
      "title": f"PyroBench paper package v{SCHEMA_VERSION}",
      "description": "One JSON file per paper. Relational tables as arrays; IDs link tables. Generated by scripts/build_schema.py — do not edit by hand.",
      "type": "object", "additionalProperties": False,
      "required": ["package_meta"] + list(TABLES.keys()),
      "definitions": dict(SUBOBJECTS),
      "properties": {"package_meta": table_schema(PACKAGE_META)},
    }
    for t, spec in TABLES.items():
        schema["definitions"][t + "_row"] = table_schema(spec["fields"])
        schema["properties"][t] = {"type": "array", "description": spec["desc"], "items": {"$ref": f"#/definitions/{t}_row"}}
    schema["properties"]["papers"]["minItems"] = 1
    schema["properties"]["papers"]["maxItems"] = 1
    with open(os.path.join(OUT, f"pyrobench_schema_v{SCHEMA_VERSION[:3]}.json"), "w", encoding="utf-8") as fh:
        json.dump(schema, fh, indent=1, ensure_ascii=False)
    with open(os.path.join(OUT, f"controlled_vocabularies_v{SCHEMA_VERSION[:3]}.json"), "w", encoding="utf-8") as fh:
        json.dump({"schema_version": SCHEMA_VERSION, "vocabularies": V, "recommended_property_tokens": PROPERTY_TOKENS}, fh, indent=1, ensure_ascii=False)
    with open(os.path.join(OUT, f"table_headers_v{SCHEMA_VERSION[:3]}.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["table", "position", "field", "type", "required", "vocabulary"])
        for t, spec in TABLES.items():
            for i, f in enumerate(spec["fields"], 1):
                w.writerow([t, i, f["name"], f["type"], "Y" if f["req"] else "", f["enum"] or ""])
    # data dictionary
    L = [f"# PyroBench Data Dictionary — schema v{SCHEMA_VERSION}", "",
         "_Generated from `scripts/build_schema.py`. Do not edit by hand._", "",
         "**Unit of record:** one distinct experimental condition configuration = one `experiment_id`. "
         "Every number keeps its raw text, unit, basis and state; every record has provenance.", "",
         "## Tables", ""]
    L += [f"- **{t}** — {s['desc']}" for t, s in TABLES.items()]
    L += ["", "## package_meta", "", "| field | type | req | vocabulary | description |", "|---|---|---|---|---|"]
    L += [f"| {f['name']} | {f['type']} | {'Y' if f['req'] else ''} | {f['enum'] or ''} | {f['desc']} |" for f in PACKAGE_META]
    for t, s in TABLES.items():
        L += ["", f"## {t}", "", s["desc"], "", f"Primary key: `{s['pk']}`", "",
              "| field | type | req | vocabulary | description |", "|---|---|---|---|---|"]
        for f in s["fields"]:
            L.append(f"| {f['name']} | {f['type']} | {'Y' if f['req'] else ''} | {f['enum'] or f['items'] or ''} | {f['desc'].replace('|', '/')} |")
    L += ["", "## Controlled vocabularies", ""]
    for k, d in V.items():
        L.append(f"### {k}")
        L.append("")
        for tok, desc in d.items():
            L.append(f"- `{tok}`" + (f" — {desc}" if desc else ""))
        L.append("")
    L += ["### recommended property tokens (observations.property)", "", ", ".join(f"`{p}`" for p in PROPERTY_TOKENS), ""]
    with open(os.path.join(OUT, f"DATA_DICTIONARY_v{SCHEMA_VERSION[:3]}.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))
    print("written to", os.path.abspath(OUT))

if __name__ == "__main__":
    build()
