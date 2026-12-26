#!/usr/bin/env python3
"""durable_record.py — module R′: the run-end durable record copy, committed.

Derives the artifact stem from frame.md's `- Artifact:` line (B's own
convention — basename, extension swapped), invokes assemble_run FIRST when
run.json is absent (a failed build refuses loudly; a present-but-stale
run.json is used-as-is and coverage-disclosed), runs converge.py's
build-record as the library call, appends the SHAPED provenance notes (the
operator log via the prefix-matched bullet grammar to heading-or-EOF; the
cap clause discriminated by marker-or-exceeding; the leg counts,
absent-sidecar skip-disclosed; the UNCONDITIONAL transcription note), and
re-validates against the convergence-record schema (jsonschema-absent
degrades to a coverage note). An existing DIFFERING target refuses;
identical content proceeds idempotently. (csr ADR #16.)

Usage:
    python3 skills/cross-source-review/infra/scripts/durable_record.py <run-dir> [--out-dir docs/] [--out-name <stem>]

The record is <out-dir>/<stem>.convergence-record.json, the stem being the
artifact's unless --out-name gives another. A second run on the same artifact
therefore has a place to put its record: --out-name <artifact>.<run label>.
To replace an earlier record deliberately, review it, move it out of the way
and run again — the tool never overwrites a differing file (csr ADR #26).

Exit codes: 0 emitted (or idempotent no-op); 1 loud refusal; 2 usage.
"""

import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
REPO_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
)


class DurableError(Exception):
    """The loud refusal."""


def derive_stem(run_dir):
    """B's convention: frame.md's `- Artifact:` line -> basename, .md."""
    frame = os.path.join(run_dir, "frame.md")
    if not os.path.exists(frame):
        raise DurableError(
            f"no frame.md in {run_dir} — nothing to derive the stem from"
        )
    try:
        with open(frame, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        raise DurableError(f"frame.md unreadable: {exc}") from exc
    for ln in lines:
        if ln.startswith("- Artifact: "):
            raw = ln[len("- Artifact: ") :].strip()
            if raw.endswith(")"):
                cut = raw.rfind("(")
                if cut > 0:
                    raw = raw[:cut].strip()
            raw = raw.strip("`")
            probe = raw if os.path.isabs(raw) else os.path.join(REPO_ROOT, raw)
            if not os.path.exists(probe):
                raise DurableError(
                    f"the Artifact line names {raw!r} which resolves to "
                    "nothing — a wrong stem would emit an orphan record"
                )
            base = os.path.basename(raw)
            stem = os.path.splitext(base)[0]
            if not stem:
                raise DurableError("frame.md's `- Artifact:` line carries no stem")
            return stem
    raise DurableError("frame.md carries no `- Artifact:` line")


def dest_path(out_dir, stem, out_name=""):
    """The record's destination: <out-dir>/<name>.convergence-record.json,
    name being --out-name when given, else the artifact's stem. A file-name
    part only — a separator would quietly move the record into another
    directory."""
    name = out_name or stem
    if not name or os.path.basename(name) != name or name in (".", ".."):
        raise DurableError(
            f"--out-name {out_name!r} is not a file-name part (no directory "
            "separator, not empty)"
        )
    return os.path.join(out_dir, f"{name}.convergence-record.json")


def ensure_run_json(run_dir, cap_override=None):
    """Build v2 records from current inputs; retain legacy stale compatibility."""
    path = os.path.join(run_dir, "run.json")
    marker = os.path.join(run_dir, "review-v2.json")
    if os.path.exists(marker):
        try:
            if cap_override is None and os.path.exists(path):
                try:
                    with open(path, encoding="utf-8") as fh:
                        existing_cap = json.load(fh).get("cap")
                    if type(existing_cap) is int and existing_cap >= 0:
                        cap_override = existing_cap
                except (OSError, json.JSONDecodeError, UnicodeDecodeError):
                    pass
            import importlib.util

            spec = importlib.util.spec_from_file_location(
                "assemble_run", os.path.join(HERE, "assemble_run.py")
            )
            assembler = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(assembler)
            assembler.build(run_dir, out_path=path, cap_override=cap_override)
        except Exception as exc:
            raise DurableError(f"v2 run rebuild refused: {exc}") from exc
        return path, True
    if os.path.exists(path):
        return path, False
    r = subprocess.run(
        [sys.executable, os.path.join(HERE, "assemble_run.py"), run_dir],
        capture_output=True,
        text=True,
    )
    if r.returncode != 0:
        raise DurableError(f"the terminal build refused: {r.stderr.strip()[:300]}")
    return path, True


def _progress_events(run_dir):
    path = os.path.join(run_dir, "progress.jsonl")
    if not os.path.exists(path):
        return []
    events = []
    try:
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        raise DurableError(f"progress.jsonl unreadable: {exc}") from exc
    for line in lines:
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict):
            events.append(event)
    return events


def time_yield_summaries(run_dir, rounds):
    """Return measured per-round/provider lines, using only final attempts."""
    events = _progress_events(run_dir)
    attempts = {}
    for event in events:
        key = (event.get("round"), event.get("provider"))
        if key[0] is None or key[1] is None:
            continue
        if event.get("type") == "hetero-leg-start":
            attempt = event.get("attempt", attempts.get(key, {}).get("attempts", 0) + 1)
            attempts.setdefault(key, {})["attempts"] = max(
                attempts.get(key, {}).get("attempts", 0), attempt
            )
        elif event.get("type") == "hetero-leg-end":
            slot = attempts.setdefault(key, {"attempts": 1})
            attempt = event.get("attempt", slot["attempts"])
            if attempt >= slot.get("final_attempt", 0):
                slot.update(final_attempt=attempt, final=event)
            slot["attempts"] = max(slot["attempts"], attempt)
    lines = []
    for round_data in rounds:
        number = round_data.get("round", "?")
        for provider in round_data.get("provider_runs") or []:
            name = provider.get("name", provider.get("provider", "unknown"))
            slot = attempts.get((number, name), {})
            final = slot.get("final", {})
            elapsed = provider.get("elapsed_s")
            if elapsed is None:
                elapsed = final.get("elapsed_s")
            findings = provider.get("findings")
            if findings is None:
                findings = final.get("findings")
            elapsed_ok = type(elapsed) in (int, float)
            findings_ok = type(findings) is int
            measured = f"{elapsed:g}s" if elapsed_ok else "time unavailable"
            yield_text = (
                f"yield {findings} findings" if findings_ok else "yield unavailable"
            )
            retry_text = f"attempts {slot.get('attempts', 1)}"
            telemetry = (
                "partial telemetry"
                if "partial telemetry" not in measured
                and not (elapsed_ok and findings_ok)
                else ""
            )
            lines.append(
                f"round {number} provider {name}: {measured}; {yield_text}; {retry_text}"
                + (f"; {telemetry}" if telemetry else "")
            )
    if not lines:
        return ["time/yield: unavailable — no attributed final provider telemetry"]
    return lines


def audit_page(record):
    """Render a stable, human-readable one-line-per-finding audit page."""
    groups = {"same-family": [], "different-family-only": [], "both": []}
    for round_data in record.get("rounds", []):
        findings = {f.get("defect_id"): f for f in round_data.get("findings", [])}
        for disposition in round_data.get("dispositions", []):
            origin = disposition.get("origin", "unknown-legacy")
            if origin not in groups:
                groups[origin] = []
            finding = findings.get(disposition.get("defect_id"), {})
            groups.setdefault(origin, []).append((finding, disposition))
    lines = [
        "Review audit",
        "Measured time is reported when telemetry exists; USD cost and correctness are not inferred.",
    ]
    for origin in list(groups):
        entries = groups[origin]
        lines.append(f"[{origin}] count={len(entries)}")
        for finding, disposition in entries:
            note = str(disposition.get("note", "missing note")).replace("\n", " ")
            origin_text = f"origin={disposition.get('origin', origin)}"
            proof = disposition.get("verification") or {}
            confirm = disposition.get("confirmation") or {}
            source = proof.get("source")
            quote = proof.get("quote")
            evidence_text = (
                f"; source={source}; quote={quote}" if source and quote else ""
            )
            confirm_text = (
                f"; confirmation_source={confirm.get('source')}; confirmation_quote={confirm.get('quote')}"
                if confirm.get("source")
                else ""
            )
            lines.append(
                f"{finding.get('defect_id', disposition.get('defect_id'))}: "
                f"severity={finding.get('severity', 'unknown')}; action={disposition.get('action', 'unknown')}; "
                f"{origin_text}; note={note}{evidence_text}{confirm_text}"
            )
    return "\n".join(lines) + "\n"


def run_log_entries(run_dir):
    """The operator log: `- ` bullets from the `## Run log`-PREFIXED heading
    to the next heading OR EOF (the section is terminal in every attested
    frame); prefix-matched, never exact."""
    frame = os.path.join(run_dir, "frame.md")
    try:
        with open(frame, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        raise DurableError(f"frame.md unreadable: {exc}") from exc
    out, in_section = [], False
    for ln in lines:
        if ln.startswith("## ") and ln[3:].startswith("Run log"):
            in_section = True
            continue
        if in_section and ln.startswith("## "):
            break
        if in_section and ln.startswith("- "):
            out.append(ln[2:].strip())
    return out


def cap_clause(run_dir, record):
    """The cap-lift note, discriminated by the Run-log lift marker or the
    record's cap EXCEEDING the frame-declared cap — never != alone."""
    entries = run_log_entries(run_dir)
    # POSITIVE-lift shapes only (the wave-1 probe: a bare 'lift|解除'
    # substring matched the negation '不在解除列' — a false provenance claim)
    lifted = any(
        re.search(
            r"lift (the )?cap|cap.{0,20}lifted|解除.{0,8}(上限|轮次|cap)",
            e,
            re.IGNORECASE,
        )
        for e in entries
    )
    declared = None
    try:
        with open(os.path.join(run_dir, "frame.md"), encoding="utf-8") as fh:
            cap_lines = fh.read().splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        raise DurableError(f"frame.md unreadable: {exc}") from exc
    for ln in cap_lines:
        if ln.startswith("- Cap:"):
            m = re.search(r"(\d+)", ln)
            if m:
                declared = int(m.group(1))
            break
    cap = record.get("cap")
    exceeded = isinstance(cap, int) and declared is not None and cap > declared
    if lifted and exceeded:
        return (
            f"cap provenance: declared {declared}, record cap {cap}; the lift "
            "is recorded in the frame's Run log"
        )
    if lifted:
        return (
            f"cap provenance: declared {declared}, record cap {cap}; the "
            "frame's Run log carries the lift marker"
        )
    if exceeded:
        return (
            f"cap provenance: declared {declared}, record cap {cap} — the "
            "record EXCEEDS the declared cap (no Run-log lift marker)"
        )
    return None


def leg_counts_note(run_dir):
    """The run-progress sidecar's leg counts; absent -> skip-disclosed."""
    path = os.path.join(run_dir, "progress.jsonl")
    if not os.path.exists(path):
        return "leg counts: SKIPPED — no progress.jsonl (rule 3 disclosed)"
    same = het = 0
    try:
        with open(path, encoding="utf-8") as fh:
            progress_lines = fh.read().splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        raise DurableError(f"progress.jsonl unreadable: {exc}") from exc
    for ln in progress_lines:
        try:
            e = json.loads(ln)
        except json.JSONDecodeError:
            continue
        if e.get("type") == "same-family-complete":
            same += 1
        if e.get("type") == "hetero-leg-end":
            het += 1
    return f"leg counts (sidecar): same-family {same}, hetero {het}"


def transcription_note():
    """UNCONDITIONAL — emitted every run; the remap count including zero
    (the tool emits no remaps itself — the orchestrator's emit-side remaps
    are counted by the caller; this run's count is stated by the tool)."""
    return "transcription provenance: 0 kind remaps at this emission (the tool emits verbatim)"


def emit(run_dir, out_dir, out_name="", cap_override=None):
    stem = derive_stem(run_dir)
    run_json, built = ensure_run_json(run_dir, cap_override)
    stale = (
        "run.json was BUILT by this invocation"
        if built
        else (
            "run.json present — used as-is (a stale multi-session record would "
            "be coverage-disclosed here; single-session dirs never hit it)"
        )
    )
    dest = dest_path(out_dir, stem, out_name)
    tmp = dest + ".tmp"
    try:
        # converge.py build-record as a LIBRARY call (the authority's letter;
        # the subprocess form was a wave-1-flagged deviation)
        import importlib.util as _ilu

        _spec = _ilu.spec_from_file_location(
            "converge", os.path.join(HERE, "converge.py")
        )
        _cvg = _ilu.module_from_spec(_spec)
        _spec.loader.exec_module(_cvg)
        import contextlib
        import io

        with contextlib.redirect_stdout(io.StringIO()):
            rc = _cvg.main(["build-record", "--input", run_json, "--out", tmp])
        if rc != 0:
            raise DurableError("build-record refused (see its stderr above)")
        with open(tmp, encoding="utf-8") as fh:
            record = json.load(fh)
        # the shaped provenance notes
        for e in run_log_entries(run_dir):
            record["coverage"].append(f"operator intervention: {e}")
        record["coverage"].append(stale)
        cc = cap_clause(run_dir, record)
        if cc:
            record["coverage"].append(cc)
        record["coverage"].append(leg_counts_note(run_dir))
        record["coverage"].append(transcription_note())
        # The measured audit block is emitted for every v2 record; no invented
        # USD cost or correctness claim is produced.
        if record.get("review_version") == 2:
            record["audit"] = {
                "time_yield": time_yield_summaries(run_dir, record.get("rounds", [])),
                "provenance_page": audit_page(record).strip(),
            }
            record["coverage"].append(
                "residual isolation: host ambient context and provider-reachable "
                "repository files are not removed by offline packet validation"
            )
        # the re-validation (jsonschema-absent degrades to a note)
        try:
            import jsonschema

            schema = json.load(
                open(
                    os.path.join(
                        HERE, "..", "schemas", "convergence-record.schema.json"
                    ),
                    encoding="utf-8",
                )
            )
            jsonschema.validate(record, schema)
            valid = "schema re-validated: OK"
        except ImportError:
            valid = (
                "schema re-validation SKIPPED — jsonschema absent (rule 3 disclosed)"
            )
        except Exception as e:  # ValidationError etc. -> the refusal channel
            raise DurableError(f"re-validation failed: {e}") from e
        record["coverage"].append(valid)
        text = json.dumps(record, indent=1, ensure_ascii=False)
        # the overwrite guard
        if os.path.exists(dest):
            try:
                with open(dest, encoding="utf-8") as fh:
                    existing = fh.read()
            except (OSError, UnicodeDecodeError) as exc:
                raise DurableError(
                    f"existing target unreadable: {dest}: {exc}"
                ) from exc
            if existing.strip() == text.strip():
                return dest, "identical — idempotent no-op"
            raise DurableError(
                f"{dest} exists with DIFFERING content — refused. To re-run "
                "deliberately: review the old record, move it out of the way "
                "and run again. To keep the old record beside the new one, "
                "pass --out-name <a new stem> (the artifact's stem is the default)"
            )
        # write the NOTE-CARRYING text (never move the raw tmp — the battery
        # caught exactly that: the tmp lacks the appended notes)
        with open(dest, "w", encoding="utf-8") as fh:
            fh.write(text)
        return dest, "written"
    finally:
        # the tmp never outlives ANY path (the wave-1 probe: refusal paths
        # leaked it)
        if os.path.exists(tmp):
            os.remove(tmp)


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("run_dir")
    ap.add_argument("--out-dir", default="docs/")
    ap.add_argument(
        "--out-name",
        default="",
        help="the record's file stem instead of the artifact's — give a new one "
        "to keep an earlier record of the same artifact",
    )
    ap.add_argument("--cap", type=int, default=None, help="explicit cap override")
    ap.add_argument("--audit-page", action="store_true", help="render human audit page")
    args = ap.parse_args(argv)
    try:
        dest, state = emit(args.run_dir, args.out_dir, args.out_name, args.cap)
        if args.audit_page:
            with open(dest, encoding="utf-8") as fh:
                record = json.load(fh)
            print(audit_page(record), end="")
    except DurableError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(f"durable record {state}: {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
