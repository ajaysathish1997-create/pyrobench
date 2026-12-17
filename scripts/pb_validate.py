#!/usr/bin/env python3
"""
pb_validate.py — PyroBench v1.0 package validator (non-destructive: reports, never edits).

Layers
  L1 structural   JSON Schema (draft-07)
  L2 referential  primary keys unique, every foreign key resolves, provenance targets exist
  L3 semantic     value-state rules, area% ≠ mass yield, units vs quantity kind, feed fractions,
                  catalytic/co-pyrolysis consistency, feedstock-role check, duplicate conditions
  L4 source oracle verbatim snippets and table-cell values checked against the PDF text layer
  D  diagnostics  mass-closure per experiment (QC only — never rebalances), coverage counts

Usage
  python pb_validate.py <package.json> [--schema schema/pyrobench_schema_v1.0.json]
                        [--text SF_MAIN=path/to/text_dir ...] [--out report.json]
  text_dir must contain p01.txt, p02.txt … (pdftotext -layout, one file per page).
"""
import json, sys, os, re, argparse, unicodedata, collections

HERE = os.path.dirname(os.path.abspath(__file__))
PK = {"papers": "paper_id", "source_files": "source_file_id", "materials": "material_id", "catalysts": "catalyst_id",
      "analytical_methods": "method_id", "experiments": "experiment_id", "experiment_materials": "link_id",
      "experiment_catalysts": "link_id", "process_conditions": "condition_id", "observations": "observation_id",
      "derived_metrics": "metric_id", "class_definitions": "class_definition_id", "source_conflicts": "conflict_id",
      "figure_ledger": "figure_entry_id", "paper_claims": "claim_id", "provenance": "provenance_id", "qc_flags": "flag_id"}
NEEDS_PROV_FAIL = ["materials", "catalysts", "analytical_methods", "experiments", "experiment_materials",
                   "experiment_catalysts", "process_conditions", "observations", "derived_metrics"]
NEEDS_PROV_WARN = ["papers", "source_files", "class_definitions", "source_conflicts", "figure_ledger", "paper_claims"]
VALUED = {"REPORTED", "DERIVED", "DIGITIZED_FROM_FIGURE"}
EMPTY = {"NR", "NA", "UNCLEAR", "REPORTED_NON_DETECT", "CONFLICT"}
PCT_UNITS = {"wt_pct", "pct", "vol_pct", "mol_pct", "area_pct"}
KIND_UNITS = {
 "MASS_YIELD": {"wt_pct", "pct", "g", "mg", "kg"},
 "SPECIFIC_GAS_YIELD": {"mL_per_g", "L_per_kg", "mmol_per_g", "mol_per_kg", "umol_per_g", "mmol_per_g_cat"},
 "GC_AREA_PERCENT": {"area_pct", "pct"}, "GC_RELATIVE_CONTENT_UNSPECIFIED": {"pct", "area_pct"},
 "ABSOLUTE_AREA_PER_MASS": {"au_per_mg"},
 "VOLUME_FRACTION": {"vol_pct", "pct"}, "MOLE_FRACTION": {"mol_pct", "pct"}, "MASS_FRACTION": {"wt_pct", "pct", "ppm"},
 "HEATING_VALUE": {"MJ_per_kg", "kJ_per_g"}, "DENSITY": {"g_per_mL", "kg_per_m3"}, "VISCOSITY": {"cP", "mPa_s", "mm2_per_s"},
 "SURFACE_AREA": {"m2_per_g"}, "PORE_VOLUME": {"cm3_per_g"}, "PORE_SIZE": {"nm", "angstrom"},
 "TEMPERATURE": {"degC", "K"}, "TIME": {"s", "min", "h"}, "ENERGY_PER_MOLE": {"kJ_per_mol"}, "PH": {"dimensionless"},
}
EXHAUSTIVE_PHASES = {"LIQUID_TOTAL", "OIL_ORGANIC", "AQUEOUS", "WATER", "WAX", "OIL_PLUS_WAX", "CHAR",
                     "SOLID_RESIDUE_TOTAL", "COKE", "GAS", "TAR"}


class R:
    def __init__(self):
        self.items = []
    def add(self, layer, sev, code, table, tid, msg):
        self.items.append(dict(layer=layer, severity=sev, code=code, table=table, id=tid, message=msg))


def norm(s, keep_hyphen=False):
    s = unicodedata.normalize("NFKC", s or "")
    rep = {"−": "-", "–": "-", "—": "-", "‐": "-", "‑": "-", "­": "", "◦": "°", "º": "°",
           "′": "'", "’": "'", "‘": "'", "“": '"', "”": '"', "″": '"', "×": "x", "∗": "*"}
    for a, b in rep.items():
        s = s.replace(a, b)
    s = s.lower()
    # line-break hyphens: removed (hyphenated words) or, in the keep_hyphen variant, kept (compound names like ZrBZ-BPE11)
    s = re.sub(r"(?<=\w)-[ \t]*\n\s*(?=\w)", "-" if keep_hyphen else "", s)
    return re.sub(r"\s+", "", s)


def load_text(spec):
    out = {}
    for item in spec or []:
        sf, d = item.split("=", 1)
        pages = {}
        for fn in sorted(os.listdir(d)):
            m = re.match(r"[pr](\d+)\.txt$", fn)   # p = layout text, r = reading-order text; both searched
            if m:
                with open(os.path.join(d, fn), encoding="utf-8", errors="replace") as fh:
                    k = int(m.group(1))
                    raw = fh.read()
                    n = norm(raw)
                    # third variant with every hyphen removed: pdftotext's reading-order mode silently drops
                    # line-break hyphens, so 'ZrBZ-BPE11' split across lines appears as 'ZrBZBPE11'
                    pages[k] = pages.get(k, "") + "\u0000" + n + "\u0000" + norm(raw, keep_hyphen=True) + "\u0000" + n.replace("-", "")
        out[sf] = pages
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("package")
    ap.add_argument("--schema", default=os.path.join(HERE, "..", "schema", "pyrobench_schema_v1.0.json"))
    ap.add_argument("--vocab", default=os.path.join(HERE, "..", "schema", "controlled_vocabularies_v1.0.json"))
    ap.add_argument("--text", nargs="*", default=[])
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    pkg = json.load(open(a.package, encoding="utf-8"))
    rep = R()

    # ---------------- L1 ----------------
    try:
        import jsonschema
        schema = json.load(open(a.schema, encoding="utf-8"))
        v = jsonschema.Draft7Validator(schema)
        for e in sorted(v.iter_errors(pkg), key=lambda e: list(e.path)):
            path = "/".join(str(p) for p in e.path)
            rep.add("L1", "FAIL", "SCHEMA", path.split("/")[0] if path else "package", path, e.message[:300])
    except ImportError:
        rep.add("L1", "WARN", "SCHEMA_SKIPPED", "package", "-", "jsonschema not installed")
    vocab = json.load(open(a.vocab, encoding="utf-8"))
    prop_tokens = set(vocab.get("recommended_property_tokens", []))

    pid = pkg.get("package_meta", {}).get("paper_id")
    T = {t: pkg.get(t, []) or [] for t in PK}
    idx = {}
    # ---------------- L2 ----------------
    for t, k in PK.items():
        seen = {}
        for r in T[t]:
            i = r.get(k)
            if i in seen:
                rep.add("L2", "FAIL", "DUPLICATE_ID", t, i, "primary key duplicated")
            seen[i] = r
        idx[t] = seen
    for t in PK:
        for r in T[t]:
            if "paper_id" in r and r["paper_id"] != pid:
                rep.add("L2", "FAIL", "PAPER_ID_MISMATCH", t, r.get(PK[t]), f"paper_id {r['paper_id']} ≠ {pid}")

    def fk(t, r, field, target, allow_none=True):
        val = r.get(field)
        vals = val if isinstance(val, list) else [val]
        for x in vals:
            if x is None:
                if not allow_none:
                    rep.add("L2", "FAIL", "FK_NULL", t, r.get(PK[t]), f"{field} is null")
                continue
            if x not in idx[target]:
                rep.add("L2", "FAIL", "FK_BROKEN", t, r.get(PK[t]), f"{field}={x} not in {target}")

    for r in T["source_files"]: fk("source_files", r, "paper_id", "papers", False)
    for r in T["catalysts"]: fk("catalysts", r, "precursor_material_ids", "materials")
    for r in T["experiments"]: fk("experiments", r, "alias_of", "experiments")
    for r in T["experiment_materials"]:
        fk("experiment_materials", r, "experiment_id", "experiments", False); fk("experiment_materials", r, "material_id", "materials", False)
    for r in T["experiment_catalysts"]:
        fk("experiment_catalysts", r, "experiment_id", "experiments", False); fk("experiment_catalysts", r, "catalyst_id", "catalysts", False)
    for r in T["process_conditions"]: fk("process_conditions", r, "experiment_id", "experiments", False)
    subj = {"EXPERIMENT": "experiments", "MATERIAL": "materials", "CATALYST": "catalysts"}
    all_ids = set()
    for t in PK:
        all_ids |= set(idx[t].keys())
    for r in T["observations"]:
        st = subj.get(r.get("subject_type"))
        if st and r.get("subject_id") not in idx[st]:
            rep.add("L2", "FAIL", "FK_BROKEN", "observations", r["observation_id"], f"subject {r.get('subject_id')} not in {st}")
        fk("observations", r, "method_id", "analytical_methods"); fk("observations", r, "class_definition_id", "class_definitions")
    for t in ["observations", "process_conditions", "derived_metrics"]:
        for r in T[t]:
            for x in r.get("derivation_inputs") or []:
                if x not in all_ids:
                    rep.add("L2", "FAIL", "FK_BROKEN", t, r[PK[t]], f"derivation input {x} not found")
    for r in T["derived_metrics"]:
        fk("derived_metrics", r, "target_experiment_id", "experiments"); fk("derived_metrics", r, "parent_experiment_ids", "experiments")
    for r in T["figure_ledger"]: fk("figure_ledger", r, "related_experiment_ids", "experiments")
    for r in T["paper_claims"]: fk("paper_claims", r, "observation_ids", "observations")
    for r in T["source_conflicts"]:
        if r.get("target_table") and r.get("target_ids"):
            for x in r["target_ids"]:
                if x not in idx.get(r["target_table"], {}):
                    rep.add("L2", "FAIL", "FK_BROKEN", "source_conflicts", r["conflict_id"], f"target {x} not in {r['target_table']}")
    prov_targets = collections.defaultdict(list)
    for r in T["provenance"]:
        tt, ti = r.get("target_table"), r.get("target_id")
        if tt not in idx or ti not in idx[tt]:
            rep.add("L2", "FAIL", "PROV_ORPHAN_TARGET", "provenance", r.get("provenance_id"), f"{tt}/{ti} does not exist")
        if r.get("source_file_id") not in idx["source_files"]:
            rep.add("L2", "FAIL", "PROV_ORPHAN_SOURCE", "provenance", r.get("provenance_id"), f"source {r.get('source_file_id')} unknown")
        prov_targets[(tt, ti)].append(r)
    for t in NEEDS_PROV_FAIL + NEEDS_PROV_WARN:
        for i in idx[t]:
            if (t, i) not in prov_targets:
                rep.add("L2", "FAIL" if t in NEEDS_PROV_FAIL else "WARN", "PROV_MISSING", t, i, "record has no provenance row")

    # ---------------- L3 ----------------
    # protocol rule 9: every CONFLICT value must be the target of a source_conflicts row
    conflict_targets = {i for c in T.get("source_conflicts", []) for i in (c.get("target_ids") or [])}
    for t in ("observations", "process_conditions", "derived_metrics"):
        for r in T.get(t, []):
            if r.get("value_state") == "CONFLICT" and r[PK[t]] not in conflict_targets:
                rep.add("L3", "FAIL", "CONFLICT_UNLINKED", t, r[PK[t]], "value_state CONFLICT but no source_conflicts row targets it")

    def qcheck(t, r):
        rid = r[PK[t]]
        st = r.get("value_state")
        has = (r.get("value") is not None or (r.get("value_min") is not None and r.get("value_max") is not None)
               or bool(r.get("value_category")))
        if st in VALUED and not has:
            rep.add("L3", "FAIL", "STATE_VALUE_MISSING", t, rid, f"state {st} but no value")
        if st in EMPTY and r.get("value") is not None:
            rep.add("L3", "FAIL", "STATE_VALUE_PRESENT", t, rid, f"state {st} but value={r.get('value')} (never code missing as a number)")
        if st in {"REPORTED", "DIGITIZED_FROM_FIGURE", "REPORTED_NON_DETECT"} and not r.get("value_text_raw"):
            rep.add("L3", "FAIL", "RAW_TEXT_MISSING", t, rid, "reported value needs value_text_raw")
        if st == "DERIVED" and not r.get("derivation_method"):
            rep.add("L3", "FAIL", "DERIVATION_MISSING", t, rid, "DERIVED needs derivation_method")
        if st == "DERIVED" and not (r.get("derivation_inputs") or r.get("derivation_formula")):
            rep.add("L3", "WARN", "DERIVATION_INPUTS_MISSING", t, rid, "DERIVED should list inputs or formula")
        if r.get("qualifier") == "RANGE" and (r.get("value_min") is None or r.get("value_max") is None):
            rep.add("L3", "FAIL", "RANGE_BOUNDS_MISSING", t, rid, "qualifier RANGE needs value_min and value_max")
        if st in VALUED and r.get("unit") is None and not r.get("value_category"):
            rep.add("L3", "WARN", "UNIT_MISSING", t, rid, "numeric value without unit token")
        if r.get("unc_value") is not None and not r.get("unc_type"):
            rep.add("L3", "FAIL", "UNC_TYPE_MISSING", t, rid, "uncertainty value without type")

    for t in ["process_conditions", "observations", "derived_metrics"]:
        for r in T[t]:
            qcheck(t, r)

    for r in T["observations"]:
        rid, k, u, c = r["observation_id"], r.get("quantity_kind"), r.get("unit"), r.get("observation_class")
        if k == "GC_AREA_PERCENT" and c != "PRODUCT_COMPOSITION":
            rep.add("L3", "FAIL", "AREA_PCT_NOT_COMPOSITION", "observations", rid, "GC area % stored outside PRODUCT_COMPOSITION")
        if k == "GC_AREA_PERCENT" and r.get("basis") not in {"TOTAL_IDENTIFIED_PEAK_AREA", "UNCLEAR"}:
            rep.add("L3", "FAIL", "AREA_PCT_BASIS", "observations", rid, "GC area % must have basis TOTAL_IDENTIFIED_PEAK_AREA/UNCLEAR")
        if k == "GC_RELATIVE_CONTENT_UNSPECIFIED" and c != "PRODUCT_COMPOSITION":
            rep.add("L3", "FAIL", "REL_CONTENT_NOT_COMPOSITION", "observations", rid, "GC relative content stored outside PRODUCT_COMPOSITION")
        if c == "PRODUCT_YIELD" and k in {"GC_AREA_PERCENT", "ABSOLUTE_AREA_PER_MASS", "GC_RELATIVE_CONTENT_UNSPECIFIED"}:
            rep.add("L3", "FAIL", "SEMIQUANT_AS_YIELD", "observations", rid, "semi-quantitative GC value stored as a product yield")
        if k == "MASS_YIELD" and r.get("basis") == "TOTAL_IDENTIFIED_PEAK_AREA":
            rep.add("L3", "FAIL", "YIELD_ON_AREA_BASIS", "observations", rid, "mass yield on peak-area basis")
        if k in KIND_UNITS and u and u not in KIND_UNITS[k]:
            rep.add("L3", "WARN", "UNIT_KIND_MISMATCH", "observations", rid, f"unit {u} unusual for {k}")
        if u in PCT_UNITS and r.get("value") is not None and not (0 <= r["value"] <= 100.5):
            rep.add("L3", "WARN", "PCT_OUT_OF_RANGE", "observations", rid, f"{r['value']} {u}")
        if r.get("property") and r["property"] not in prop_tokens:
            rep.add("L3", "WARN", "UNMAPPED_PROPERTY", "observations", rid, f"property token {r['property']} not in recommended list")
        if c == "PRODUCT_YIELD" and r.get("basis") == "UNCLEAR":
            rep.add("L3", "WARN", "BASIS_UNCLEAR", "observations", rid, "yield basis unclear")
        if r.get("subject_type") == "EXPERIMENT" and c in {"FEED_PROPERTY"}:
            rep.add("L3", "WARN", "FEED_PROPERTY_ON_EXPERIMENT", "observations", rid, "feed properties should attach to materials")

    mat = idx["materials"]
    links_by_exp = collections.defaultdict(list)
    for r in T["experiment_materials"]:
        links_by_exp[r["experiment_id"]].append(r)
        m = mat.get(r["material_id"])
        if m and r["link_role"] == "FEED_COMPONENT" and m["material_role"] != "EXPERIMENTAL_FEEDSTOCK":
            rep.add("L3", "FAIL", "FEED_ROLE_MISMATCH", "experiment_materials", r["link_id"],
                    f"{m['material_id']} has role {m['material_role']} but is linked as FEED_COMPONENT")
        if r.get("fraction_state") == "DERIVED" and not r.get("ratio_raw_text"):
            rep.add("L3", "WARN", "FRACTION_WITHOUT_RAW", "experiment_materials", r["link_id"], "derived fraction without ratio_raw_text")
    cats_by_exp = collections.defaultdict(list)
    for r in T["experiment_catalysts"]:
        cats_by_exp[r["experiment_id"]].append(r)
        if r["ratio_state"] in {"CONFLICT", "UNCLEAR", "NR", "NA"} and r.get("catalyst_to_feed_mass_ratio") is not None:
            rep.add("L3", "FAIL", "RATIO_STATE_VALUE", "experiment_catalysts", r["link_id"], "normalised ratio given although state is unclear/conflict/NR")
        if r.get("catalyst_to_feed_mass_ratio") is not None and r.get("ratio_basis") != "MASS":
            rep.add("L3", "FAIL", "RATIO_BASIS_ASSUMED", "experiment_catalysts", r["link_id"], "normalised MASS ratio filled but ratio_basis is not MASS")
        if r.get("ratio_value") is not None and r.get("ratio_basis") == "UNCLEAR":
            rep.add("L3", "WARN", "RATIO_BASIS_UNSTATED", "experiment_catalysts", r["link_id"], "ratio basis (mass/molar) not stated in source")
    conds_by_exp = collections.defaultdict(list)
    for r in T["process_conditions"]:
        conds_by_exp[r["experiment_id"]].append(r)
    sigs = collections.defaultdict(list)
    for e in T["experiments"]:
        eid = e["experiment_id"]
        feeds = [l for l in links_by_exp[eid] if l["link_role"] == "FEED_COMPONENT"]
        if not feeds:
            rep.add("L3", "FAIL", "NO_FEED", "experiments", eid, "experiment has no FEED_COMPONENT link")
        fr = [l["fraction"] for l in feeds]
        if feeds and all(x is not None for x in fr) and abs(sum(fr) - 1) > 0.02:
            rep.add("L3", "FAIL", "FRACTION_SUM", "experiments", eid, f"feed fractions sum to {sum(fr):.3f}")
        if e.get("is_copyrolysis") and len(feeds) < 2:
            rep.add("L3", "FAIL", "COPYRO_ONE_FEED", "experiments", eid, "is_copyrolysis but <2 feed components")
        if not e.get("is_copyrolysis") and len([l for l in feeds if (l["fraction"] or 0) > 0]) > 1:
            rep.add("L3", "FAIL", "BLEND_NOT_FLAGGED", "experiments", eid, "≥2 feed components but is_copyrolysis=false")
        if e.get("is_catalytic") and not cats_by_exp[eid]:
            rep.add("L3", "FAIL", "CATALYTIC_NO_LINK", "experiments", eid, "is_catalytic but no experiment_catalysts row")
        if not e.get("is_catalytic") and cats_by_exp[eid]:
            rep.add("L3", "FAIL", "LINK_NOT_CATALYTIC", "experiments", eid, "catalyst linked but is_catalytic=false")
        if e.get("physical_run_status") == "SHARED_CONDITION_ALIAS" and not e.get("alias_of"):
            rep.add("L3", "FAIL", "ALIAS_TARGET_MISSING", "experiments", eid, "SHARED_CONDITION_ALIAS needs alias_of")
        params = {c["parameter"] for c in conds_by_exp[eid]}
        if not params & {"TEMPERATURE_SETPOINT", "TEMPERATURE_MEASURED_SAMPLE", "TEMPERATURE_FINAL_TGA"}:
            rep.add("L3", "WARN", "NO_TEMPERATURE", "experiments", eid, "no temperature condition row (add one with NR if unreported)")
        sig = (e.get("experiment_type"), e.get("heating_mode"), e.get("reactor_type"),
               tuple(sorted((l["material_id"], l["fraction"]) for l in feeds)),
               tuple(sorted((c["catalyst_id"], c.get("ratio_definition"), c.get("ratio_value"), c["catalyst_to_feed_mass_ratio"], c.get("reuse_cycle")) for c in cats_by_exp[eid])),
               tuple(sorted((c["parameter"], c.get("value"), c.get("value_min"), c.get("unit")) for c in conds_by_exp[eid])))
        sigs[sig].append(eid)
    for s, ids in sigs.items():
        if len(ids) > 1:
            aliased = [i for i in ids if idx["experiments"][i].get("alias_of")]
            groups = {idx["experiments"][i].get("nominal_group_id") for i in ids}
            if len(groups) == 1 and None not in groups:
                continue   # declared replicates of one nominal condition
            if len(ids) - len(aliased) > 1:
                rep.add("L3", "WARN", "DUPLICATE_CONDITION", "experiments", ",".join(ids), "identical condition signature without alias_of")

    # ---------------- L4 source oracle ----------------
    texts = load_text(a.text)
    oracle = collections.Counter()
    if texts:
        for r in T["provenance"]:
            sf, pg, ev, vt = r.get("source_file_id"), r.get("page"), r.get("evidence_type"), r.get("verbatim_text")
            if ev in {"VERBATIM_TEXT", "CAPTION", "TABLE_CELL", "FIGURE_LABEL"}:
                if not vt:
                    rep.add("L4", "FAIL", "VERBATIM_MISSING", "provenance", r["provenance_id"], f"{ev} without verbatim_text"); continue
                if sf not in texts:
                    oracle["no_text_for_source"] += 1; continue
                nv = norm(vt)
                pages = texts[sf]
                if pg in pages and (nv in pages[pg] or nv.replace("-", "") in pages[pg]):
                    oracle["verbatim_ok"] += 1
                elif ev == "FIGURE_LABEL":
                    oracle["figure_label_unverifiable"] += 1   # labels are often raster; never search other pages
                elif any(nv in p for p in pages.values()):
                    oracle["verbatim_wrong_page"] += 1
                    rep.add("L4", "WARN", "VERBATIM_WRONG_PAGE", "provenance", r["provenance_id"], f"found, but not on page {pg}")
                else:
                    oracle["verbatim_fail"] += 1
                    rep.add("L4", "FAIL", "VERBATIM_NOT_IN_SOURCE", "provenance", r["provenance_id"], f"'{vt[:80]}' not found in text layer")
            if ev == "TABLE_CELL" and r.get("target_table") in {"observations", "process_conditions"} and sf in texts:
                tgt = idx[r["target_table"]].get(r["target_id"])
                raw = (tgt or {}).get("value_text_raw")
                if raw and pg in texts[sf]:
                    core = re.split(r"\s*[±]\s*", raw)[0]
                    if norm(core) in texts[sf][pg]:
                        oracle["cell_value_ok"] += 1
                    else:
                        oracle["cell_value_fail"] += 1
                        rep.add("L4", "WARN", "CELL_VALUE_NOT_ON_PAGE", r["target_table"], r["target_id"], f"'{raw}' not found on page {pg}")

    # value-in-evidence: a transcribed number must occur (numerically) in at least one of its own evidence snippets
    snippets = collections.defaultdict(list)
    for r in T["provenance"]:
        if r.get("evidence_type") in {"VERBATIM_TEXT", "TABLE_CELL", "FIGURE_LABEL"} and r.get("verbatim_text") \
                and r.get("target_table") in {"observations", "process_conditions", "derived_metrics"}:
            snippets[(r["target_table"], r["target_id"])].append(r["verbatim_text"])
    for (tt, ti), sn in snippets.items():
        tgt = idx[tt].get(ti)
        if not tgt or tgt.get("value") is None or tgt.get("value_state") != "REPORTED":
            continue
        val = float(tgt["value"])
        found = False
        for text in sn:
            t = unicodedata.normalize("NFKC", text).replace("\u2212", "-")
            nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", t)]
            if any(abs(n - abs(val)) < 1e-9 for n in nums) or (val == 0 and re.search(r"\b(zero|not detected|no )", t.lower())):
                found = True; break
        if found:
            oracle["value_in_evidence_ok"] += 1
        else:
            oracle["value_in_evidence_miss"] += 1
            rep.add("L4", "WARN", "VALUE_NOT_IN_EVIDENCE", tt, ti, f"value {tgt.get('value')} not found in any of its {len(sn)} evidence snippet(s)")

    # ---------------- diagnostics: mass closure ----------------
    closure = []
    yields = collections.defaultdict(list)
    for r in T["observations"]:
        if (r.get("observation_class") == "PRODUCT_YIELD" and r.get("quantity_kind") == "MASS_YIELD" and r.get("unit") in {"wt_pct", "pct"}
                and r.get("value_state") in VALUED and r.get("sample_phase") in EXHAUSTIVE_PHASES and r.get("analyte_level") == "BULK"
                and r.get("subject_type") == "EXPERIMENT"):
            yields[(r["subject_id"], r["basis"])].append(r)
    held = collections.defaultdict(set)   # phases whose value is held as CONFLICT (rule 9)
    for r in T["observations"]:
        if (r.get("observation_class") == "PRODUCT_YIELD" and r.get("value_state") == "CONFLICT"
                and r.get("sample_phase") in EXHAUSTIVE_PHASES and r.get("subject_type") == "EXPERIMENT"):
            held[(r["subject_id"], r["basis"])].add(r["sample_phase"])
    for key in held:
        yields.setdefault(key, [])
    for (eid, basis), rows in sorted(yields.items()):
        ph = {r["sample_phase"]: r for r in rows}
        for hp in held.get((eid, basis), ()):
            ph.setdefault(hp, {"sample_phase": hp, "value": None, "_held": True})
        use = dict(ph)
        if "LIQUID_TOTAL" in use:
            for p in ["OIL_ORGANIC", "AQUEOUS", "WATER"]: use.pop(p, None)
        if "OIL_PLUS_WAX" in use:
            for p in ["OIL_ORGANIC", "WAX"]: use.pop(p, None)
        if "SOLID_RESIDUE_TOTAL" in use:
            for p in ["CHAR", "COKE"]: use.pop(p, None)
        if any(r.get("_held") for r in use.values()):
            # a phase needed for closure is held as CONFLICT: do not substitute sub-phases or do arithmetic
            closure.append(dict(experiment_id=eid, basis=basis, phases=sorted(use), total=None, status="CONFLICT_HELD",
                                held_phases=sorted(p for p, r in use.items() if r.get("_held"))))
            continue
        has_l = any(p in use for p in ["LIQUID_TOTAL", "OIL_ORGANIC", "OIL_PLUS_WAX", "WAX", "AQUEOUS"])
        has_s = any(p in use for p in ["CHAR", "SOLID_RESIDUE_TOTAL", "COKE"])
        has_g = "GAS" in use
        tot = sum(r["value"] for r in use.values() if r.get("value") is not None)
        dep = any(r.get("determination") == "AUTHOR_BY_DIFFERENCE" or r.get("value_state") == "DERIVED" for r in use.values())
        if not (has_l and has_s and has_g):
            status = "INCOMPLETE_PHASES"
        elif dep:
            status = "NON_INDEPENDENT"
            if abs(tot - 100) > 0.5:
                status = "NON_INDEPENDENT_ARITHMETIC_ERROR"
                rep.add("D", "WARN", "BY_DIFFERENCE_SUM_NOT_100", "experiments", eid,
                        f"a by-difference yield set should sum to 100 but sums to {tot:.2f} ({', '.join(sorted(use))})")
        elif 95 <= tot <= 105:
            status = "PASS"
        elif 90 <= tot <= 110:
            status = "WARN"
        else:
            status = "REVIEW"
        closure.append(dict(experiment_id=eid, basis=basis, phases=sorted(use), total=round(tot, 3), status=status))
        if status in {"WARN", "REVIEW"}:
            rep.add("D", "WARN", "MASS_CLOSURE_" + status, "experiments", eid, f"sum {tot:.2f} on {basis} ({', '.join(sorted(use))})")

    # ---------------- summary ----------------
    counts = {t: len(T[t]) for t in PK}
    sev = collections.Counter(i["severity"] for i in rep.items)
    codes = collections.Counter((i["severity"], i["code"]) for i in rep.items)
    summary = dict(package=os.path.basename(a.package), paper_id=pid, counts=counts, severity=dict(sev),
                   by_code={f"{k[0]}:{k[1]}": v for k, v in sorted(codes.items())}, oracle=dict(oracle),
                   closure_status=dict(collections.Counter(c["status"] for c in closure)),
                   suggested_disposition="FAIL_BLOCKED" if sev.get("FAIL") else ("PASS_WITH_REVIEW" if sev.get("WARN") else "PASS"))
    out = dict(summary=summary, closure=closure, issues=rep.items)
    outp = a.out or os.path.join(os.path.dirname(os.path.abspath(a.package)), "validation_report.json")
    json.dump(out, open(outp, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(summary, indent=1, ensure_ascii=False))
    for i in rep.items:
        if i["severity"] == "FAIL":
            print("FAIL", i["layer"], i["code"], i["table"], i["id"], i["message"])
    return 1 if sev.get("FAIL") else 0


if __name__ == "__main__":
    sys.exit(main())
