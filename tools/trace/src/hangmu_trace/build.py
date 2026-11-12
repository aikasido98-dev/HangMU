"""Register document built from the spec model: links, entries, YAML rendering."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Any

import yaml

from . import __version__, ids
from .register import (
    CHAPTER_02,
    SPEC_DIR,
    STATUS_PATH,
    Definition,
    Model,
    chapter_code,
    shorten,
)


@dataclass
class Links:
    hm_ac: dict[str, set[str]]
    ac_hm: dict[str, set[str]]
    ac_tc: dict[str, set[str]]
    tc_cov: dict[str, set[str]]
    hm_tc: dict[str, set[str]]
    inferred: set[tuple[str, str]]


def build_links(model: Model) -> Links:
    defined = set(model.defs)
    links = Links(
        defaultdict(set),
        defaultdict(set),
        defaultdict(set),
        defaultdict(set),
        defaultdict(set),
        set(),
    )
    for id_, definitions in model.defs.items():
        refs: set[str] = set()
        for d in definitions:
            if d.in_chapter or not d.overridden:
                refs |= d.refs
        refs &= defined
        kind = definitions[0].kind
        for ref in refs:
            rk = ids.kind_prefix(ref)
            if kind == "HM" and rk == "AC":
                links.hm_ac[id_].add(ref)
                links.ac_hm[ref].add(id_)
            elif kind == "AC" and rk == "HM":
                links.ac_hm[id_].add(ref)
                links.hm_ac[ref].add(id_)
            elif kind == "TC" and rk in ("AC", "HM"):
                links.tc_cov[id_].add(ref)
                if rk == "AC":
                    links.ac_tc[ref].add(id_)
                else:
                    links.hm_tc[ref].add(id_)
    for _tc, covered in links.tc_cov.items():
        acs = {c for c in covered if c.startswith("AC-")}
        hms = {c for c in covered if c.startswith("HM-")}
        for ac in acs:
            for hm in hms:
                if ac not in links.hm_ac[hm]:
                    links.inferred.add((hm, ac))
                links.hm_ac[hm].add(ac)
                links.ac_hm[ac].add(hm)
    return links


def _status(model: Model, id_: str, phase: str) -> tuple[str, int]:
    entry = model.status.get(id_) or model.status.get(f"phase:{phase}", {})
    return str(entry.get("status", "Draft")), int(entry.get("rev", 1))


def _also(model: Model, id_: str) -> list[dict[str, Any]]:
    primary = model.primary(id_)
    return [
        {"source": d.location, "overridden": d.overridden}
        for d in model.defs[id_]
        if d is not primary
    ]


def _decs(refs: set[str]) -> list[str]:
    return sorted(r for r in refs if r.startswith("DEC-"))


def build_register(model: Model, links: Links) -> dict[str, Any]:
    requirements: list[dict[str, Any]] = []
    for id_ in model.of_kind("HM"):
        p = model.primary(id_)
        status, rev = _status(model, id_, p.phase)
        tests = set(links.hm_tc.get(id_, set()))
        for ac in links.hm_ac.get(id_, set()):
            tests |= links.ac_tc.get(ac, set())
        entry: dict[str, Any] = {
            "id": id_,
            "module": p.module,
            "chapter": chapter_code(p.file),
            "source": p.location,
            "section": p.section,
            "summary": shorten(p.text, 320),
            "trace": shorten(p.sources, 160),
            "label": p.label,
            "phase": p.phase,
            "status": status,
            "rev": rev,
            "acceptance": sorted(links.hm_ac.get(id_, set()), key=ids.sort_key),
            "tests": sorted(tests, key=ids.sort_key),
            "decisions": _decs(p.refs),
        }
        if p.phase_note:
            entry["phase_note"] = p.phase_note
        if also := _also(model, id_):
            entry["also_defined_at"] = also
        requirements.append(entry)
    acceptance: list[dict[str, Any]] = []
    for id_ in model.of_kind("AC"):
        p = model.primary(id_)
        acceptance.append(
            {
                "id": id_,
                "module": p.module,
                "chapter": chapter_code(p.file),
                "source": p.location,
                "text": shorten(p.text, 420),
                "phase": p.phase,
                "requirements": sorted(links.ac_hm.get(id_, set()), key=ids.sort_key),
                "tests": sorted(links.ac_tc.get(id_, set()), key=ids.sort_key),
                **({"also_defined_at": also} if (also := _also(model, id_)) else {}),
            }
        )
    tests_out: list[dict[str, Any]] = []
    for id_ in model.of_kind("TC"):
        p = model.primary(id_)
        tests_out.append(
            {
                "id": id_,
                "module": p.module,
                "chapter": chapter_code(p.file),
                "source": p.location,
                "text": shorten(p.text, 320),
                "phase": p.phase,
                "covers": sorted(links.tc_cov.get(id_, set()), key=ids.sort_key),
                **({"also_defined_at": also} if (also := _also(model, id_)) else {}),
            }
        )
    screens: list[dict[str, Any]] = []
    for id_ in model.of_kind("SCREEN"):
        p = model.primary(id_)
        screens.append(
            {
                "id": id_,
                "module": p.module,
                "chapter": chapter_code(p.file),
                "source": p.location,
                "title": shorten(p.text, 200),
                "phase": p.phase,
                **({"also_defined_at": also} if (also := _also(model, id_)) else {}),
            }
        )
    chapters = []
    for rel in model.files:
        if "/chuong/" not in rel:
            continue
        counts = {
            k: sum(
                1
                for ds in model.defs.values()
                if model_primary_file(model, ds) == rel and ds[0].kind == k
            )
            for k in ("HM", "AC", "TC", "SCREEN")
        }
        title = model.headings[rel][0].text if model.headings[rel] else rel
        chapters.append(
            {
                "chapter": chapter_code(rel),
                "file": rel,
                "title": title,
                "requirements": counts["HM"],
                "acceptance_criteria": counts["AC"],
                "test_cases": counts["TC"],
                "screens": counts["SCREEN"],
            }
        )
    return {
        "meta": {
            "generator": f"hangmu-trace {__version__}",
            "source": SPEC_DIR.as_posix(),
            "spec_sha256": model.digest,
            "status_overlay": STATUS_PATH.as_posix(),
            "counts": {
                "requirements": len(requirements),
                "acceptance_criteria": len(acceptance),
                "test_cases": len(tests_out),
                "screens": len(screens),
                "decisions": len(model.decisions),
                "external_confirmations": len(model.confirmations),
            },
        },
        "chapters": chapters,
        "requirements": requirements,
        "acceptance_criteria": acceptance,
        "test_cases": tests_out,
        "screens": screens,
        "decisions": [
            {
                "id": d.id,
                "title": d.title,
                "source": f"{SPEC_DIR.as_posix()}/{CHAPTER_02}:{d.line}",
                "tags": list(d.tags),
            }
            for d in model.decisions
        ],
        "external_confirmations": [
            {
                "id": c.id,
                "source": f"{SPEC_DIR.as_posix()}/{CHAPTER_02}:{c.line}",
                "fields": dict(c.fields),
            }
            for c in model.confirmations
        ],
    }


def model_primary_file(model: Model, definitions: list[Definition]) -> str:
    return model.primary(definitions[0].id).file


def render_register(register: dict[str, Any]) -> str:
    head = (
        "# GENERATED by tools/trace (`just register`). Do not edit by hand.\n"
        "# Source of truth: docs/spec/v3. Status/rev overlay: docs/requirements/status.yaml.\n"
    )
    body = yaml.safe_dump(register, allow_unicode=True, sort_keys=False, width=4096)
    return head + body
