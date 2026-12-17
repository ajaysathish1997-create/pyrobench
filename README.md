# PyroBench

**An open, experiment-level benchmark for pyrolysis and co-pyrolysis research.**

Image datasets with shared leaderboards gave computer vision a common yardstick. Pyrolysis research has nothing like that. Thousands of papers report yields and product compositions, but each uses its own conditions, bases and units. The numbers can't be compared across papers, and machine-learning models trained on them can't be checked fairly.

PyroBench turns published pyrolysis studies into a single structured, provenance-tracked database.

- **The unit of record is one experiment**, not one paper. Each distinct condition configuration counts separately: feed and blend ratio, catalyst, temperature, heating mode (including microwave) and reuse cycle.
- **Every number keeps its provenance:** page, table cell or text locator, value as printed, unit and basis.
- **Missing is never zero.** Unreported, unclear and conflicting values are recorded explicitly.
- **Composition is never mistaken for yield.** GC-MS area % is stored as composition, never as a mass yield.
- **Contradictions inside a paper are kept, not resolved silently.**

The goal is a shared dataset with fixed train and test splits, baseline models and a public leaderboard for predicting pyrolysis outcomes.

## Status

| Component | Status |
|---|---|
| Schema v1.0 (17 tables) | Frozen, 27 Sep 2026 |
| Validator (schema, keys, semantics, source-text oracle, mass-closure diagnostics) | Working |
| Exporter (CSV tables and a one-row-per-experiment ML view) | Working |
| Extracted data | Internal: 944 experiments from 54 papers (311 in the frozen v1.0 set, 633 machine-extracted candidates awaiting human review), plus rights checks. **Not released yet.** |
| Benchmark splits, baselines and leaderboard | Planned |

The first slice covers lab-scale biomass and plastic (co-)pyrolysis: catalytic and non-catalytic, conventional and microwave heating.

## What's in this repository

| Path | What it is |
|---|---|
| `docs/PROTOCOL.md` | The research protocol: rules, gates and the one-paper workflow |
| `docs/SCHEMA_CHANGELOG.md` | Schema decisions from v0.9 to v1.0, and the reason for each |
| `docs/EXTRACTION_PROMPT_v1.0.md` | The prompt used to extract one paper with an AI agent |
| `schema/pyrobench_schema_v1.0.json` | JSON Schema (draft-07) for one paper package |
| `schema/DATA_DICTIONARY_v1.0.md` | Every table and field |
| `schema/controlled_vocabularies_v1.0.json` | All controlled vocabularies |
| `schema/table_headers_v1.0.csv` | Field order for the CSV exports |
| `scripts/build_schema.py` | Single source of the schema: edit here, then regenerate |
| `scripts/pb_builder.py` | Helper library for writing a paper's extraction script |
| `scripts/pb_validate.py` | Validator. It reports problems and never edits data |
| `scripts/pb_export.py` | Stacks packages into CSV tables and `experiments_wide.csv` |

## Quick start

Requires Python 3.10+.

```bash
pip install jsonschema

# Regenerate the schema files after editing the specification
python scripts/build_schema.py schema

# Validate one paper package against its page text (pdftotext -layout, one file per page)
python scripts/pb_validate.py path/to/extraction.json \
  --schema schema/pyrobench_schema_v1.0.json \
  --vocab schema/controlled_vocabularies_v1.0.json \
  --text SF_MAIN=path/to/text_dir --out report.json

# Export all packages to CSV tables
python scripts/pb_export.py papers/*/extraction.json --out data
```

## How it's built

Papers are extracted by AI agents (Claude) following `docs/EXTRACTION_PROMPT_v1.0.md`. Each paper gets a reproducible `build_extraction.py` script, so a correction is a code change that can be reviewed and re-run. Every package must pass the validator with zero failures. The validator checks every quoted snippet against the paper's text layer, and a second reader audits every table and figure label. Final decisions on conflicts, rights and schema changes stay with the researcher.

## Data and rights

PyroBench publishes numbers, its own field labels, DOIs and locators. It does **not** redistribute PDFs, figures or long passages of paper text. Papers whose publishers reserve text-and-data-mining or AI-training rights are excluded. The data licence will be chosen at the first data release.

## Licence

The code, schema and documentation in this repository are released under the [MIT License](LICENSE). If you use PyroBench in your research, please cite this repository.

## Author

**Motepalli Ajay Sathish Kumar**, PhD researcher, Department of Fuels, Minerals and Metallurgical Engineering, IIT (ISM) Dhanbad
· [Google Scholar](https://scholar.google.com/citations?user=wy7vjCwAAAAJ) · [ORCID](https://orcid.org/0009-0002-0919-8685) · [LinkedIn](https://www.linkedin.com/in/ask-motepalli)
