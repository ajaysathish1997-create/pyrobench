"""
pb_builder.py — small helper for writing PyroBench v1.0 paper packages from a per-paper
build script (papers/<paper_id>/build_extraction.py). Keeps IDs consistent, fills optional
fields with None, and makes provenance a one-liner. Does not validate — run pb_validate.py.
"""
import json, datetime, hashlib, os

SCHEMA_VERSION = "1.0.0"
PROTOCOL = "PyroBench Master Research Protocol v1.0 (2026-09-27)"

TABLES = ["papers", "source_files", "materials", "catalysts", "analytical_methods", "experiments",
          "experiment_materials", "experiment_catalysts", "process_conditions", "observations",
          "derived_metrics", "class_definitions", "source_conflicts", "figure_ledger", "paper_claims",
          "provenance", "qc_flags"]

Q_DEFAULTS = dict(value_text_raw=None, value=None, value_min=None, value_max=None, value_category=None, qualifier="EQ",
                  unit_raw=None, unit=None, value_state="REPORTED", determination="NR",
                  unc_type=None, unc_value=None, unc_unit=None, n_replicates=None,
                  derivation_method=None, derivation_formula=None, derivation_inputs=None,
                  value_std=None, unit_std=None)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class Package:
    def __init__(self, paper_id, extractor):
        self.pid = paper_id
        self.d = {t: [] for t in TABLES}
        self.d["package_meta"] = dict(schema_version=SCHEMA_VERSION, protocol_version=PROTOCOL, paper_id=paper_id,
                                      extractor=extractor, extraction_date=datetime.date.today().isoformat(),
                                      disposition="PASS_WITH_REVIEW", human_review_status="UNREVIEWED",
                                      change_log=[], notes=None)
        self._n = {}
        self.default_sf = None

    # ---------- ids ----------
    def nid(self, prefix):
        self._n[prefix] = self._n.get(prefix, 0) + 1
        return f"{prefix}{self._n[prefix]:03d}"

    def eid(self, n, suffix=""):
        return f"{self.pid}-E{n:03d}{suffix}"

    # ---------- provenance ----------
    def prov(self, table, tid, page, ev="VERBATIM_TEXT", text=None, field="*", locator=None, row=None, col=None,
             section=None, sf=None, method="TEXT_LAYER", notes=None):
        self.d["provenance"].append(dict(provenance_id=self.nid("PV"), target_table=table, target_id=tid,
            target_field=field, source_file_id=sf or self.default_sf, page=page, section_raw=section, locator=locator,
            row_label=row, column_label=col, evidence_type=ev, verbatim_text=text, extraction_method=method, notes=notes))

    def _p(self, table, tid, src):
        """src: None | dict(page=..,ev=..,text=..,...) | list of such dicts"""
        if not src:
            return
        for s in (src if isinstance(src, list) else [src]):
            s = dict(s)
            page = s.pop("page")
            self.prov(table, tid, page, **s)

    # ---------- entities ----------
    def paper(self, src=None, **kw):
        row = dict(paper_id=self.pid, matrix_id=None, doi=None, title=None, authors=[], year=None, journal=None,
                   volume=None, issue=None, article_number_or_pages=None, publisher=None, study_class="A1_REACTOR",
                   slice_tags=[], si_status="UNKNOWN", is_review=False, notes=None)
        row.update(kw); self.d["papers"].append(row); self._p("papers", self.pid, src)

    def source_file(self, sfid, path, role="MAIN_ARTICLE", device_path=None, page_count=None, verified=True, note=None, sha=None, size=None):
        if os.path.exists(path) and sha and sha256(path) != sha:
            raise ValueError(f"{path}: SHA-256 differs from the recorded hash — wrong or modified file")
        row = dict(source_file_id=sfid, paper_id=self.pid, file_role=role, file_name=os.path.basename(device_path or path),
                   device_path=device_path, sha256=sha or sha256(path), size_bytes=size or os.path.getsize(path),
                   page_count=page_count, identity_verified=verified, identity_check_note=note)
        self.d["source_files"].append(row)
        if self.default_sf is None:
            self.default_sf = sfid
        self.prov("source_files", sfid, None, ev="DOCUMENT_FILE", sf=sfid, method="COMPUTED")

    def material(self, mid, src=None, **kw):
        row = dict(material_id=mid, paper_id=self.pid, material_role="EXPERIMENTAL_FEEDSTOCK", name_raw=None,
                   material_class="OTHER", polymer_type="NA", species_or_grade_raw=None, origin_type="NR", supplier_raw=None,
                   product_code_raw=None, particle_size_raw=None, particle_size_min_um=None, particle_size_max_um=None,
                   particle_size_state="NR", pretreatment_raw=None, notes=None)
        row.update(kw); self.d["materials"].append(row); self._p("materials", mid, src); return mid

    def catalyst(self, cid, src=None, **kw):
        row = dict(catalyst_id=cid, paper_id=self.pid, label_raw=None, catalyst_family="OTHER", framework_or_support_raw=None,
                   active_components_raw=None, si_al_ratio_raw=None, origin_type="NR", supplier_raw=None, preparation_raw=None,
                   precursor_material_ids=None, catalyst_state="FRESH", functions=["CATALYST"], notes=None)
        row.update(kw); self.d["catalysts"].append(row); self._p("catalysts", cid, src); return cid

    def method(self, mid, src=None, **kw):
        row = dict(method_id=mid, paper_id=self.pid, technique="OTHER", technique_raw=None, instrument_raw=None, target_phase=None,
                   sample_prep_raw=None, quantification="NR", quantification_raw=None, settings_raw=None, standard_raw=None, notes=None)
        row.update(kw); self.d["analytical_methods"].append(row); self._p("analytical_methods", mid, src); return mid

    def experiment(self, eid, src=None, **kw):
        row = dict(experiment_id=eid, paper_id=self.pid, label_raw=None, experiment_type="REACTOR", heating_mode="NR",
                   heating_mode_raw=None, pyrolysis_mode="NR", reactor_type="NR", reactor_type_raw=None, reactor_scale="LAB",
                   feed_mode="BATCH", is_copyrolysis=False, is_catalytic=False, catalyst_contact="NONE", atmosphere="NR",
                   atmosphere_raw=None, series_tags=[], design_roles=[], nominal_group_id=None,
                   physical_run_status="REPLICATE_STATUS_UNKNOWN", alias_of=None, replicate_reporting="NR",
                   n_replicates=None, reuse_cycle=None, notes=None)
        row.update(kw); self.d["experiments"].append(row); self._p("experiments", eid, src); return eid

    def feed(self, eid, mid, fraction, ratio_raw=None, basis="MASS", state="DERIVED", role="FEED_COMPONENT", src=None,
             group=None, within=None, notes=None):
        lid = self.nid("EM")
        self.d["experiment_materials"].append(dict(link_id=lid, experiment_id=eid, material_id=mid, link_role=role,
            ratio_raw_text=ratio_raw, fraction=fraction, fraction_basis=basis, fraction_state=state, blend_group=group,
            fraction_within_group=within, notes=notes))
        self._p("experiment_materials", lid, src); return lid

    def cat_link(self, eid, cid, placement, ratio_def, ratio_value, ratio_basis, ratio_state, norm_ratio=None,
                 loading_raw=None, src=None, bed_order=None, reuse=None, notes=None):
        lid = self.nid("EC")
        self.d["experiment_catalysts"].append(dict(link_id=lid, experiment_id=eid, catalyst_id=cid, placement=placement,
            loading_raw_text=loading_raw, ratio_definition=ratio_def, ratio_value=ratio_value, ratio_basis=ratio_basis,
            ratio_state=ratio_state, catalyst_to_feed_mass_ratio=norm_ratio, bed_order=bed_order, reuse_cycle=reuse, notes=notes))
        self._p("experiment_catalysts", lid, src); return lid

    def cond(self, eid, parameter, value=None, unit=None, raw=None, unit_raw=None, src=None, parameter_raw=None, notes=None, **q):
        cid = self.nid("PC")
        row = dict(condition_id=cid, experiment_id=eid, parameter=parameter, parameter_raw=parameter_raw)
        row.update(Q_DEFAULTS)
        row.update(dict(value=value, unit=unit, value_text_raw=raw if raw is not None else (None if value is None else f"{value:g}"),
                        unit_raw=unit_raw))
        row.update(q); row["notes"] = notes
        if value is None and row["value_min"] is None and row["value_state"] == "REPORTED":
            row["value_state"] = "NR"
        self.d["process_conditions"].append(row); self._p("process_conditions", cid, src); return cid

    def obs(self, subject_id, oclass, phase, prop, prop_raw, qkind, basis, value, unit, raw=None, unit_raw=None,
            subject_type="EXPERIMENT", analyte_level="BULK", analyte_raw=None, analyte=None, method=None, src=None,
            basis_raw=None, class_def=None, qualifiers=None, notes=None, **q):
        oid = self.nid("OB")
        row = dict(observation_id=oid, paper_id=self.pid, subject_type=subject_type, subject_id=subject_id,
                   observation_class=oclass, sample_phase=phase, property=prop, property_raw=prop_raw,
                   analyte_level=analyte_level, analyte_raw=analyte_raw, analyte=analyte, class_definition_id=class_def,
                   quantity_kind=qkind, basis=basis, basis_raw=basis_raw)
        row.update(Q_DEFAULTS)
        row.update(dict(value=value, unit=unit, unit_raw=unit_raw,
                        value_text_raw=raw if raw is not None else (None if value is None else f"{value:g}")))
        row.update(q)
        row.update(dict(method_id=method, qualifiers=qualifiers, observation_role="PHYSICAL_OBSERVATION", notes=notes))
        self.d["observations"].append(row); self._p("observations", oid, src); return oid

    def derived(self, metric_type, target_property, value, unit, computed_by="AUTHOR", target=None, parents=None,
                formula=None, raw=None, unit_raw=None, src=None, notes=None, **q):
        mid = self.nid("DM")
        row = dict(metric_id=mid, paper_id=self.pid, metric_type=metric_type, computed_by=computed_by,
                   target_experiment_id=target, parent_experiment_ids=parents, target_property=target_property, formula_raw=formula)
        row.update(Q_DEFAULTS)
        row.update(dict(value=value, unit=unit, unit_raw=unit_raw,
                        value_text_raw=raw if raw is not None else (None if value is None else f"{value:g}")))
        row.update(q); row["notes"] = notes
        self.d["derived_metrics"].append(row); self._p("derived_metrics", mid, src); return mid

    def class_def(self, cdid, label_raw, definition_raw, normalized=None, src=None, notes=None):
        self.d["class_definitions"].append(dict(class_definition_id=cdid, paper_id=self.pid, label_raw=label_raw,
            definition_raw=definition_raw, normalized_label=normalized, notes=notes))
        self._p("class_definitions", cdid, src); return cdid

    def conflict(self, ctype, target_property, statements, target_table=None, target_ids=None, hypothesis=None,
                 notes=None, pages=None, evs=None, methods=None, hold=None):
        """statements: [dict(location=..., verbatim=..., value_text=...)]; pages/evs/methods: one per statement.
        FIGURE_DIGITIZED statements describe geometry read from an unlabelled figure (never stored as a value).
        hold: observation ids whose value becomes CONFLICT (null) — protocol rule 9."""
        cid = self.nid("CF")
        self.d["source_conflicts"].append(dict(conflict_id=cid, paper_id=self.pid, conflict_type=ctype, target_table=target_table,
            target_ids=target_ids, target_property=target_property, statements=statements,
            status="UNRESOLVED_SOURCE_CONFLICT" if not hypothesis else "ADJUDICATION_HYPOTHESIS_RECORDED",
            adjudication_hypothesis=hypothesis, notes=notes))
        for i, s in enumerate(statements):
            pg = pages[i] if pages and i < len(pages) else None
            ev = evs[i] if evs and i < len(evs) else "VERBATIM_TEXT"
            m = methods[i] if methods and i < len(methods) and methods[i] else \
                ("MANUAL_READ" if ev in ("FIGURE_LABEL", "FIGURE_DIGITIZED") else "TEXT_LAYER")
            self.prov("source_conflicts", cid, pg, ev=ev, text=s["verbatim"], locator=s["location"], method=m)
        for oid in hold or []:
            self.hold_conflict(oid)
        return cid

    def hold_conflict(self, oid):
        """Protocol rule 9: the affected value becomes CONFLICT with a null value; value_text_raw keeps the printed text."""
        for row in self.d["observations"]:
            if row["observation_id"] == oid:
                row.update(value=None, value_min=None, value_max=None, value_std=None, value_state="CONFLICT")
                return oid
        raise KeyError(oid)

    def resolve_flag(self, flag_id, resolution, status="RESOLVED"):
        for row in self.d["qc_flags"]:
            if row["flag_id"] == flag_id:
                row.update(status=status, resolution=resolution)
                return flag_id
        raise KeyError(flag_id)

    def figure(self, label, content, quantitative=True, in_text="NO", status="PENDING_DIGITIZATION", related=None, page=None,
               caption=None, notes=None):
        fid = self.nid("FG")
        self.d["figure_ledger"].append(dict(figure_entry_id=fid, paper_id=self.pid, figure_label=label, content_raw=content,
            is_quantitative=quantitative, data_in_text_or_table=in_text, digitization_status=status,
            related_experiment_ids=related, notes=notes))
        self.prov("figure_ledger", fid, page, ev="CAPTION" if caption else "PARAPHRASED_CONTEXT", text=caption, locator=label)
        return fid

    def claim(self, text, location, status, obs_ids=None, page=None, verbatim=None, notes=None):
        cid = self.nid("CL")
        self.d["paper_claims"].append(dict(claim_id=cid, paper_id=self.pid, claim_raw=text, location=location, status=status,
                                           observation_ids=obs_ids, notes=notes))
        self.prov("paper_claims", cid, page, ev="VERBATIM_TEXT" if verbatim else "PARAPHRASED_CONTEXT", text=verbatim)
        return cid

    def flag(self, table, tid, code, severity, message, raised_by="EXTRACTOR", status="OPEN", resolution=None):
        fid = self.nid("QF")
        self.d["qc_flags"].append(dict(flag_id=fid, target_table=table, target_id=tid, flag_code=code,
            severity=severity, message=message, raised_by=raised_by, status=status, resolution=resolution))
        return fid

    # ---------- output ----------
    def save(self, path):
        out = {"package_meta": self.d["package_meta"]}
        for t in TABLES:
            out[t] = self.d[t]
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=1, ensure_ascii=False)
        print("saved", path, {t: len(self.d[t]) for t in TABLES if self.d[t]})
