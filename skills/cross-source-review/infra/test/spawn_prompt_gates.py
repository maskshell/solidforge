#!/usr/bin/env python3
"""spawn_prompt_gates.py — module J's test matrix: the two PINNED spawn
prompts' builders + self-asserts (csr ADR #14; 1:1 with the proposal
§2.1/§2.2/§4 clauses). Self-contained (rule 7): pure stdlib."""

import importlib.util
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # skills/cross-source-review
REPO = os.path.dirname(os.path.dirname(ROOT))  # repo root
SP = os.path.join(ROOT, "infra", "scripts", "spawn_prompts.py")

_spec = importlib.util.spec_from_file_location("spawn_prompts", SP)
SPM = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SPM)

FAILURES = []
PASSES = []


def check(name, ok, detail=""):
    if ok:
        PASSES.append(name)
    else:
        FAILURES.append(f"{name}: {detail}")
    print(f"  {name}: {'PASS' if ok else 'FAIL — ' + detail}")


CLAIMS = ["CJ1 — the first claim", "CJ2 — the second claim"]


def _spawn_error_on_missing_routing():
    """True iff the builder's assert REFUSES a prompt whose repo-state routing
    rule was stripped (the csr ADR #21 mutation probe)."""
    p = SPM.same_family_prompt(CLAIMS, "/a/b.md", "/c/d.md", [])
    stripped = p.replace("Repo-state routing (csr ADR #21)", "ROUTING-REMOVED")
    try:
        SPM._assert_same_family(stripped, [], CLAIMS)
    except SPM.SpawnPromptError as e:
        return "repo-state routing rule" in str(e)
    return False


def _spawn_error_on_missing_contract():
    """True iff the builder's assert REFUSES a prompt whose output contract
    was stripped (the same mutation probe, csr ADR #23)."""
    p = SPM.same_family_prompt(CLAIMS, "/a/b.md", "/c/d.md", [])
    stripped = p.replace(SPM.OUTPUT_CONTRACT, "CONTRACT-REMOVED")
    try:
        SPM._assert_same_family(stripped, [], CLAIMS)
    except SPM.SpawnPromptError as e:
        return "output contract" in str(e)
    return False


def main():
    scratch = os.path.join(REPO, "workspace", "scratch")
    os.makedirs(scratch, exist_ok=True)

    # --- the presence families ---
    print("Presence families:")
    p = SPM.same_family_prompt(CLAIMS, "/a/b.md", "/c/d.md", [])
    check(
        "presence-families-green",
        all(s in p for s in ("Artifact: /a/b.md", "Authority: /c/d.md"))
        and all(c in p for c in CLAIMS)
        and all(k in p for k in SPM.KIND_VOCABULARY.split(" / ")),
    )
    # csr ADR #21: the repo-state routing rule is a PINNED presence — a built
    # prompt without it must fail the builder's own assert (mutation-closing:
    # the needle in the assert list alone does not observe the raise).
    check(
        "repo-state-routing-pinned",
        "Repo-state routing (csr ADR #21)" in p and _spawn_error_on_missing_routing(),
    )
    # csr ADR #23: the output contract is a PINNED presence — the built prompt
    # carries the shape and the writing rules, the builder's assert refuses a
    # contract-stripped prompt (the ADR #21 mutation-probe pattern), and the
    # block stays content-free: no marker shape may ride in with it.
    check(
        "output-contract-pinned",
        "```json" in p
        and '"defect_id"' in p
        and '"outcome_axis_respected"' in p
        and "nothing else in your final message" in p
        and _spawn_error_on_missing_contract()
        and not any(m in p for m in SPM.MARKER_VOCABULARY),
    )
    w = SPM.web_verifier_prompt(
        {"defect_id": "x-1", "evidence": "claims https://a", "context": "v2"}
    )
    check(
        "web-set-green",
        all(
            s in w
            for s in (
                "claim_id: x-1",
                "Mode: `claim`",
                "The claim text",
                "https://a",
                "v2",
            )
        ),
    )
    check(
        "web-context-caller-supplied-only",
        "(none supplied)"
        in SPM.web_verifier_prompt(
            {"defect_id": "y", "evidence": "e", "suggestion": "fix it"}
        ),
    )

    # --- the three poisoning cases ---
    print("Poisoning cases:")
    # the first two poison the CORPUS with a CLAIM-DUPLICATE PROBE — the
    # detector fires only when a needle is IN the prompt, and a duplicated
    # core claim is the one corpus element guaranteed prompt-side by the
    # presence contract (the honest trigger; the wave-2 review documented
    # why an arbitrary 'POISON' string alone would assert nothing); the
    # third poisons a CLAIM (the marker vocabulary scans the prompt text)
    for name, corpus, claims in (
        (
            "prior-finding-text",
            ["CJ1 — the first claim", "a prior finding's unique text"],
            CLAIMS,
        ),
        (
            "dispositions-note",
            ["CJ2 — the second claim", "disposition note: fixed in r3"],
            CLAIMS,
        ),
        ("marker-shape", [], ['CJ1 — x "action": "rejected" y']),
    ):
        try:
            SPM.same_family_prompt(claims, "/a/b.md", "/c/d.md", corpus)
            check(f"poison-{name}", False, "no refusal")
        except SPM.SpawnPromptError as e:
            check(f"poison-{name}", "leaked" in str(e) or "marker" in str(e))
    # the self-referential claim with the WITHDRAWN phrasal markers passes
    check(
        "self-referential-claim-passes",
        "reconcile rationale"
        in SPM.same_family_prompt(
            ["CJ1 — our reconcile rationale for new_blockers"],
            "/a/b.md",
            "/c/d.md",
            [],
        ),
    )
    # a non-string corpus element refuses (never silently skipped)
    try:
        SPM.same_family_prompt(CLAIMS, "/a/b.md", "/c/d.md", [{"note": "x"}])
        check("nonstring-corpus-refuses", False, "no refusal")
    except SPM.SpawnPromptError as e:
        check("nonstring-corpus-refuses", "non-string" in str(e))

    # --- the corpus-emptiness discipline AT THE GATE ---
    print("Corpus-emptiness discipline (the gate's run-dir fixture):")
    td = tempfile.mkdtemp(dir=scratch, prefix="mj-gate-")
    with open(os.path.join(td, "frame.md"), "w", encoding="utf-8") as fh:
        fh.write(
            "# t\n\n- Artifact: `/a/b.md`\n- Authority: `/c/d.md`\n\n"
            "## Core claims\n- CJ1 — a\n\n## Intake diagnosis\n\n"
            "- Classification: **narrow**\n- Cap: 5\n"
        )
    with open(os.path.join(td, "round1-findings.json"), "w", encoding="utf-8") as fh:
        json.dump({"findings": []}, fh)
    # prior-round artifacts exist -> the CLI (the gate's end-to-end proxy
    # for the caller) must SEED a non-empty corpus and DISCLOSE its
    # filenames-only weakness — the real behavioral assert, wired through
    # main() on this fixture (the wave-2 review replaced a dead generator
    # here with the end-to-end call)
    import subprocess

    r = subprocess.run(
        [sys.executable, SP, td],
        capture_output=True,
        text=True,
    )
    fixture_has_prior = os.path.exists(os.path.join(td, "round1-findings.json"))
    check(
        "emptiness-discipline-end-to-end",
        fixture_has_prior
        and r.returncode == 0
        and "claims source: parse_frame" in r.stdout
        and "coverage note: the CLI corpus seeds" in r.stdout,
        (r.stderr or r.stdout)[:160],
    )
    # the CALLER-side demand, asserted here: the corpus parameter exists
    # precisely so the caller cannot omit it — REQUIRED, never optional
    check(
        "corpus-param-required-not-optional",
        SPM.same_family_prompt.__code__.co_argcount == 4
        and SPM.same_family_prompt.__defaults__ is None,
        "the signature must carry no defaults — REQUIRED, never optional",
    )

    # --- both claims-source branches + the known-good literal ---
    print("Claims-source branches:")
    # parse_frame branch: the fixture above has no run.json
    claims_a, src_a = SPM._load_claims(td)
    check(
        "parse-frame-branch",
        src_a == "parse_frame" and claims_a == ["CJ1 — a"],
        f"got {src_a}: {claims_a}",
    )
    # the KNOWN-GOOD CLAIMS LITERAL (never parse_frame's own output —
    # calling the function makes that comparison tautological)
    check("known-good-literal", claims_a == ["CJ1 — a"])
    # record branch: a run.json carrying core_claims wins
    with open(os.path.join(td, "run.json"), "w", encoding="utf-8") as fh:
        json.dump({"core_claims": ["R1 — from the record"]}, fh)
    claims_b, src_b = SPM._load_claims(td)
    check(
        "record-branch",
        src_b == "record" and claims_b == ["R1 — from the record"],
        f"got {src_b}: {claims_b}",
    )
    # the LIVE witness: module J's own run dir builds via the record branch
    own = os.path.join(
        REPO, "workspace", "cross-source-review", "runs", "20261008-module-j"
    )
    if os.path.isdir(own):
        claims_c, src_c = SPM._load_claims(own)
        check(
            "own-run-record-branch",
            src_c == "record" and len(claims_c) == 3,
            f"{src_c}: {len(claims_c)}",
        )
    else:
        print(
            "  own-run-record-branch: SKIP — the gitignored run dir is absent "
            "on this machine (disclosed, rule 3)"
        )

    # Review-trust claim-audit behavior tests are part of this gate, not dead helpers.
    print("Claim-audit contract:")
    for fn in (test_claim_audit_contract, test_claim_audit_rejects_unbound_observation):
        try:
            fn()
            print(f"  {fn.__name__}: PASS")
        except Exception as exc:  # noqa: BLE001
            FAILURES.append(f"{fn.__name__}: {exc}")
            print(f"  {fn.__name__}: FAIL — {exc}")

    print(f"\n{len(PASSES)} pass, {len(FAILURES)} fail (MJ families)")
    if FAILURES:
        for f in FAILURES:
            print(f"  FAIL: {f}")
        sys.exit(1)
    sys.exit(0)


def _claim_audit_module():
    path = os.path.join(ROOT, "infra", "scripts", "claim_audit.py")
    spec = importlib.util.spec_from_file_location("claim_audit", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _claim_audit_fixture():
    scratch = os.path.join(REPO, "workspace", "scratch")
    os.makedirs(scratch, exist_ok=True)
    td = tempfile.mkdtemp(dir=scratch, prefix="claim-audit-")
    os.makedirs(os.path.join(td, "inputs"), exist_ok=True)
    artifact = "# Artifact\nClaim one is explicit.\n"
    authority = "# Authority\nAuthority says claim one.\n"
    import hashlib

    ah = hashlib.sha256(artifact.encode()).hexdigest()
    uh = hashlib.sha256(authority.encode()).hexdigest()
    with open(os.path.join(td, "inputs", "1-same-artifact.md"), "w") as fh:
        fh.write(artifact)
    with open(os.path.join(td, "inputs", "1-same-authority.md"), "w") as fh:
        fh.write(authority)
    return td, ah, uh, artifact, authority


def test_claim_audit_contract():
    ca = _claim_audit_module()
    td, ah, uh, artifact, authority = _claim_audit_fixture()
    os.makedirs(os.path.join(td, "claims"), exist_ok=True)
    with open(os.path.join(td, "claims", "blind-map.json"), "w") as fh:
        json.dump({"opening_artifact_sha256": ah, "claims": ["C1 — Claim one"]}, fh)
    with open(os.path.join(td, "claims", "shared-map.json"), "w") as fh:
        json.dump({"claims": ["C1 — Claim one", "C2 — Missing"]}, fh)
    with open(os.path.join(td, "claims", "observations.jsonl"), "w") as fh:
        fh.write(
            json.dumps(
                {
                    "claim": "C1 — Claim one",
                    "round": 1,
                    "side": "same",
                    "quote": "Claim one is explicit.",
                    "artifact_sha256": ah,
                    "authority_sha256": uh,
                }
            )
            + "\n"
        )
    result = ca.collect(
        td,
        ["C1 — Claim one", "C2 — Missing"],
        [
            {
                "same_findings": [],
                "hetero_findings": [],
                "hetero_status": "not-run",
                "inputs": {"same": {"artifact_sha256": ah, "authority_sha256": uh}},
            }
        ],
        {"outcome": "converged"},
    )
    assert result["covered"] == ["C1 — Claim one"]
    assert result["observations"][0]["side"] == "same"
    assert result["map_differences"] == {
        "only_blind": [],
        "only_shared": ["C2 — Missing"],
    }


def test_claim_audit_rejects_unbound_observation():
    ca = _claim_audit_module()
    td, ah, uh, _, _ = _claim_audit_fixture()
    os.makedirs(os.path.join(td, "claims"), exist_ok=True)
    with open(os.path.join(td, "claims", "blind-map.json"), "w") as fh:
        json.dump({"opening_artifact_sha256": ah, "claims": ["C1"]}, fh)
    with open(os.path.join(td, "claims", "shared-map.json"), "w") as fh:
        json.dump({"claims": ["C1"]}, fh)
    with open(os.path.join(td, "claims", "observations.jsonl"), "w") as fh:
        fh.write(
            json.dumps(
                {
                    "claim": "C1",
                    "round": 1,
                    "side": "same",
                    "quote": "not in snapshot",
                    "artifact_sha256": ah,
                    "authority_sha256": uh,
                }
            )
            + "\n"
        )
    try:
        ca.collect(
            td,
            ["C1"],
            [
                {
                    "same_findings": [],
                    "hetero_findings": [],
                    "hetero_status": "ok",
                    "inputs": {"same": {"artifact_sha256": ah, "authority_sha256": uh}},
                }
            ],
            {},
        )
    except ValueError as exc:
        assert "quote" in str(exc)
    else:
        raise AssertionError("unbound observation accepted")


if __name__ == "__main__":
    main()
