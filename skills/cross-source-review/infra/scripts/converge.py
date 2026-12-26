#!/usr/bin/env python3
"""converge.py — deterministic convergence-policy engine for cross-source-review (CSR-I4).

PURE POLICY ENGINE — NO LLM CALLS. The orchestrator runs the legs (the same-family doc-reviewer
agent + the different-family hetero_doc_review.py substrate) and feeds each round's findings to this
engine, which reconciles + judges substantive-convergence + emits the convergence-record.

Authority chain: docs/proposal.md §3 (convergence POLICY + per-round reconciliation table +
pluggable seams), §9 Q3 (convergence-record schema); docs/iteration-plan.md §CSR-I4 (Goal /
Deliverables / Done-when — BOTH prongs + pluggable seam); infra/schemas/
convergence-record.schema.json (the output contract — must emit a schema-valid record);
infra/schemas/doc-findings.schema.json (each leg's finding shape).

Self-contained (workspace rule 7): pure stdlib + jsonschema (when available) for
validation. No imports from pd's loop_state or any shared lib (proposal Q3 — the doc
domain does NOT drive pd's loop_state state machine; field NAMES are aligned for
Phase-B map-ability only).

Graceful-skip (workspace rules 1 + 3 — tests skip when external tools absent; never
fake a green gate): when jsonschema is NOT importable, the pluggable-seam
findings-schema validation + the convergence-record schema validation are SKIPPED
with an honest coverage note in the emitted record; the CORE reconciliation +
substantive-convergence judgment (which do NOT need jsonschema) still run. This
mirrors the HAVE_JSONSCHEMA pattern in converge_fixtures/verify.py and the
token-skip in dogfood.py. Install jsonschema (or run under
`uv run --with jsonschema ...`) for full pluggable-seam + record validation.

==============================================================================
POLICY (proposal §3, implemented EXACTLY):
  Per-round reconciliation (the §3 table):
    - combined findings = same_findings + (hetero_findings if NOT hetero_degraded else [])
      — when different-family DEGRADED, the leg contributed nothing; the same-family primary stands
      (degraded flag persisted for the coverage trail).
    - a finding is a BLOCKER iff severity == "blocker".
    - evidence gate: a Blocker whose evidence carries NO verbatim quote (a
      >=30-char whitespace-normalized window of the artifact/authority text)
      and no http(s) URL marker is downgraded to warning (evidence suffix +
      coverage note) BEFORE blocker-counting — a gated finding never counts as
      a Blocker. Inoperative (no downgrade, disclosed in coverage) when neither
      text is readable (docs/context-governance-adr.md).
    - new_blockers = blockers whose defect_id did NOT appear in any PRIOR round's blocker
      set (de-dup by defect_id across the whole run).
    - round.blockers = count of new_blockers this round.
    - round.verdict = "rewrite" if new_blockers else "pass".
      (The schema's third verdict — "adversarial-stalemate" — is reserved for the
      orchestrator layer, which makes the persistent-disagreement semantic call across
      rounds; a pure policy engine cannot derive it from one round's findings alone.)
  Run-level substantive-convergence (BOTH prongs):
    - prong_b (no-new-Blocker): the last >=2 rounds each had 0 new_blockers
      (and at least 2 rounds exist).
    - prong_a (core-claims-coverage): every entry in core_claims appears in the union of
      core_claims_covered across all rounds. Empty core_claims → prong_a vacuously true
      (the doc declared no explicit core-claim set — declared honestly in coverage).
    - substantive_converged = prong_a AND prong_b.
    - stalemate = (NOT substantive_converged) AND (len(rounds) >= cap)
      — cap-hit escalates to the human, never silent-pick (pd ADR #40 (e)).
    - rightness = "human_confirm_required" (constant — outcome-axis isolation; a green
      process axis NEVER changes this constant — the skill does not judge whether the
      doc is right).
    - coverage = honest notes (rule 3 — never silent):
        * per degraded round: "round N different-family degraded[: <subtype>]"
        * "core-claims-coverage: <covered>/<total>" when core_claims non-empty
        * "cap=<cap>, rounds=<n>" always

PLUGGABLE SEAM (proposal §3 — cheap thing Phase A MUST get right):
  --findings-schema validates EACH input finding against the given schema's $defs/finding
  subshape (default doc-findings.schema.json). A future code-shaped caller passes a schema
  whose $defs/finding is the violation-log shape. A finding that fails validation is
  REJECTED with a clear error (rule 3 — never silently accept malformed input; the CSR-I5
  findings shape-contract gate builds on this).
==============================================================================

Exit codes: 0 = clean record emitted (pass OR rewrite-due-to-blocker — the engine
succeeded); 1 = policy/contract violation (malformed finding, invalid run shape,
record failed schema validation); 2 = argument/IO error.
"""

import argparse
import importlib.util
import json
import os
import re
import sys

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

SCHEMAS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "schemas")
DEFAULT_FINDINGS_SCHEMA = os.path.join(SCHEMAS_DIR, "doc-findings.schema.json")
CONVERGENCE_RECORD_SCHEMA = os.path.join(SCHEMAS_DIR, "convergence-record.schema.json")

# Caps by artifact size (proposal §3; pd ADR #40 (d) for the short default; the long-doc
# cap=5–7 is doc-specific, measured in hetero-long-doc-review-convergence).
CAP_DEFAULT_SHORT = 2
CAP_DEFAULT_LONG = 7

RIGHTNESS = "human_confirm_required"

# jsonschema availability flag WITHOUT a top-level jsonschema import that would crash
# under bare python3 (workspace rule 1: tests skip when external tools absent; rule 3:
# never fake a green gate). The actual import is local to build_record (provably bound
# at the use site — Pyright-friendly). Mirrors converge_fixtures/verify.py.
HAVE_JSONSCHEMA = importlib.util.find_spec("jsonschema") is not None

# Coverage note emitted when the pluggable-seam schema-validation is skipped because
# jsonschema is absent (rule 1 + rule 3 — declared in the record, never faked).
SKIP_FINDINGS_VALIDATION_NOTE = (
    "findings-schema validation skipped: jsonschema absent "
    "(rule 1 — install jsonschema for full pluggable-seam validation)"
)

# Evidence gate (docs/context-governance-adr.md): makes the schema's "A Blocker
# with no quote is downgraded" promise real. A Blocker passes when its evidence
# contains a whitespace-normalized >=_MIN_QUOTE_SPAN-char window of the artifact
# or authority text, OR an http(s) URL marker; otherwise severity -> warning
# with an evidence suffix + a coverage note. The downgrade direction is
# CONSERVATIVE — a gated finding can never block. When NEITHER text is readable
# the gate is INOPERATIVE: it downgrades nothing and discloses that in the
# coverage notes (rule 3 — a downgrade without the ability to verify quotes
# would itself be a guess, rule 4).
_MIN_QUOTE_SPAN = 30  # normalized chars; shorter spans match trivially (ids)
_URL_RE = re.compile(r"https?://\S+")
_EVIDENCE_GATE_SUFFIX = (
    " [evidence-gate: blocker->warning — evidence carries no verbatim quote "
    "(>=30-char normalized window) matching artifact/authority, and no URL "
    "marker]"
)


class ConvergeError(Exception):
    """Raised when the engine cannot produce an honest record (malformed finding,
    invalid run shape). The caller surfaces the message verbatim — never silent (rule 3)."""


def _load_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except UnicodeDecodeError as exc:
        raise ConvergeError(f"file is not valid UTF-8: {path}") from exc
    except FileNotFoundError:
        raise
    except OSError as exc:
        raise ConvergeError(f"file unreadable: {path}: {exc}") from exc


def _read_gate_text(raw, base_dir):
    """Read + normalize one evidence-gate text (artifact or authority).

    Paths resolve ABSOLUTE or relative to base_dir (the run.json's directory —
    deterministic regardless of the invoker's cwd; no cwd fallback). Returns
    the whitespace-normalized text, or None when absent/unreadable/empty (the
    gate then degrades honestly — see _evidence_gate).
    """
    if not raw or not isinstance(raw, str):
        return None
    path = raw if os.path.isabs(raw) else os.path.join(base_dir, raw)
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except (OSError, UnicodeDecodeError):
        return None
    normalized = _normalize_ws(text)
    return normalized if normalized else None


def _resolve_finding_schema(schema_obj):
    """Return the root findings schema plus optional finding sub-schema path."""
    if not isinstance(schema_obj, dict):
        raise ConvergeError("findings schema must be a JSON object")
    defs_candidates = []
    for key in ("$defs", "definitions"):
        value = schema_obj.get(key)
        if value is not None:
            if not isinstance(value, dict):
                raise ConvergeError(f"findings schema {key} must be an object")
            defs_candidates.append(value)
    for defs in defs_candidates:
        if "finding" in defs:
            return {"root": schema_obj, "finding": defs["finding"]}
    return {"root": schema_obj, "finding": schema_obj}


def _format_validation_error(err):
    """Render a jsonschema ValidationError as a concise readable message."""
    loc = "/".join(str(p) for p in err.absolute_path) or "<root>"
    return f"{loc}: {err.message}"


def _validate_findings(findings, finding_schema, validator_cls):
    """Validate each input finding against the per-finding schema. Returns a list of
    error messages (empty if all valid). A finding that fails validation is REJECTED —
    the caller surfaces a clear error (rule 3 — never silently accept malformed input).

    Validates BOTH legs' findings uniformly, including a degraded leg's findings: the
    degraded flag means hetero CONTRIBUTED NOTHING to reconciliation, but if findings
    are present they must still be schema-valid (a degraded round returning garbage is
    still a contract violation worth surfacing, not masking).
    """
    if not isinstance(finding_schema, dict) or "root" not in finding_schema:
        raise ConvergeError("findings schema must be a JSON object")
    root = finding_schema["root"]
    target = finding_schema["finding"]
    try:
        validator_cls.check_schema(root)
        root_validator = validator_cls(root)
        validator = (
            root_validator if target is root else root_validator.evolve(schema=target)
        )

        # Resolve every local $ref independently of findings count.
        # Skip literal data keywords (const/enum/default/examples) and switch
        # resolver scope for nested $id resources.
        from referencing import Resource
        from referencing.jsonschema import DRAFT202012

        def walk_refs(node, resolver):
            if isinstance(node, dict):
                if isinstance(node.get("$id"), str):
                    resolver = resolver.in_subresource(
                        Resource.from_contents(node, default_specification=DRAFT202012)
                    )
                if isinstance(node.get("$ref"), str):
                    resolver.lookup(node["$ref"])
                for key, value in node.items():
                    if key in ("const", "enum", "default", "examples"):
                        continue
                    walk_refs(value, resolver)
            elif isinstance(node, list):
                for value in node:
                    walk_refs(value, resolver)

        walk_refs(root, root_validator._resolver)
        list(validator.iter_errors({}))
    except Exception as exc:
        raise ConvergeError(f"findings schema invalid: {exc}") from exc
    errors = []
    for i, f in enumerate(findings):
        if not isinstance(f, dict):
            errors.append(f"finding[{i}] is not a JSON object")
            continue
        try:
            errs = sorted(validator.iter_errors(f), key=lambda e: list(e.absolute_path))
        except Exception as exc:
            raise ConvergeError(f"findings schema invalid: {exc}") from exc
        if errs:
            msg = "; ".join(_format_validation_error(e) for e in errs)
            errors.append(f"finding[{i}] ({f.get('defect_id', '?')}): {msg}")
    return errors


def _blocker_ids(findings):
    """Return the set of defect_ids of blocker-severity findings."""
    return {f.get("defect_id") for f in findings if f.get("severity") == "blocker"}


def _normalize_ws(text):
    """Collapse all whitespace runs to single spaces (quote-matching basis)."""
    return " ".join(text.split())


def _has_window_match(evidence_norm, body_norm):
    """True when any _MIN_QUOTE_SPAN-char window of evidence appears in body."""
    if len(evidence_norm) < _MIN_QUOTE_SPAN:
        return False
    for i in range(len(evidence_norm) - _MIN_QUOTE_SPAN + 1):
        if evidence_norm[i : i + _MIN_QUOTE_SPAN] in body_norm:
            return True
    return False


def _evidence_gate(findings, artifact_norm, authority_norm):
    """Downgrade Blockers whose evidence carries no verifiable quote. MUTATES.

    A Blocker passes when its evidence contains a whitespace-normalized
    >=_MIN_QUOTE_SPAN-char window of the artifact or authority text, OR an
    http(s) URL marker; otherwise severity -> warning + the gate suffix on the
    evidence (auditable in the record's embedded findings).

    Returns (downgraded_ids, operative). operative=False when NEITHER text is
    readable — the gate then downgrades NOTHING (it cannot verify quotes;
    rule 4: that downgrade would itself be a guess).
    """
    if artifact_norm is None and authority_norm is None:
        return [], False
    downgraded = []
    for f in findings:
        if not isinstance(f, dict) or f.get("severity") != "blocker":
            continue
        ev = _normalize_ws(str(f.get("evidence", "")))
        passes = (
            _URL_RE.search(ev) is not None
            or (artifact_norm is not None and _has_window_match(ev, artifact_norm))
            or (authority_norm is not None and _has_window_match(ev, authority_norm))
        )
        if not passes:
            f["severity"] = "warning"
            f["evidence"] = str(f.get("evidence", "")) + _EVIDENCE_GATE_SUFFIX
            downgraded.append(f.get("defect_id"))
    return downgraded, True


def _resolve_cap(run):
    """Resolve the cap: explicit run.cap override > tier default (short=2, long=7).

    Guard is TIGHTENED to `type(cap) is int` — bools join the fail set
    (isinstance(True, int) inherits; cap: true must derive, not resolve True).
    """
    cap = run.get("cap")
    if type(cap) is int and cap >= 0:
        return cap
    tier = run.get("size_tier", "short")
    return CAP_DEFAULT_LONG if tier == "long" else CAP_DEFAULT_SHORT


def _combined_findings(round_obj):
    """Per-round reconciliation (proposal §3 table): combined = same_findings +
    (hetero_findings if NOT hetero_degraded else []). When different-family DEGRADED, the different-family leg
    contributed nothing; the same-family primary stands (degraded flag persisted)."""
    combined = list(round_obj.get("same_findings") or [])
    if not round_obj.get("hetero_degraded"):
        combined.extend(round_obj.get("hetero_findings") or [])
    return combined


_SEVERITY_RANK = {"blocker": 3, "warning": 2, "coverage": 1}


def _dedup_findings(findings):
    """De-dup the record's embedded findings by defect_id (fix A mechanism:
    'reconciled findings array (same-family + hetero, de-duplicated)').

    Keeps the highest-severity copy (blocker > warning > coverage); on a tie
    the first copy wins — same-family precedes hetero in the combined list, so
    the primary leg's wording is kept. The leg COUNT fields
    (same_source_findings / hetero_findings) stay raw; only the embedded array
    is de-duplicated. Dispositions are keyed by defect_id, so 1:1 holds
    against the de-duplicated set.
    """

    def _rank(f):
        return _SEVERITY_RANK.get(f.get("severity"), 0)

    best = {}
    for f in findings:
        did = f.get("defect_id")
        if did is None:
            continue  # shape-validated elsewhere (jsonschema path)
        if did not in best or _rank(f) > _rank(best[did]):
            best[did] = f
    return list(best.values())


def _validate_dispositions(findings, dispositions, round_no):
    """RETENTION FIX (record-auditability) — the 1:1 disposition-coverage invariant.

    Every finding in the round's combined set must have EXACTLY ONE disposition
    with a non-empty rationale, and every disposition must name a finding in the
    set. A partial dispositions array would re-create the untraceability hole in
    softened form (findings listed, 'what was done about it' missing) — reject
    (rule 3 — never silent). Pure python; no jsonschema needed.
    """
    by_id = {}
    for d in dispositions:
        if not isinstance(d, dict):
            raise ConvergeError(f"round {round_no}: disposition must be an object")
        did = d.get("defect_id")
        if not isinstance(did, str) or not did:
            raise ConvergeError(f"round {round_no}: disposition missing defect_id")
        if d.get("action") not in ("fixed", "rejected", "escalated"):
            raise ConvergeError(
                f"round {round_no}: disposition {did} action must be "
                "fixed/rejected/escalated"
            )
        note = d.get("note")
        if not isinstance(note, str) or not note.strip():
            raise ConvergeError(
                f"round {round_no}: disposition {did} missing rationale (note)"
            )
        if did in by_id:
            raise ConvergeError(f"round {round_no}: duplicate disposition {did}")
        by_id[did] = d
    finding_ids = [f.get("defect_id") for f in findings]
    missing = [did for did in finding_ids if did not in by_id]
    if missing:
        raise ConvergeError(
            f"round {round_no}: findings without disposition: {sorted(missing)}"
        )
    stray = [did for did in by_id if did not in set(finding_ids)]
    if stray:
        raise ConvergeError(
            f"round {round_no}: dispositions without a matching finding: "
            f"{sorted(stray)}"
        )


def _degraded_subtype(round_obj):
    """Best-effort extraction of a degrade subtype from a round, for the coverage note.
    The run.json shape carries hetero_degraded as a boolean; an optional subtype may
    attach as hetero_degraded_subtype / degraded_subtype / subtype. None → bare note."""
    for key in ("hetero_degraded_subtype", "degraded_subtype", "subtype"):
        val = round_obj.get(key)
        if isinstance(val, str) and val:
            return val
    return None


def _build_coverage_notes(degraded_rounds, core_claims, covered_union, cap, n_rounds):
    """Honest coverage notes (rule 3 — never silent). Lists degraded rounds, the
    core-claims coverage ratio (when core_claims non-empty), and the cap+rounds pair."""
    notes = []
    for round_no, subtype in degraded_rounds:
        if subtype:
            notes.append(f"round {round_no} different-family degraded: {subtype}")
        else:
            notes.append(f"round {round_no} different-family degraded")
    if core_claims:
        covered_count = sum(1 for c in core_claims if c in covered_union)
        notes.append(f"core-claims-coverage: {covered_count}/{len(core_claims)}")
    notes.append(f"cap={cap}, rounds={n_rounds}")
    return notes


def _reconcile_run(
    run, finding_schema, validator_cls, evidence_texts=None, snapshots=None
):
    """Reconcile each round + judge substantive-convergence. Returns the record dict.

    Pure: no IO, no LLM (the gate TEXTS are read by the caller and passed in as
    evidence_texts=(artifact_norm, authority_norm) — normalized or None). Throws
    ConvergeError on a contract violation (malformed finding, invalid run shape)
    so the caller surfaces it clearly (rule 3).

    validator_cls is None when jsonschema is absent — in that case the per-finding
    schema-validation is GRACEFUL-SKIPPED (rule 1 + rule 3) and an honest coverage
    note is appended to the record; the CORE reconciliation + substantive-convergence
    judgment still run (they do not need jsonschema).

    evidence_texts=None disarms the evidence gate entirely (internal escape for
    direct callers); build_record ALWAYS passes a 2-tuple — when both entries
    are None the gate is INOPERATIVE and discloses that in the coverage notes.
    """
    if not isinstance(run, dict):
        raise ConvergeError("run must be a JSON object")
    rounds_in = run.get("rounds") or []
    if not isinstance(rounds_in, list) or not rounds_in:
        raise ConvergeError("run.rounds must be a non-empty array")

    prior_blocker_ids = set()  # accumulates blocker defect_ids across the run (de-dup)
    reconciled_rounds = []
    degraded_rounds = []  # (round_no, subtype_or_None) for the coverage notes
    gate_downgrades = []  # "round_no:defect_id" per evidence-gated Blocker
    # The gate runs on these texts — the caller's tuple narrowed to "at least
    # one entry readable". None = DISARMED (no texts passed) or INOPERATIVE
    # (both entries unreadable — disclosed in the coverage notes below).
    gate_texts = (
        evidence_texts
        if (
            evidence_texts is not None
            and (evidence_texts[0] is not None or evidence_texts[1] is not None)
        )
        else None
    )

    for idx, r in enumerate(rounds_in):
        round_no = idx + 1
        if not isinstance(r, dict):
            raise ConvergeError(f"round {round_no} must be a JSON object")
        same_findings = list(r.get("same_findings") or [])
        hetero_findings = list(r.get("hetero_findings") or [])
        if any(not isinstance(f, dict) for f in same_findings + hetero_findings):
            raise ConvergeError(f"round {round_no}: finding is not a JSON object")
        hetero_degraded = bool(r.get("hetero_degraded"))

        # Validate EACH input finding (both legs) — reject malformed (rule 3).
        # Graceful-skip when jsonschema absent (validator_cls is None): the coverage
        # note is appended once below; CORE reconciliation still runs (rule 1).
        all_input = same_findings + hetero_findings
        if validator_cls is not None:
            errors = _validate_findings(all_input, finding_schema, validator_cls)
            if errors:
                raise ConvergeError(
                    f"round {round_no}: malformed finding(s) rejected:\n  - "
                    + "\n  - ".join(errors)
                )

        # Evidence gate: downgrade quote-less Blockers BEFORE dedup/blocker-count
        # so the policy prongs see POST-gate severities — a gated finding must
        # not count as a new Blocker (docs/context-governance-adr.md).
        if snapshots is not None:
            for side, findings in (
                ("same", same_findings),
                ("hetero", hetero_findings),
            ):
                if findings:
                    d_ids, _ = _evidence_gate(findings, *snapshots[idx][side])
                    gate_downgrades.extend(f"round {round_no}:{d}" for d in d_ids)
        elif gate_texts is not None:
            d_ids, _ = _evidence_gate(all_input, gate_texts[0], gate_texts[1])
            gate_downgrades.extend(f"round {round_no}:{d}" for d in d_ids)

        combined = _combined_findings(r)
        # RETENTION FIX (record-auditability): the record now embeds the reconciled
        # findings (de-duplicated by defect_id) + per-finding dispositions so a
        # reader can re-judge severity and 'what was done about it'. The 1:1
        # coverage invariant is enforced here — a partial dispositions array is a
        # contract violation, never silent.
        record_findings = _dedup_findings(combined)
        dispositions = list(r.get("dispositions") or [])
        _validate_dispositions(record_findings, dispositions, round_no)
        round_blocker_ids = _blocker_ids(combined)
        new_blocker_ids = round_blocker_ids - prior_blocker_ids
        new_blockers_count = len(new_blocker_ids)
        # Update the prior set with THIS round's blockers (full set, for next round de-dup).
        prior_blocker_ids |= round_blocker_ids

        verdict = "rewrite" if new_blockers_count > 0 else "pass"
        # hetero_findings count in the record is 0 when degraded (the leg contributed
        # nothing) — proposal §3 "DEGRADED → adopt same-family primary (different-family contributed nothing)".
        hetero_count = 0 if hetero_degraded else len(hetero_findings)
        reconciled_rounds.append(
            {
                "round": round_no,
                "same_source_findings": len(same_findings),
                "hetero_findings": hetero_count,
                "hetero_degraded": hetero_degraded,
                "blockers": new_blockers_count,
                "verdict": verdict,
                "findings": record_findings,
                "dispositions": dispositions,
            }
        )
        if snapshots is not None:
            for field in ("inputs", "hetero_status", "hetero_issue", "provider_runs"):
                if field in r:
                    reconciled_rounds[-1][field] = r[field]
        if hetero_degraded:
            degraded_rounds.append((round_no, _degraded_subtype(r)))

    core_claims = list(run.get("core_claims") or [])
    covered_union = set()
    for r in rounds_in:
        for c in r.get("core_claims_covered") or []:
            covered_union.add(c)
        for observation in r.get("claim_observations") or []:
            if isinstance(observation, dict) and observation.get("claim"):
                covered_union.add(observation["claim"])

    # prong_b (no-new-Blocker): the last >=2 rounds each had 0 new_blockers.
    if len(reconciled_rounds) >= 2:
        last_two = reconciled_rounds[-2:]
        prong_b = all(rr["blockers"] == 0 for rr in last_two)
    else:
        prong_b = False
    # prong_a (core-claims-coverage): every core_claim appears in the covered union.
    # Empty core_claims → vacuously true (declared in coverage either way).
    prong_a = all(c in covered_union for c in core_claims)

    substantive_converged = prong_a and prong_b
    cap = _resolve_cap(run)
    stalemate = (not substantive_converged) and len(reconciled_rounds) >= cap

    coverage = _build_coverage_notes(
        degraded_rounds, core_claims, covered_union, cap, len(reconciled_rounds)
    )
    # Cap truth hygiene (csr ADR #9) + the intake era-marker (csr ADR #10):
    # the provenance notes are disclosure-only for the LEGACY path (rule 3 —
    # semantics unchanged; the stalemate math above used the resolved cap);
    # a POST-ADR-#6 run.json (the producer contract writes `intake`) whose cap
    # fails the guard is an assembly error, not a legacy convention — REJECT
    # (rule 4: the codable rule becomes a gate; the disclosure floor serves
    # legacy records only).
    raw_cap = run.get("cap")
    cap_derived = type(raw_cap) is not int or raw_cap < 0
    if cap_derived and "intake" in run:
        raise ConvergeError(
            "post-ADR-#6 run.json (intake declared) with absent/invalid cap — "
            "the Frame intake diagnosis declares the cap; fix the assembly"
        )
    if cap_derived:
        coverage.append(
            "cap derived from the legacy size-tier default (value "
            f"{cap}) — run.cap absent, non-int, boolean, or negative "
            "(the TIGHTENED guard's fail set); ADR #6: the Frame "
            "intake diagnosis declares the cap; for post-ADR-#6 runs "
            "an assembly omission is likely, for pre-ADR-#6 records "
            "this was the convention (stalemate math used the derived value)"
        )
    intake = run.get("intake")
    if intake:
        # (module K) the DERIVED branch is unreachable: an intake-declared run
        # whose cap fails the guard exits above — the cap segment is always declared.
        cap_segment = f"declared {raw_cap}"
        span = run.get("span")
        if type(span) is int:
            coverage.append(
                f"intake: {intake}, span {span} claim domains, cap {cap_segment}"
            )
        else:
            # span absent: the note never renders a span it does not have;
            # the identical defect class (provenance) gets its own loud note.
            coverage.append(f"intake: {intake}, cap {cap_segment}")
            coverage.append("span not declared")
    # Evidence-gate coverage notes (rule 3 — action or degradation disclosed,
    # never silent; a healthy operative gate with zero downgrades stays quiet,
    # mirroring the silent-when-passing schema validation).
    if snapshots is not None:
        for rr in reconciled_rounds:
            if rr["hetero_status"] != "ok":
                coverage.append(
                    f"round {rr['round']} different-family: {rr['hetero_status']}"
                )
    else:
        coverage.append("legacy replay: no per-leg snapshot or verification contract")
    if evidence_texts is not None or snapshots is not None:
        if gate_texts is None and snapshots is None:
            coverage.append(
                "evidence gate: inoperative — artifact/authority text "
                "unreadable; Blocker quote-checking skipped (rule 3 "
                "disclosure; write run.json artifact/authority_ref as "
                "resolvable paths to arm it)"
            )
        elif gate_downgrades:
            coverage.append(
                "evidence gate: downgraded "
                f"{len(gate_downgrades)} blocker finding(s): "
                + ", ".join(gate_downgrades)
            )
    # Honest coverage note when the pluggable-seam schema-validation was skipped
    # because jsonschema was absent (rule 1 + rule 3 — declared, never faked).
    if validator_cls is None:
        coverage.append(SKIP_FINDINGS_VALIDATION_NOTE)

    record = {
        "artifact": run.get("artifact", ""),
        "rounds": reconciled_rounds,
        "substantive_converged": substantive_converged,
        "coverage": coverage,
        "stalemate": stalemate,
        "rightness": RIGHTNESS,
        "cap": cap,
        "core_claims": core_claims,
    }
    # Optional fields — emit only when the run carries them (schema is
    # additionalProperties:false, but these are all schema-allowed optionals).
    if snapshots is not None:
        record["review_version"] = 2
        if isinstance(run.get("claim_audit"), dict):
            record["claim_audit"] = run["claim_audit"]
            differences = run["claim_audit"].get("map_differences") or {}
            if differences.get("only_blind") or differences.get("only_shared"):
                coverage.append(
                    "claim-map advisory differences: "
                    f"only_blind={differences.get('only_blind', [])}; "
                    f"only_shared={differences.get('only_shared', [])}"
                )
        else:
            coverage.append(
                "claim audit not supplied: no claims/blind-map.json, "
                "claims/shared-map.json or claims/observations.jsonl; "
                "claim-derived coverage is empty (rule 3 disclosed)"
            )
    if "authority_ref" in run:
        record["authority_ref"] = run.get("authority_ref", "")
    if "size_tier" in run:
        record["size_tier"] = run["size_tier"]
    return record


def _validate_record(record, record_schema_path, validator_cls):
    """Validate the emitted record against convergence-record.schema.json (rule 3 —
    the output contract is enforced, not hoped for). Returns None on success, or a list
    of error-message strings on failure. A missing schema file is a degrade (rule 3 —
    declared in stderr, not faked); the record is still emitted."""
    try:
        schema = _load_json(record_schema_path)
    except FileNotFoundError:
        print(
            f"warn: record schema not found at {record_schema_path}; "
            "skipping record validation (rule 3 — declared, not faked).",
            file=sys.stderr,
        )
        return None
    except (ConvergeError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return [f"record schema unreadable: {exc}"]
    try:
        validator_cls.check_schema(schema)
        validator = validator_cls(schema)
        errs = sorted(
            validator.iter_errors(record), key=lambda e: list(e.absolute_path)
        )
    except Exception as exc:
        return [f"record schema unreadable: {exc}"]
    if not errs:
        return None
    return [_format_validation_error(e) for e in errs]


def build_record(args):
    """Primary mode: read run.json, reconcile, emit a convergence-record."""
    try:
        run = _load_json(args.input)
    except FileNotFoundError:
        print(f"error: input run file not found: {args.input}", file=sys.stderr)
        return 2
    except (json.JSONDecodeError, ConvergeError, UnicodeDecodeError) as e:
        print(
            f"error: input run file is not valid JSON: {args.input}: {e}",
            file=sys.stderr,
        )
        return 2

    try:
        finding_schema_obj = _load_json(args.findings_schema)
    except (FileNotFoundError, ConvergeError, UnicodeDecodeError, json.JSONDecodeError):
        print(
            f"error: findings schema not found or unreadable: {args.findings_schema}",
            file=sys.stderr,
        )
        return 2
    try:
        finding_schema = _resolve_finding_schema(finding_schema_obj)
    except ConvergeError as exc:
        print(f"error: findings schema invalid: {exc}", file=sys.stderr)
        return 2

    # Graceful-skip (rule 1 + rule 3): when jsonschema is absent, the pluggable-seam
    # findings-schema validation + the record schema-validation are SKIPPED with an
    # honest coverage note in the record (appended inside _reconcile_run); the CORE
    # reconciliation + substantive-convergence judgment still run. Install jsonschema
    # (or run under `uv run --with jsonschema ...`) for full validation. Mirrors
    # converge_fixtures/verify.py's HAVE_JSONSCHEMA pattern.
    validator_cls = None
    if HAVE_JSONSCHEMA:
        import jsonschema  # local import — provably bound at the use site

        validator_cls = jsonschema.Draft202012Validator
    else:
        print(
            "warn: jsonschema absent — findings-schema + record validation "
            "skipped (rule 1 — install jsonschema for full pluggable-seam "
            "validation); CORE reconciliation still runs.",
            file=sys.stderr,
        )

    # Evidence-gate texts: read what the run points at so the gate can verify
    # Blocker quotes (docs/context-governance-adr.md). Paths resolve ABSOLUTE or
    # relative to the run.json's own directory (no cwd fallback — deterministic
    # regardless of invoker). Unreadable/empty -> None -> the gate degrades
    # honestly (inoperative note, no downgrades).
    run_dir = os.path.dirname(os.path.abspath(args.input))
    snapshots = evidence_texts = None
    if not isinstance(run, dict):
        print("error: expected a run object", file=sys.stderr)
        return 1
    if "review_version" in run or os.path.exists(
        os.path.join(run_dir, "review-v2.json")
    ):
        from pathlib import Path
        import assemble_run
        import review_trust

        try:
            root = Path(run_dir)
            review_trust.check_marker(root)
            rebuilt = assemble_run.build(
                run_dir, cap_override=run.get("cap"), return_data=True
            )
            if rebuilt != run:
                raise ValueError(
                    "stale or inconsistent run.json; reassemble before emission"
                )
            snapshots = []
            for k, r in enumerate(run["rounds"], 1):
                texts = {}
                for side in r["inputs"]:
                    _, texts[side] = review_trust.frozen(
                        root, k, side, bool(run["authority_ref"])
                    )
                snapshots.append(texts)
        except (assemble_run.AssembleError, ValueError, OSError) as e:
            print(f"error: review-v2: {e}", file=sys.stderr)
            return 1
    else:
        evidence_texts = (
            _read_gate_text(run.get("artifact"), run_dir),
            _read_gate_text(run.get("authority_ref"), run_dir),
        )
    try:
        record = _reconcile_run(
            run, finding_schema, validator_cls, evidence_texts, snapshots
        )
    except (ConvergeError, AttributeError, KeyError, TypeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    # Validate the emitted record against the convergence-record schema (rule 3 — the
    # output contract is enforced, not just hoped for). Defaults to the standard schema
    # path; --record-schema override is a testability escape hatch. SKIPPED when
    # jsonschema is absent (validator_cls is None — declared in the record, not faked).
    if validator_cls is not None:
        errs = _validate_record(record, args.record_schema, validator_cls)
        if errs:
            print(
                "error: emitted record violates convergence-record schema:",
                file=sys.stderr,
            )
            for msg in errs:
                print(f"  - {msg}", file=sys.stderr)
            return 1

    out = json.dumps(record, ensure_ascii=False, indent=2)
    print(out)
    if args.out:
        try:
            with open(args.out, "w", encoding="utf-8") as fh:
                fh.write(out + "\n")
        except OSError as e:
            print(f"error: cannot write --out: {args.out}: {e}", file=sys.stderr)
            return 2
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=(
            "cross-source-review deterministic convergence-policy engine (CSR-I4). "
            "PURE policy — no LLM calls. Reconciles per-round findings + judges "
            "substantive-convergence + emits a convergence-record."
        )
    )
    sub = ap.add_subparsers(dest="cmd", required=True)

    br = sub.add_parser(
        "build-record",
        help=(
            "Read a run.json, reconcile each round, judge substantive-convergence, "
            "emit a convergence-record JSON to stdout (and --out if given)."
        ),
    )
    br.add_argument("--input", required=True, help="Path to run.json.")
    br.add_argument(
        "--findings-schema",
        default=DEFAULT_FINDINGS_SCHEMA,
        help=(
            "Schema whose $defs/finding validates each input finding. Default: "
            "doc-findings.schema.json. A future code-shaped caller passes a schema "
            "whose $defs/finding is the violation-log shape (proposal §3 pluggable seam)."
        ),
    )
    br.add_argument(
        "--record-schema",
        default=CONVERGENCE_RECORD_SCHEMA,
        help=(
            "Schema to validate the emitted record against (default: "
            "convergence-record.schema.json). Testability escape hatch."
        ),
    )
    br.add_argument(
        "--out",
        default="",
        help="Optional path to write the record JSON in addition to stdout.",
    )
    br.set_defaults(func=build_record)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
