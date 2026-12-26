#!/usr/bin/env python3
"""Offline claim-map and attributed-observation audit for CSR runs.

The audit accepts only durable artifacts under ``<run>/claims``. It never
infers coverage from findings or covered.json: every covered claim needs a
round/side observation whose quote occurs in the bound snapshot.
"""

import argparse
import hashlib
import json
from pathlib import Path

STATUSES = {"ok", "partial", "failed", "degraded", "not-run"}
SIDES = {"same", "hetero"}


def _text(path):
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"unreadable snapshot: {path}") from exc


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid JSON: {path}") from exc


def _claims(value, label):
    if (
        not isinstance(value, list)
        or not value
        or any(not isinstance(x, str) or not x.strip() for x in value)
    ):
        raise ValueError(f"{label} must be a non-empty list of strings")
    if len(value) != len(set(value)):
        raise ValueError(f"{label} contains duplicate claims")
    return value


def _rounds(rounds):
    if not isinstance(rounds, list):
        raise ValueError("rounds must be a list")
    checked = []
    for index, item in enumerate(rounds, 1):
        if not isinstance(item, dict):
            raise ValueError(f"round {index}: expected object")
        if item.get("hetero_status") not in STATUSES:
            raise ValueError(f"round {index}: invalid hetero_status")
        for key in ("same_findings", "hetero_findings"):
            if not isinstance(item.get(key), list):
                raise ValueError(f"round {index}: {key} must be a list")
        inputs = item.get("inputs")
        if not isinstance(inputs, dict) or not isinstance(inputs.get("same"), dict):
            raise ValueError(f"round {index}: same input binding is required")
        for side, binding in inputs.items():
            if side not in SIDES or not isinstance(binding, dict):
                raise ValueError(f"round {index}: invalid input side")
            if (
                not isinstance(binding.get("artifact_sha256"), str)
                or len(binding["artifact_sha256"]) != 64
            ):
                raise ValueError(f"round {index}: invalid artifact digest")
            if "authority_sha256" in binding and (
                not isinstance(binding["authority_sha256"], str)
                or len(binding["authority_sha256"]) != 64
            ):
                raise ValueError(f"round {index}: invalid authority digest")
        checked.append(item)
    return checked


def _map(path, artifact_sha):
    data = _load_json(path)
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected JSON object")
    claims = _claims(data.get("claims"), path.name + ".claims")
    opening = data.get("opening_artifact_sha256")
    if opening != artifact_sha:
        raise ValueError("blind map opening artifact binding does not match snapshot")
    if set(data) - {"opening_artifact_sha256", "claims", "authority_sha256"}:
        raise ValueError("blind map has unknown fields")
    if "authority_sha256" in data and (
        not isinstance(data["authority_sha256"], str)
        or len(data["authority_sha256"]) != 64
    ):
        raise ValueError("map authority_sha256 must be a 64-hex string")
    return claims, data


def _observation(path, run_dir, core_claims, rounds):
    if not path.is_file():
        raise ValueError(f"missing observations: {path}")
    observations = []
    seen = set()
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"observation line {line_no}: invalid JSON") from exc
        if not isinstance(item, dict):
            raise ValueError(f"observation line {line_no}: expected object")
        claim, round_no, side, quote = (
            item.get(k) for k in ("claim", "round", "side", "quote")
        )
        if (
            claim not in core_claims
            or type(round_no) is not int
            or round_no < 1
            or round_no > len(rounds)
        ):
            raise ValueError(f"observation line {line_no}: invalid claim or round")
        if side not in SIDES or not isinstance(quote, str) or not quote.strip():
            raise ValueError(f"observation line {line_no}: side and quote are required")
        round_item = rounds[round_no - 1]
        if side == "hetero" and round_item.get("hetero_status") not in (
            "ok",
            "partial",
        ):
            raise ValueError(
                f"observation line {line_no}: {side} leg was not successful"
            )
        binding = round_item["inputs"].get(side)
        if not binding:
            raise ValueError(f"observation line {line_no}: no captured {side} input")
        artifact = run_dir / "inputs" / f"{round_no}-{side}-artifact.md"
        if not artifact.is_file() or _sha(artifact) != binding["artifact_sha256"]:
            raise ValueError(f"observation line {line_no}: artifact binding mismatch")
        if quote not in _text(artifact):
            raise ValueError(
                f"observation line {line_no}: quote absent from artifact snapshot"
            )
        if item.get("artifact_sha256") != binding["artifact_sha256"]:
            raise ValueError(f"observation line {line_no}: wrong artifact digest")
        if "authority_sha256" in binding:
            authority = run_dir / "inputs" / f"{round_no}-{side}-authority.md"
            if item.get("authority_sha256") != binding["authority_sha256"]:
                raise ValueError(f"observation line {line_no}: wrong authority digest")
            if (
                not authority.is_file()
                or _sha(authority) != binding["authority_sha256"]
            ):
                raise ValueError(
                    f"observation line {line_no}: authority binding mismatch"
                )
        allowed = {
            "claim",
            "round",
            "side",
            "quote",
            "artifact_sha256",
            "authority_sha256",
        }
        if set(item) - allowed:
            raise ValueError(
                f"observation line {line_no}: unknown fields {sorted(set(item) - allowed)}"
            )
        if "authority_sha256" in item and "authority_sha256" not in binding:
            raise ValueError(
                f"observation line {line_no}: authority digest is not bound"
            )
        key = (claim, round_no, side, quote)
        if key in seen:
            raise ValueError(f"observation line {line_no}: duplicate observation")
        seen.add(key)
        observations.append(
            {
                "claim": claim,
                "round": round_no,
                "side": side,
                "quote": quote,
                "artifact_sha256": item["artifact_sha256"],
                **(
                    {"authority_sha256": item["authority_sha256"]}
                    if "authority_sha256" in item
                    else {}
                ),
            }
        )
    return observations


def collect(run_dir, core_claims, rounds, terminal):
    """Return an auditable coverage frame; reject all unbound or fabricated data."""
    root = Path(run_dir)
    claims = _claims(core_claims, "core_claims")
    checked_rounds = _rounds(rounds)
    if not checked_rounds:
        raise ValueError("rounds must contain at least one round")
    claims_dir = root / "claims"
    blind_path = claims_dir / "blind-map.json"
    shared_path = claims_dir / "shared-map.json"
    blind, blind_data = _map(
        blind_path, checked_rounds[0]["inputs"]["same"]["artifact_sha256"]
    )
    shared_data = _load_json(shared_path)
    if not isinstance(shared_data, dict):
        raise ValueError(f"{shared_path}: expected JSON object")
    if set(shared_data) - {"claims", "authority_sha256"}:
        raise ValueError("shared map has unknown fields")
    shared = _claims(shared_data.get("claims"), "shared map claims")
    observations = _observation(
        claims_dir / "observations.jsonl", root, claims, checked_rounds
    )
    covered = sorted({item["claim"] for item in observations})
    unknown = [claim for claim in covered if claim not in claims]
    if unknown:
        raise ValueError(f"observations name unknown claims: {unknown}")
    return {
        "covered": covered,
        "observations": observations,
        "blind_map": {
            "claims": blind,
            "opening_artifact_sha256": blind_data["opening_artifact_sha256"],
        },
        "shared_map": {"claims": shared},
        "map_differences": {
            "only_blind": sorted(set(blind) - set(shared)),
            "only_shared": sorted(set(shared) - set(blind)),
        },
        "coverage_note": "Coverage derives only from attributed observations with snapshot-bound quotes; unmapped or unobserved claims remain uncovered.",
        "terminal": terminal if isinstance(terminal, dict) else {},
    }


def _write_once(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    if path.exists() and path.read_text(encoding="utf-8") != encoded:
        raise ValueError(f"immutable claims artifact differs: {path}")
    path.write_text(encoded, encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    blind = sub.add_parser("blind-map")
    blind.add_argument("run_dir", type=Path)
    blind.add_argument(
        "--claims", required=True, help="JSON array or path to JSON object/array"
    )
    blind.add_argument("--authority-sha256")
    shared = sub.add_parser("shared-map")
    shared.add_argument("run_dir", type=Path)
    shared.add_argument(
        "--claims", required=True, help="JSON array or path to JSON object/array"
    )
    obs = sub.add_parser("observation")
    obs.add_argument("run_dir", type=Path)
    obs.add_argument("--claim", required=True)
    obs.add_argument("--round", type=int, required=True)
    obs.add_argument("--side", choices=sorted(SIDES), required=True)
    obs.add_argument("--quote", required=True)
    obs.add_argument("--artifact-sha256", required=True)
    obs.add_argument("--authority-sha256")
    args = parser.parse_args(argv)
    try:
        if args.command == "blind-map":
            value = (
                Path(args.claims).read_text(encoding="utf-8")
                if Path(args.claims).is_file()
                else args.claims
            )
            loaded = json.loads(value)
            if not isinstance(loaded, (list, dict)):
                raise ValueError("claims must be a JSON list or object")
            claims = loaded if isinstance(loaded, list) else loaded.get("claims")
            artifact = args.run_dir / "inputs" / "1-same-artifact.md"
            if not artifact.is_file():
                raise ValueError("missing opening same-family artifact snapshot")
            data = {
                "opening_artifact_sha256": _sha(artifact),
                "claims": _claims(claims, "blind map claims"),
            }
            if args.authority_sha256:
                data["authority_sha256"] = args.authority_sha256
            _write_once(args.run_dir / "claims" / "blind-map.json", data)
        elif args.command == "shared-map":
            value = (
                Path(args.claims).read_text(encoding="utf-8")
                if Path(args.claims).is_file()
                else args.claims
            )
            loaded = json.loads(value)
            if not isinstance(loaded, (list, dict)):
                raise ValueError("claims must be a JSON list or object")
            claims = loaded if isinstance(loaded, list) else loaded.get("claims")
            _write_once(
                args.run_dir / "claims" / "shared-map.json",
                {"claims": _claims(claims, "shared map claims")},
            )
        else:
            line = {
                "claim": args.claim,
                "round": args.round,
                "side": args.side,
                "quote": args.quote,
                "artifact_sha256": args.artifact_sha256,
            }
            if args.authority_sha256:
                line["authority_sha256"] = args.authority_sha256
            path = args.run_dir / "claims" / "observations.jsonl"
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(line, ensure_ascii=False) + "\n")
    except (
        OSError,
        TypeError,
        AttributeError,
        ValueError,
        json.JSONDecodeError,
    ) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
