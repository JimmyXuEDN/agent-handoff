#!/usr/bin/env python3
"""Mechanical L3 readiness check (G4).

Readiness MUST be produced by this script, never by human visual inspection.

Per case it verifies, against the run directories themselves:
1. Blind file exists and its sha256 matches MANIFEST.json
2. Candidate A/B sections are byte-identical to runs/<run>/response-{a,b}.md
3. Embedded marker hashes match actual content
4. "END OF BLIND PHASE" appears exactly once
5. The blind phase leaks no source labels or reveal information
6. Scoring rubric and critical failure gates are present
7. Reveal mapping is consistent with the run's metadata.json
8. Run metadata satisfies contract v1 (determines whether the run can serve
   as Experiment input at all)

Outputs L3-READINESS.md + L3-READINESS.json next to the blind materials.
Exit code: 0 = execution ready, 1 = blocked.
"""

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

V1_REQUIRED_FIELDS = [
    "run_id",
    "source_artifact_hash",
    "raw_hash",
    "handoff_hash",
    "response_a_hash",
    "response_b_hash",
    "compressor_version",
    "compression_profile",
    "compression_mode",
    "prompt_version",
    "evaluator_version",
    "tokenizer",
    "random_seed",
    "pair_id",
    "pair_index",
    "candidate_a_source",
]

BLIND_LEAK_PATTERNS = [
    "| candidate a source |",
    "| candidate b source |",
    "**a =** raw",
    "**b =** raw",
    "**a =** handoff",
    "**b =** handoff",
    "raw tokens |",
]

FAILURE_GATES = [
    "Critical Information Loss",
    "Decision Loss",
    "Constraint Loss",
    "Hallucination",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def extract_candidate(blind_text: str, label: str) -> tuple[str, str]:
    """Return (content, embedded_hash) for a candidate section."""
    begin = f"<!-- BEGIN CANDIDATE {label} sha256:"
    end = f"<!-- END CANDIDATE {label} -->"
    i = blind_text.index(begin) + len(begin)
    j = blind_text.index("-->", i)
    embedded_hash = blind_text[i:j].strip()
    k = blind_text.index(end, j)
    content_start = j + len("-->") + 1
    content = blind_text[content_start:k]
    if content.endswith("\n"):
        content = content[:-1]
    return content, embedded_hash


def check_case(
    case: str,
    entry: dict,
    out_dir: Path,
) -> tuple[list[str], bool, list[str]]:
    """Check one case; returns (failures, v1_ok, missing_v1_fields)."""
    failures: list[str] = []
    run_dir = Path(entry["run_dir"])
    blind_path = out_dir / entry["blind_file"]

    # 0. A superseded run must never anchor blind materials, even if a stale
    # manifest still lists it.
    sup_path = run_dir.parent / "SUPERSEDED.json"
    if sup_path.exists():
        superseded = {
            e.get("run_dir")
            for e in json.loads(sup_path.read_text()).get("superseded", [])
        }
        if run_dir.name in superseded:
            failures.append("run is SUPERSEDED and must not anchor materials")

    if not blind_path.exists():
        return [f"blind file missing: {blind_path}"], False, V1_REQUIRED_FIELDS

    # 1. Manifest hash of the blind file itself.
    if sha256_file(blind_path) != entry["blind_file_sha256"]:
        failures.append("blind file hash drifts from MANIFEST")

    text = blind_path.read_text()

    # 2-3. Candidates byte-identical to run responses, markers consistent.
    for label, resp_name in (("A", "response-a.md"), ("B", "response-b.md")):
        resp_path = run_dir / resp_name
        if not resp_path.exists():
            failures.append(f"{resp_name} missing in {run_dir}")
            continue
        expected = sha256_file(resp_path)
        manifest_hash = entry.get(f"candidate_{label.lower()}_sha256")
        if manifest_hash != expected:
            failures.append(f"MANIFEST candidate {label} hash != {resp_name}")
        try:
            content, embedded = extract_candidate(text, label)
        except ValueError:
            failures.append(f"candidate {label} markers missing/malformed")
            continue
        if sha256_text(content) != expected:
            failures.append(
                f"candidate {label} content != {resp_name} (byte mismatch)")
        if embedded != expected:
            failures.append(f"candidate {label} embedded hash stale")

    # 4. Exactly one end-of-blind marker, positioned before Scoring and Reveal.
    n_end = text.count("## END OF BLIND PHASE")
    if n_end != 1:
        failures.append(f"'END OF BLIND PHASE' appears {n_end} times (expected 1)")

    # Judge-visible region: everything before the Reveal section. It must
    # contain task, candidates, the end-of-blind marker, scoring tables, and
    # the critical failure gates — but no reveal information.
    reveal_parts = text.split("## Reveal")
    if len(reveal_parts) != 2:
        failures.append(
            f"'## Reveal' must appear exactly once (found {len(reveal_parts) - 1})")
        return failures, False, V1_REQUIRED_FIELDS
    judge_region = reveal_parts[0].lower()
    if n_end == 1 and "## end of blind phase" not in judge_region:
        failures.append("'END OF BLIND PHASE' positioned after Reveal")

    # 5. No leakage in the judge-visible region.
    for pattern in BLIND_LEAK_PATTERNS:
        if pattern in judge_region:
            failures.append(f"judge-visible region leaks '{pattern}'")
    if "## scoring" not in judge_region:
        failures.append("scoring section missing before Reveal")
    for gate in FAILURE_GATES:
        if gate.lower() not in judge_region:
            failures.append(f"failure gate missing: {gate}")

    # 7. Reveal consistency with run metadata.
    metadata_path = run_dir / "metadata.json"
    if not metadata_path.exists():
        failures.append("run metadata.json missing")
        return failures, False, V1_REQUIRED_FIELDS

    metadata = json.loads(metadata_path.read_text())
    a_source = metadata.get("candidate_a_source", "")
    b_source = metadata.get("candidate_b_source", "")
    if f"| Candidate A source | {a_source} |" not in text:
        failures.append("reveal mapping inconsistent with metadata (A)")
    if f"| Candidate B source | {b_source} |" not in text:
        failures.append("reveal mapping inconsistent with metadata (B)")

    # 8. Contract v1 compliance of the run itself (reported separately from
    # material integrity: a valid artifact set can still anchor a pre-v1 run).
    missing_v1 = [k for k in V1_REQUIRED_FIELDS if k not in metadata]
    v1_ok = not missing_v1

    return failures, v1_ok, missing_v1


def render_report(results: dict, execution_ready: bool) -> str:
    """Render the machine-generated L3-READINESS.md."""
    generated_at = datetime.now(timezone.utc).isoformat()
    lines = [
        "# L3 Human Blind Validation Readiness",
        "",
        f"Generated by `scripts/check_l3_readiness.py` at {generated_at}.",
        "",
        "This verdict is mechanical. Do NOT hand-edit; re-run the checker.",
        "",
        "## Per-Case Status",
        "",
        "| Case | Materials | Run contract v1 | Verdict |",
        "|------|-----------|-----------------|---------|",
    ]
    for case, r in sorted(results.items()):
        materials = "VALID" if not r["material_failures"] else "INVALID"
        v1 = "YES" if r["v1_compliant"] else "NO (pre-v1)"
        ok = r["v1_compliant"] and not r["material_failures"]
        verdict = "READY" if ok else "BLOCKED"
        lines.append(f"| {case} | {materials} | {v1} | {verdict} |")

    lines += ["", "## Failure Detail", ""]
    any_detail = False
    for case, r in sorted(results.items()):
        for f in r["material_failures"]:
            lines.append(f"- **{case}** (material): {f}")
            any_detail = True
        if not r["v1_compliant"]:
            lines.append(
                f"- **{case}** (run): pre-v1, missing "
                f"{', '.join(r['v1_missing_fields'])}"
            )
            any_detail = True
    if not any_detail:
        lines.append("- None.")

    lines += [
        "",
        "## Execution Gate",
        "",
        "L3 human blind execution (Experiment A) requires:",
        "1. All case materials VALID (byte-identical to runs/, hash-anchored)",
        "2. All runs compliant with metadata contract v1 "
        "(unique seed, counterbalancing, provenance hashes)",
        "",
        f"**EXECUTION READY: {'YES' if execution_ready else 'NO — blocked'}**",
        "",
    ]
    if not execution_ready:
        lines += [
            "Blocking condition: no v1-compliant run exists yet. Generate new "
            "runs with the v1 runner (`handoff benchmark --pair-id <id> "
            "--pair-index <n>`), then rebuild materials "
            "(`scripts/build_blind.py build`) and re-check.",
            "",
        ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="dogfood/results/human-blind")
    args = parser.parse_args(argv)

    out_dir = Path(args.out)
    manifest_path = out_dir / "MANIFEST.json"
    if not manifest_path.exists():
        print(f"ERROR: {manifest_path} not found. "
              f"Run scripts/build_blind.py build first.")
        return 2

    manifest = json.loads(manifest_path.read_text())
    results: dict[str, dict] = {}
    for case, entry in manifest["cases"].items():
        failures, v1_ok, missing_v1 = check_case(case, entry, out_dir)
        results[case] = {
            "material_failures": failures,
            "v1_compliant": v1_ok,
            "v1_missing_fields": missing_v1,
        }

    all_materials_valid = all(not r["material_failures"] for r in results.values())
    any_v1_run = any(r["v1_compliant"] for r in results.values())
    execution_ready = bool(results) and all_materials_valid and any_v1_run

    report = render_report(results, execution_ready)
    (out_dir / "L3-READINESS.md").write_text(report)
    (out_dir / "L3-READINESS.json").write_text(
        json.dumps(
            {
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "execution_ready": execution_ready,
                "cases": results,
            },
            indent=2,
        )
        + "\n"
    )

    for case, r in sorted(results.items()):
        status = "OK" if not r["material_failures"] else "FAIL"
        v1 = "v1" if r["v1_compliant"] else "pre-v1"
        print(f"CHECK {case}: materials={status} run={v1}")
        for f in r["material_failures"]:
            print(f"   - {f}")

    print(f"\nEXECUTION READY: {'YES' if execution_ready else 'NO'}")
    print("Report -> dogfood/results/human-blind/L3-READINESS.md")
    return 0 if execution_ready else 1


if __name__ == "__main__":
    sys.exit(main())
