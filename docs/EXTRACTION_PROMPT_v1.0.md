# PyroBench v1.0 — extraction prompt (copy into a new Claude/Cowork task)

You are extracting ONE pyrolysis paper into a PyroBench v1.0 package. Work inside
`Desktop/Pyrobench/v1.0/`. Read, in this order: `PyroBench_Master_Research_Protocol_v1.0.md`,
`schema/DATA_DICTIONARY_v1.0.md`, `docs/SCHEMA_CHANGELOG.md`, and one finished example
(`papers/MUNIYAPPAN2023_127652/build_extraction.py` for a table-rich paper, `papers/WANG2024_130711/…`
for figure labels and conflicts).

**Paper:** <Literature Matrix ID, DOI, file path>  ·  **SI files:** <paths or "none on disk">

## Steps
1. **Identity.** SHA-256 the PDF; confirm page-1 title, DOI and authors match the Literature Matrix row. If not, stop and report.
2. **Text.** `pdftotext -layout` per page → `papers/<PAPER_ID>/text/pNN.txt`, and plain `pdftotext` per page → `rNN.txt`. Render pages to PNG when you need to read tables or figures.
3. **Read the whole paper and SI.** List every experiment/condition configuration before extracting any result: feed and blend ratio, catalyst and loading, temperature, heating mode, reuse cycle, controls, replicates, aliases.
4. **Write `papers/<PAPER_ID>/build_extraction.py`** using `scripts/pb_builder.py` (same pattern as the examples). Rules:
   - Every number: `value_text_raw` exactly as printed, `unit_raw`, normalised `unit`, `quantity_kind`, `basis` (+ `basis_raw`), `value_state`, `determination`.
   - Gas or O by difference → `determination=AUTHOR_BY_DIFFERENCE`.
   - GC area% → `GC_AREA_PERCENT`; GC "content %" without a stated basis → `GC_RELATIVE_CONTENT_UNSPECIFIED`. Neither is ever a PRODUCT_YIELD.
   - Unreported parameters that matter (sample mass, heating rate, MW power, carrier flow) get an explicit NR condition row.
   - Ratios: store the printed definition, value and basis; fill `catalyst_to_feed_mass_ratio` only if definition AND mass basis are explicit.
   - Printed figure data labels → REPORTED with `FIGURE_LABEL` evidence; unlabelled bars → `figure_ledger` (PENDING_DIGITIZATION). Never estimate bar heights.
   - Contradictions → `P.conflict(..., hold=[obs_ids])` with verbatim statements; the held values become `value_state=CONFLICT`, value null. Follow the table in protocol §2a: arithmetic, definition and basis conflicts keep the printed value and add a QC flag; trend claims contradicted by the paper's own numbers go on a `paper_claims` note, not into `source_conflicts`.
   - Before closing the paper, hunt for contradictions you missed: the same quantity in the abstract, body, tables, figure labels and conclusions; sums and stated ratios against their parts; each text number against the figure it cites.
   - Headline numbers you cannot tie to one run → `P.claim(...)`.
   - Counterfactual/additive/synergy/model values → `P.derived(...)`.
   - Values quoted from other papers (comparison tables, "previous work") are never observations of this paper.
   - Verbatim evidence must be copied from the text layer exactly (the validator checks it).
5. **Run** `python build_extraction.py`, then
   `python ../../scripts/pb_validate.py extraction.json --schema ../../schema/pyrobench_schema_v1.0.json --vocab ../../schema/controlled_vocabularies_v1.0.json --text SF_MAIN=text`
   Fix every FAIL. Explain every WARN with a flag or a note.
6. **Second reading.** Re-read every figure label and table row against the rendered page (or ask a separate reviewer) and compare with the package. Sum checks: yields by difference = 100; donut/stacked labels ≈ 100.
7. **Log** the paper in `registry/extraction_log.csv` (experiments, observations, conflicts, SI status, disposition) and re-run `scripts/pb_export.py`.

Stop after this one paper and report: experiment count, observation count, conflicts, SI needed, figures queued, validator summary.
