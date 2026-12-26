#!/usr/bin/env python3
"""Freeze the inputs each reviewer sees, then bind the recorded round to them."""

import argparse
import hashlib
import json
from pathlib import Path


VERSION = {"review_version": 2}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def put_once(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("xb") as stream:
            stream.write(data)
    except FileExistsError:
        if path.read_bytes() != data:
            raise ValueError(f"immutable input changed: {path}") from None


def check_marker(root):
    marker = root / "review-v2.json"
    if not marker.is_file() or read(marker) != VERSION:
        raise ValueError("missing or invalid review-v2.json marker")


def capture(root, k, side, frame):
    if k < 1:
        raise ValueError("round starts at 1")
    put_once(root / "review-v2.json", json.dumps(VERSION).encode())
    inputs = root / "inputs"
    digests = {}
    for key, name in (("artifact", "artifact"), ("authority_ref", "authority")):
        if not frame[key] or (side == "revised" and name == "authority"):
            continue
        data = Path(frame[key]).read_bytes()
        if not data.decode("utf-8").strip():
            raise ValueError(f"empty {name}")
        put_once(inputs / f"{k}-{side}-{name}.md", data)
        digests[name + "_sha256"] = hashlib.sha256(data).hexdigest()
    put_once(inputs / f"{k}-{side}.json", json.dumps(digests).encode())
    return digests


def frozen(root, k, side, authority):
    inputs = root / "inputs"
    digests = read(inputs / f"{k}-{side}.json")
    if not isinstance(digests, dict):
        raise ValueError(f"invalid input snapshot: {k}-{side}")
    for name, value in digests.items():
        if name not in ("artifact_sha256", "authority_sha256") or (
            not isinstance(value, str) or len(value) != 64
        ):
            raise ValueError(f"invalid input snapshot: {k}-{side}")
    texts = []
    for name in ("artifact", "authority") if authority else ("artifact",):
        path = inputs / f"{k}-{side}-{name}.md"
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != digests.get(name + "_sha256"):
            raise ValueError(f"input digest mismatch: {path}")
        texts.append(" ".join(data.decode("utf-8").split()))
    if len(digests) != len(texts) or not all(texts):
        raise ValueError(f"invalid input snapshot: {k}-{side}")
    return digests, (texts[0], texts[1] if authority else None)


def outcome(packet):
    providers = packet.get("provider_runs")
    if not isinstance(providers, list) or not providers:
        raise ValueError("expected provider_runs with explicit results")
    successes = set()
    names = set()
    issues = []
    failed = False
    for p in providers:
        if not isinstance(p, dict) or type(p.get("ok")) is not bool:
            raise ValueError("provider result needs boolean ok")
        name = p.get("name")
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError("missing or duplicate provider name")
        if (
            "error_subtype" in p
            and p["error_subtype"] is not None
            and not isinstance(p["error_subtype"], str)
        ):
            raise ValueError("provider error_subtype must be string or null")
        names.add(name)
        if p["ok"]:
            successes.add(name)
        else:
            failed |= not p.get("error_subtype")
            issues.append(f"{name}: {p.get('error_subtype') or 'failed'}")
    if packet.get("malformation"):
        failed = True
        issues.append(str(packet["malformation"]))
    if len(successes) == len(names) and (issues or packet.get("degraded")):
        raise ValueError("provider results contradict envelope")
    for f in packet["findings"]:
        if len(names) == 1:
            f.setdefault("provider", providers[0]["name"])
        if f.get("provider") not in successes:
            raise ValueError("finding has no successful provider")
    if successes:
        status = "partial" if issues else "ok"
    else:
        status = "failed" if failed else "degraded"
    return status, "; ".join(issues)


def _primary_packet(path, k):
    """Accept a schema-valid doc-findings packet; an optional round must agree."""
    p = read(Path(path))
    if not isinstance(p, dict) or not isinstance(p.get("findings"), list):
        raise ValueError(f"round {k}: expected a same-family findings packet")
    if p.get("outcome_axis_respected") is not True:
        raise ValueError(
            f"round {k}: same-family packet must declare outcome_axis_respected true"
        )
    if "round" in p and p.get("round") != k:
        raise ValueError(f"round {k}: expected a round-labelled primary packet")
    return p


def bind(root, run, primary, secondary):
    """Only a primary packet can establish a round. Missing attempts are not passes."""
    check_marker(root)
    run.update(VERSION)
    for k, r in enumerate(run["rounds"], 1):
        if not primary.get(k):
            raise ValueError(f"round {k}: missing primary packet")
        _primary_packet(primary[k][0], k)
        for side in ("same_findings", "hetero_findings"):
            for finding in r.get(side, []):
                if not isinstance(finding, dict) or not isinstance(
                    finding.get("defect_id"), str
                ):
                    raise ValueError(f"round {k}: malformed finding lacks defect_id")
                if finding.get("severity") not in ("blocker", "warning", "coverage"):
                    raise ValueError(f"round {k}: malformed finding severity")
                if finding.get("kind") not in (
                    "contradiction",
                    "authority-chain-break",
                    "scope-creep",
                    "structural-gap",
                    "citation-error",
                    "coverage-gap",
                ):
                    raise ValueError(f"round {k}: malformed finding kind")
                if not all(
                    isinstance(finding.get(key), str) and finding[key].strip()
                    for key in ("location", "evidence")
                ):
                    raise ValueError(
                        f"round {k}: malformed finding needs location and evidence"
                    )
                allowed_keys = {
                    "provider",
                    "defect_id",
                    "severity",
                    "kind",
                    "location",
                    "evidence",
                    "suggestion",
                }
                if set(finding) - allowed_keys:
                    raise ValueError(
                        f"round {k}: malformed finding unknown fields "
                        f"{sorted(set(finding) - allowed_keys)}"
                    )
                if "provider" in finding and (
                    not isinstance(finding["provider"], str)
                    or not finding["provider"].strip()
                ):
                    raise ValueError(f"round {k}: malformed finding provider")
                if "suggestion" in finding and not isinstance(
                    finding["suggestion"], str
                ):
                    raise ValueError(f"round {k}: malformed finding suggestion")
        inputs = r["inputs"] = {}
        auth = bool(run["authority_ref"])
        inputs["same"], _ = frozen(root, k, "same", auth)
        status, issue = "not-run", ""
        if secondary.get(k):
            packet = read(Path(secondary[k][0]))
            if not isinstance(packet, dict) or packet.get("round") != k:
                raise ValueError(f"round {k}: expected a round-labelled hetero packet")
            status, issue = outcome({**packet, "findings": r["hetero_findings"]})
            r["provider_runs"] = packet["provider_runs"]
        elif (root / "inputs" / f"{k}-hetero.json").exists():
            status, issue = "failed", "captured but no usable response"
        if status != "not-run":
            inputs["hetero"], _ = frozen(root, k, "hetero", auth)
        r["hetero_status"] = status
        # A partial result still contributes its successful providers' findings.
        r["hetero_degraded"] = status == "degraded"
        if issue:
            r["hetero_issue"] = issue
        ids = [f["defect_id"] for f in r["same_findings"] + r["hetero_findings"]]
        if len(ids) != len(set(ids)):
            raise ValueError(f"round {k}: ambiguous finding identity")
        adjudicate(root, k, r)


METHODS = ("orchestrator", "second-reader", "web-verifier")
RESULTS = ("holds", "refuted", "resolved", "unresolved")


def validate_proof(root, proof, k, did, side, binding, confirmation=False):
    if not isinstance(proof, dict):
        raise ValueError("expected an evidence object")
    permitted = {
        "round",
        "defect_id",
        "side",
        "artifact_sha256",
        "authority_sha256",
        "method",
        "result",
        "source",
        "quote",
        "fetched_at",
    }
    unknown = set(proof) - permitted
    if unknown:
        raise ValueError(f"{did}: unknown evidence fields {sorted(unknown)}")
    required_evidence = (
        "round",
        "defect_id",
        "side",
        "artifact_sha256",
        "method",
        "result",
        "source",
        "quote",
    )
    missing = [key for key in required_evidence if key not in proof]
    if missing:
        raise ValueError(f"{did}: missing evidence fields {missing}")
    expected = {"round": k, "defect_id": did, "side": side, **binding}
    if any(proof.get(key) != val for key, val in expected.items()):
        raise ValueError(f"{did}: evidence for another finding or input version")
    method, result = proof.get("method"), proof.get("result")
    if method not in METHODS or result not in RESULTS:
        raise ValueError(f"{did}: unknown verification method or result")
    if confirmation != (result == "resolved"):
        raise ValueError(f"{did}: confirmation and defect verification are separate")
    if result in ("refuted", "resolved") and method == "orchestrator":
        raise ValueError(f"{did}: independent reader required")
    source, quote = proof.get("source"), proof.get("quote")
    if not all(isinstance(x, str) and x.strip() for x in (source, quote)):
        raise ValueError(f"{did}: evidence needs a source and a nonempty excerpt")
    if confirmation and source != "artifact":
        raise ValueError(f"{did}: confirm against the revised artifact")
    if method == "web-verifier":
        if not source.startswith(("https://", "http://")) and source != "artifact":
            raise ValueError(f"{did}: web evidence needs URL or revised artifact")
        if not proof.get("fetched_at"):
            raise ValueError(f"{did}: web evidence needs fetched_at")
    if source in ("artifact", "authority"):
        if source + "_sha256" not in binding:
            raise ValueError(f"{did}: no frozen {source}")
        revision = "revised" if confirmation else side
        path = root / "inputs" / f"{k}-{revision}-{source}.md"
        if quote not in path.read_text(encoding="utf-8"):
            raise ValueError(f"{did}: excerpt not present in frozen {source}")
    elif not source.startswith(("command:", "file:", "https://", "http://")):
        raise ValueError(f"{did}: unknown source; name a file span, command or URL")
    return proof


def write_proof(args, frame):
    side = args.side
    revision = "revised" if args.result == "resolved" else side
    authority = bool(frame["authority_ref"]) and revision != "revised"
    binding, _ = frozen(args.root, args.round, revision, authority)
    proof = dict(
        round=args.round,
        defect_id=args.defect_id,
        side=side,
        **binding,
        method=args.method,
        result=args.result,
        source=args.source,
        quote=args.quote,
    )
    if args.fetched_at:
        proof["fetched_at"] = args.fetched_at
    validate_proof(
        args.root,
        proof,
        args.round,
        args.defect_id,
        side,
        binding,
        revision == "revised",
    )
    data = json.dumps(proof, ensure_ascii=False, sort_keys=True).encode()
    ref = f"evidence/{hashlib.sha256(data).hexdigest()}.json"
    put_once(args.root / ref, data)
    print(ref)


def load_proof(root, ref):
    if not isinstance(ref, str) or not ref.startswith("evidence/"):
        raise ValueError("evidence reference must be under evidence/")
    path = root / ref
    if (
        ref != f"evidence/{path.name}"
        or not path.is_file()
        or path.is_symlink()
        or path.parent.is_symlink()
    ):
        raise ValueError("missing or invalid evidence/ reference")
    raw = path.read_bytes()
    if path.name != hashlib.sha256(raw).hexdigest() + ".json":
        raise ValueError(f"evidence digest mismatch: {ref}")
    return json.loads(raw)


def adjudicate(root, k, r):
    primary = {f["defect_id"]: f for f in r["same_findings"]}
    secondary = {f["defect_id"]: f for f in r["hetero_findings"]}
    ds = {d["defect_id"]: d for d in r["dispositions"]}
    if (
        len(ds) != len(r["dispositions"])
        or ds.keys() != primary.keys() | secondary.keys()
    ):
        raise ValueError(f"round {k}: expected exactly one disposition per finding")
    for did, d in ds.items():
        side = "hetero" if did in secondary else "same"
        raw_id = did[4:] if side == "hetero" else did
        f = secondary[did] if side == "hetero" else primary[did]
        d["origin"] = "different-family-only" if side == "hetero" else "same-family"
        if "shared_with" in d:
            peer = d["shared_with"]
            if (
                side != "hetero"
                or not isinstance(peer, str)
                or peer not in primary
                or primary[peer]["severity"] == "coverage"
                or ds[peer]["action"] != d["action"]
            ):
                raise ValueError(f"{did}: invalid primary peer")
            d["origin"] = "both"
        action = d["action"]
        if f["severity"] == "coverage":
            if (
                action != "rejected"
                or "confirmation_ref" in d
                or "evidence_ref" in d
                or "shared_with" in d
            ):
                raise ValueError(f"{did}: disposition coverage as a disclosure")
            continue
        proof = None
        if "evidence_ref" in d:
            proof = validate_proof(
                root,
                load_proof(root, d["evidence_ref"]),
                k,
                raw_id,
                side,
                r["inputs"][side],
            )
            d["verification"] = proof
        # A semantic peer link is not an exemption: the editor assigns it.
        if side == "hetero" and not proof:
            raise ValueError(f"{did}: missing evidence_ref")
        if (
            proof
            and action == "rejected"
            and (proof["result"] != "refuted" or proof["method"] == "orchestrator")
        ):
            raise ValueError(f"{did}: rejection requires independent refutation")
        if proof and action == "fixed" and proof["result"] != "holds":
            raise ValueError(f"{did}: fix requires verified defect")
        if (
            side == "hetero"
            and action == "escalated"
            and proof
            and proof["result"] != "unresolved"
        ):
            raise ValueError(
                f"{did}: escalation requires unresolved verification result"
            )
        if "confirmation_ref" in d:
            if action != "fixed":
                raise ValueError(f"{did}: only a fix can be confirmed")
            revised, _ = frozen(root, k, "revised", False)
            if revised["artifact_sha256"] == r["inputs"][side]["artifact_sha256"]:
                raise ValueError(f"{did}: confirmation refers to the original revision")
            d["confirmation"] = validate_proof(
                root,
                load_proof(root, d["confirmation_ref"]),
                k,
                raw_id,
                side,
                revised,
                True,
            )
        elif side == "hetero" and action == "fixed" and f["severity"] == "blocker":
            raise ValueError(f"{did}: missing independent confirmation_ref")


def _load_assemble():
    import importlib.util
    import sys

    if "assemble_run" in sys.modules:
        return sys.modules["assemble_run"]
    path = Path(__file__).resolve().with_name("assemble_run.py")
    spec = importlib.util.spec_from_file_location("assemble_run", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    sys.modules["assemble_run"] = module
    return module


def main():
    assemble_run = _load_assemble()
    AssembleError = assemble_run.AssembleError
    parse_frame = assemble_run.parse_frame

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    commands = ap.add_subparsers(dest="command", required=True)
    snap = commands.add_parser("capture")
    snap.add_argument("round", type=int)
    snap.add_argument("side", choices=("same", "hetero", "revised"))
    evidence = commands.add_parser("evidence")
    evidence.add_argument("round", type=int)
    evidence.add_argument("defect_id")
    evidence.add_argument("method", choices=METHODS)
    evidence.add_argument("result", choices=RESULTS)
    evidence.add_argument("--side", choices=("same", "hetero"), default="hetero")
    evidence.add_argument("--source", required=True)
    evidence.add_argument("--quote", required=True)
    evidence.add_argument("--fetched-at")
    args = ap.parse_args()
    try:
        frame = parse_frame(args.root / "frame.md")
        if args.command == "evidence":
            write_proof(args, frame)
        else:
            print(json.dumps(capture(args.root, args.round, args.side, frame)))
    except (AssembleError, OSError, ValueError) as exc:
        ap.error(str(exc))


if __name__ == "__main__":
    main()
