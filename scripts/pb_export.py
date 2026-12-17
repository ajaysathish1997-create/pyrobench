#!/usr/bin/env python3
"""
pb_export.py — build the flat PyroBench tables from validated paper packages.

  python pb_export.py papers/*/extraction.json --out data

Writes
  data/raw_reported/<table>.csv      every table, all papers stacked (lists joined with ' | ', objects as JSON)
  data/views/experiments_wide.csv    one row per experiment: conditions + feed + catalyst + yields + gas composition
                                     (numbers only when value_state is REPORTED/DERIVED; CONFLICT/NR left blank and counted)
  data/views/dataset_summary.json    counts per paper and table

The wide view is a convenience for exploration and ML prototyping. It is DERIVED from the raw layer;
never edit it by hand and never treat it as the master record.
"""
import json, csv, os, sys, argparse, collections

TABLES = ["papers", "source_files", "materials", "catalysts", "analytical_methods", "experiments", "experiment_materials",
          "experiment_catalysts", "process_conditions", "observations", "derived_metrics", "class_definitions",
          "source_conflicts", "figure_ledger", "paper_claims", "provenance", "qc_flags"]
OK = {"REPORTED", "DERIVED"}
COND = {"TEMPERATURE_SETPOINT": "T_setpoint_C", "HEATING_RATE": "heating_rate", "HOLD_TIME": "hold_time_min",
        "REACTION_TIME_UNSPECIFIED": "reaction_time_min", "MICROWAVE_POWER": "mw_power_W", "SAMPLE_MASS_FEED": "feed_mass_g",
        "CARRIER_GAS_FLOW": "carrier_flow", "CATALYST_MASS": "catalyst_mass_g"}
PHASES = ["LIQUID_TOTAL", "OIL_ORGANIC", "AQUEOUS", "WAX", "OIL_PLUS_WAX", "CHAR", "SOLID_RESIDUE_TOTAL", "COKE", "GAS"]
GASES = ["H2", "CO", "CO2", "CH4", "CmHn"]


def cell(v):
    if isinstance(v, list):
        return " | ".join(json.dumps(x, ensure_ascii=False) if isinstance(x, dict) else str(x) for x in v)
    if isinstance(v, dict):
        return json.dumps(v, ensure_ascii=False)
    return "" if v is None else v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("packages", nargs="+")
    ap.add_argument("--out", default="data")
    a = ap.parse_args()
    pk = [json.load(open(p, encoding="utf-8")) for p in a.packages]
    os.makedirs(os.path.join(a.out, "raw_reported"), exist_ok=True)
    os.makedirs(os.path.join(a.out, "views"), exist_ok=True)
    for t in TABLES:
        rows = [dict(r, **({} if "paper_id" in r else {"paper_id": p["package_meta"]["paper_id"]})) for p in pk for r in p.get(t, [])]
        if not rows:
            continue
        cols = []
        for r in rows:
            for k in r:
                if k not in cols:
                    cols.append(k)
        with open(os.path.join(a.out, "raw_reported", f"{t}.csv"), "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            for r in rows:
                w.writerow({k: cell(r.get(k)) for k in cols})

    wide, summary = [], {}
    for p in pk:
        pid = p["package_meta"]["paper_id"]
        mats = {m["material_id"]: m for m in p["materials"]}
        cats = {c["catalyst_id"]: c for c in p["catalysts"]}
        conf_targets = collections.Counter()
        for c in p["source_conflicts"]:
            for t in c.get("target_ids") or []:
                conf_targets[t] += 1
        obs_by = collections.defaultdict(list)
        for o in p["observations"]:
            if o["subject_type"] == "EXPERIMENT":
                obs_by[o["subject_id"]].append(o)
        for e in p["experiments"]:
            eid = e["experiment_id"]
            r = collections.OrderedDict(paper_id=pid, experiment_id=eid, label=e["label_raw"], experiment_type=e["experiment_type"],
                heating_mode=e["heating_mode"], reactor_type=e["reactor_type"], pyrolysis_mode=e["pyrolysis_mode"],
                is_copyrolysis=e["is_copyrolysis"], is_catalytic=e["is_catalytic"], catalyst_contact=e["catalyst_contact"],
                atmosphere=e["atmosphere"], series=" | ".join(e.get("series_tags") or []), reuse_cycle=e.get("reuse_cycle"),
                n_replicates=e.get("n_replicates"))
            feeds = [l for l in p["experiment_materials"] if l["experiment_id"] == eid and l["link_role"] == "FEED_COMPONENT"]
            bio = [l for l in feeds if mats[l["material_id"]]["material_class"].startswith("BIOMASS")]
            pla = [l for l in feeds if mats[l["material_id"]]["material_class"] in ("PLASTIC", "E_WASTE_PLASTIC", "TYRE_RUBBER")]
            r["biomass"] = " + ".join(mats[l["material_id"]]["name_raw"] for l in bio)
            r["biomass_class"] = " + ".join(mats[l["material_id"]]["material_class"] for l in bio)
            r["plastic"] = " + ".join(mats[l["material_id"]]["name_raw"] for l in pla)
            r["polymer_type"] = " + ".join(mats[l["material_id"]]["polymer_type"] for l in pla)
            fr = [l["fraction"] for l in pla]
            r["plastic_fraction"] = sum(fr) if pla and all(x is not None for x in fr) else ("" if pla else 0.0)
            r["fraction_state"] = " | ".join(sorted({l["fraction_state"] for l in feeds}))
            cl = [l for l in p["experiment_catalysts"] if l["experiment_id"] == eid]
            r["catalyst"] = " + ".join(cats[l["catalyst_id"]]["label_raw"] for l in cl)
            r["catalyst_family"] = " + ".join(cats[l["catalyst_id"]]["catalyst_family"] for l in cl)
            r["cat_ratio_definition"] = " | ".join(l["ratio_definition"] for l in cl)
            r["cat_ratio_value"] = cl[0]["ratio_value"] if len(cl) == 1 else ""
            r["cat_ratio_basis"] = " | ".join(l["ratio_basis"] for l in cl)
            r["cat_to_feed_mass_ratio"] = cl[0]["catalyst_to_feed_mass_ratio"] if len(cl) == 1 else ""
            for c in p["process_conditions"]:
                if c["experiment_id"] == eid and c["parameter"] in COND:
                    col = COND[c["parameter"]]
                    r[col] = c["value"] if c["value_state"] in OK else ""
                    if c["parameter"] in ("HEATING_RATE", "CARRIER_GAS_FLOW") and c["value_state"] in OK:
                        r[col + "_unit"] = c["unit"]
            n_conf = 0
            for ph in PHASES:
                hits = [o for o in obs_by[eid] if o["observation_class"] == "PRODUCT_YIELD" and o["sample_phase"] == ph
                        and o["quantity_kind"] == "MASS_YIELD" and o["analyte_level"] == "BULK"]
                if hits:
                    o = hits[0]
                    r[f"yield_{ph.lower()}_wt"] = o["value"] if o["value_state"] in OK else ""
                    if o["value_state"] == "CONFLICT":
                        n_conf += 1
                    if ph == "GAS":
                        r["gas_by_difference"] = o["determination"] == "AUTHOR_BY_DIFFERENCE"
                    r["yield_basis"] = o["basis"]
            for g in GASES:
                hits = [o for o in obs_by[eid] if o["sample_phase"] == "GAS" and o["analyte"] == g and o["quantity_kind"] == "VOLUME_FRACTION"]
                if hits:
                    r[f"gas_{g}_vol"] = hits[0]["value"] if hits[0]["value_state"] in OK else ""
            r["n_observations"] = len(obs_by[eid])
            r["n_conflicted_values"] = n_conf + sum(1 for o in obs_by[eid] if o["value_state"] == "CONFLICT" and o["observation_class"] != "PRODUCT_YIELD")
            r["n_conflict_records_touching"] = conf_targets[eid] + sum(conf_targets[o["observation_id"]] for o in obs_by[eid])
            wide.append(r)
        summary[pid] = {t: len(p.get(t, [])) for t in TABLES}
        summary[pid]["disposition"] = p["package_meta"]["disposition"]
    order = ["paper_id", "experiment_id", "label", "experiment_type", "heating_mode", "reactor_type", "pyrolysis_mode", "is_copyrolysis",
             "is_catalytic", "catalyst_contact", "atmosphere", "series", "reuse_cycle", "n_replicates", "biomass", "biomass_class", "plastic",
             "polymer_type", "plastic_fraction", "fraction_state", "catalyst", "catalyst_family", "cat_ratio_definition", "cat_ratio_value",
             "cat_ratio_basis", "cat_to_feed_mass_ratio"] + list(dict.fromkeys(COND.values())) + ["heating_rate_unit", "carrier_flow_unit"] + \
            [f"yield_{ph.lower()}_wt" for ph in PHASES] + ["yield_basis", "gas_by_difference"] + [f"gas_{g}_vol" for g in GASES] + \
            ["n_observations", "n_conflicted_values", "n_conflict_records_touching"]
    present = {k for r in wide for k in r}
    cols = [c for c in order if c in present] + sorted(present - set(order))
    with open(os.path.join(a.out, "views", "experiments_wide.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in wide:
            w.writerow({k: cell(r.get(k)) for k in cols})
    tot = {t: sum(s[t] for s in summary.values()) for t in TABLES}
    json.dump({"papers": summary, "totals": tot}, open(os.path.join(a.out, "views", "dataset_summary.json"), "w"), indent=1)
    print(json.dumps(tot))


if __name__ == "__main__":
    main()
