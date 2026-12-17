"""Challenge and fresh-process determinism evidence for the Luther candidate."""

from __future__ import annotations

import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from lxml import etree


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from build.tei import luther_95_theses_oracle as oracle  # noqa: E402
from ocd_kernel.reconstruction import contract  # noqa: E402


MANIFEST_REL = "sources/luther-95-theses/luther-95-theses.source-manifest.json"
RESULT_REL = "sources/luther-95-theses/review/challenge-results.json"
TEI = "http://www.tei-c.org/ns/1.0"
NS = {"t": TEI}
PACKAGE_FILES = (
    "README.source.md",
    "content.tei.xml",
    "manifest.json",
    "provenance.json",
    "source-accountability.json",
    "unresolved.jsonl",
)
OUTPUT_FILES = ("package", "validation.json", "text-quality.json")


def sha_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def canonical(value: object) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        + "\n"
    ).encode("utf-8")


def digest_tree(root: Path) -> dict[str, str]:
    digests: dict[str, str] = {}
    for relative in OUTPUT_FILES:
        target = root / relative
        if target.is_dir():
            for item in sorted(target.iterdir()):
                if item.is_file():
                    digests[f"{relative}/{item.name}"] = sha_bytes(item.read_bytes())
        else:
            digests[relative] = sha_bytes(target.read_bytes())
    return digests


def run_runner(destination: Path, cwd: Path) -> subprocess.CompletedProcess[str]:
    environment = dict(os.environ)
    environment["PYTHONPATH"] = str(ROOT) + os.pathsep + environment.get("PYTHONPATH", "")
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "build.tools.reconstruct_candidate",
            "--manifest",
            MANIFEST_REL,
            "--destination",
            str(destination),
            "--repository-root",
            str(ROOT),
        ],
        cwd=str(cwd),
        env=environment,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"runner failed ({result.returncode}): {result.stderr[-2000:]}")
    return result


def check_determinism(work: Path) -> dict[str, object]:
    first = work / "run-a"
    second = work / "run-b"
    first_result = run_runner(first, ROOT)
    other_cwd = work / "other-cwd"
    other_cwd.mkdir()
    second_result = run_runner(second, other_cwd)
    first_digests = digest_tree(first)
    second_digests = digest_tree(second)
    identical = first_digests == second_digests and first_result.stdout == second_result.stdout
    if not identical:
        raise RuntimeError("fresh-process runner outputs differ")
    return {
        "fresh_processes": True,
        "different_working_directories": True,
        "identical_bytes": True,
        "identical_summary": True,
        "runner_summary_sha256": sha_bytes(first_result.stdout.encode("utf-8")),
        "file_digests": first_digests,
    }


def reseal(package_dir: Path) -> None:
    manifest_path = package_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for member in manifest["members"]:
        content = (package_dir / member["name"]).read_bytes()
        member["bytes"] = len(content)
        member["sha256"] = sha_bytes(content)
    manifest_path.write_bytes(canonical(manifest))


def tei_mutation(callback):
    def apply(package_dir: Path) -> None:
        path = package_dir / "content.tei.xml"
        root = etree.fromstring(path.read_bytes())
        callback(root)
        path.write_bytes(
            etree.tostring(root, encoding="UTF-8", xml_declaration=True, pretty_print=True)
        )

    return apply


def omit_thesis_95(root: etree._Element) -> None:
    item = root.xpath("//t:item[@n='95']", namespaces=NS)[0]
    item.getparent().remove(item)


def swap_theses_8_23(root: etree._Element) -> None:
    item_8 = root.xpath("//t:item[@n='8']", namespaces=NS)[0]
    item_23 = root.xpath("//t:item[@n='23']", namespaces=NS)[0]
    item_8.text, item_23.text = item_23.text, item_8.text


def alter_thesis_1(root: etree._Element) -> None:
    item = root.xpath("//t:item[@n='1']", namespaces=NS)[0]
    assert item.text is not None and item.text.endswith("repentance.")
    item.text = item.text[: -len("repentance.")] + "penance."


def change_thesis_number(root: etree._Element) -> None:
    root.xpath("//t:item[@n='95']", namespaces=NS)[0].set("n", "96")


def append_thesis_95(root: etree._Element) -> None:
    item = root.xpath("//t:item[@n='95']", namespaces=NS)[0]
    item.text = (item.text or "") + " Amen."


def drop_title_page_line(root: etree._Element) -> None:
    node = root.xpath("//t:div[@type='title-page']/t:p[@n='2']", namespaces=NS)[0]
    node.getparent().remove(node)


def alter_credit(root: etree._Element) -> None:
    node = root.xpath(
        "//t:respStmt[t:resp='candidate reconstruction, checks, and visual review']/t:name",
        namespaces=NS,
    )[0]
    node.text = "Someone Else"


def alter_invocation(root: etree._Element) -> None:
    node = root.xpath("//t:p[@n='invocation']", namespaces=NS)[0]
    node.text = "In the name of our Lord Jesus Christ. Amen."


def inject_paragraph(root: etree._Element) -> None:
    work = root.xpath("//t:div[@type='work']", namespaces=NS)[0]
    paragraph = etree.SubElement(work, f"{{{TEI}}}p")
    paragraph.text = "Invented text not present in the retained source."


def alter_source_digest(root: etree._Element) -> None:
    node = root.xpath("//t:idno[@type='sha256']", namespaces=NS)[0]
    node.text = "0" * 64


def mutate_json_member(name: str, callback):
    def apply(package_dir: Path) -> None:
        path = package_dir / name
        value = json.loads(path.read_text(encoding="utf-8"))
        callback(value)
        path.write_bytes(canonical(value))

    return apply


def alter_accountability(value: dict[str, object]) -> None:
    value["excluded"]["latin_witness_lines"] = 330


def accept_provenance(value: dict[str, object]) -> None:
    value["status"] = "accepted"


def drop_unresolved(package_dir: Path) -> None:
    path = package_dir / "unresolved.jsonl"
    lines = path.read_bytes().splitlines(keepends=True)
    path.write_bytes(b"".join(lines[1:]))


def append_readme(package_dir: Path) -> None:
    path = package_dir / "README.source.md"
    path.write_bytes(path.read_bytes() + b"\nUnreviewed extra claim.\n")


def run_mutations(clean_package: Path, work: Path, manifest) -> list[dict[str, object]]:
    cases = [
        ("omit_thesis_95", tei_mutation(omit_thesis_95), "thesis count drifted"),
        ("swap_theses_8_and_23", tei_mutation(swap_theses_8_23), "thesis 8"),
        ("alter_thesis_1_word", tei_mutation(alter_thesis_1), "thesis 1"),
        ("change_thesis_95_number", tei_mutation(change_thesis_number), "thesis 95"),
        ("append_thesis_95", tei_mutation(append_thesis_95), "thesis 95"),
        ("drop_title_page_line", tei_mutation(drop_title_page_line), "title-page child order drifted"),
        ("alter_credit", tei_mutation(alter_credit), "name element drifted"),
        ("alter_invocation", tei_mutation(alter_invocation), "p element drifted"),
        ("inject_paragraph", tei_mutation(inject_paragraph), "work child order drifted"),
        ("alter_source_digest", tei_mutation(alter_source_digest), "idno element drifted"),
        ("alter_accountability", mutate_json_member("source-accountability.json", alter_accountability), "source accountability drifted"),
        ("accept_provenance", mutate_json_member("provenance.json", accept_provenance), "provenance or metadata drifted"),
        ("drop_unresolved_scope", drop_unresolved, "unresolved scope drifted"),
        ("append_readme_claim", append_readme, "source attribution README drifted"),
    ]
    results: list[dict[str, object]] = []
    for case_id, mutation, expected in cases:
        case_root = work / f"case-{case_id}"
        package_dir = case_root / "package"
        shutil.copytree(clean_package, package_dir)
        mutation(package_dir)
        reseal(package_dir)
        observed = None
        try:
            candidate = contract.CandidatePackage.load(package_dir)
            oracle._oracle(manifest, candidate)
        except ValueError as error:
            observed = str(error)
        rejected = observed is not None and expected in observed
        results.append(
            {
                "id": case_id,
                "expected_error_contains": expected,
                "observed_error": observed,
                "rejected": rejected,
            }
        )
        if not rejected:
            raise RuntimeError(f"mutation {case_id} was not rejected as expected: {observed!r}")
    return results


def check_unsealed_change(clean_package: Path, work: Path) -> dict[str, object]:
    package_dir = work / "unsealed"
    shutil.copytree(clean_package, package_dir)
    path = package_dir / "content.tei.xml"
    path.write_bytes(path.read_bytes().replace(b"repentance.", b"penance.", 1))
    observed = None
    try:
        contract.CandidatePackage.load(package_dir)
    except ValueError as error:
        observed = str(error)
    rejected = observed is not None and "drifted" in observed
    if not rejected:
        raise RuntimeError(f"unsealed candidate change was not rejected: {observed!r}")
    return {"id": "unsealed_tei_change", "observed_error": observed, "rejected": True}


def check_source_mutation(work: Path) -> dict[str, object]:
    workspace = work / "source-workspace"
    manifest_path = ROOT / MANIFEST_REL
    record = json.loads(manifest_path.read_text(encoding="utf-8"))
    (workspace / MANIFEST_REL).parent.mkdir(parents=True)
    shutil.copy2(manifest_path, workspace / MANIFEST_REL)
    relatives = {item["path"] for item in record["authorities"]}
    relatives.add(record["converter"]["implementation_path"])
    relatives.add(record["validator"]["implementation_path"])
    relatives.add(record["package_schema"]["path"])
    for relative in relatives:
        target = workspace / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, target)
    baseline = contract.SourceManifest.load(workspace / MANIFEST_REL, repository_root=workspace)
    source_path = workspace / "sources/luther-95-theses/pg274.txt"
    source_path.write_bytes(source_path.read_bytes() + b"X")
    observed = None
    try:
        contract.SourceManifest.load(workspace / MANIFEST_REL, repository_root=workspace)
    except ValueError as error:
        observed = str(error)
    rejected = observed is not None and "authority bytes drifted" in observed
    if not rejected:
        raise RuntimeError(f"source byte mutation was not rejected: {observed!r}")
    return {
        "baseline_load": "pass",
        "mutated_member": "sources/luther-95-theses/pg274.txt",
        "mutation": "append one byte",
        "observed_error": observed,
        "rejected": True,
        "baseline_manifest_sha256": baseline.sha256,
    }


def main() -> None:
    work = Path(tempfile.mkdtemp(prefix="ocd-luther-challenge-"))
    try:
        determinism = check_determinism(work)
        clean_root = work / "run-a"
        clean_package = clean_root / "package"
        manifest = contract.SourceManifest.load(ROOT / MANIFEST_REL, repository_root=ROOT)
        baseline_candidate = contract.CandidatePackage.load(clean_package)
        baseline = oracle._oracle(manifest, baseline_candidate)
        if baseline.get("status") != "pass":
            raise RuntimeError("baseline oracle did not pass")
        source_authority = check_source_mutation(work)
        package_integrity = check_unsealed_change(clean_package, work)
        mutations = run_mutations(clean_package, work, manifest)
        validation = json.loads((clean_root / "validation.json").read_text(encoding="utf-8"))
        result = {
            "contract": "ocd-luther-95-theses-challenge-results-v1",
            "status": "pass",
            "observed_on": "2026-12-17",
            "source_manifest_sha256": manifest.sha256,
            "candidate_sha256": baseline_candidate.sha256,
            "baseline": {
                "status": baseline["status"],
                "oracle_id": baseline["oracle_id"],
                "oracle_version": baseline["oracle_version"],
                "oracle_result_sha256": baseline["result_sha256"],
                "validation_report_sha256": validation["report_sha256"],
                "validation_status": validation["status"],
                "findings": validation["findings"],
            },
            "determinism": determinism,
            "source_authority_challenge": source_authority,
            "package_integrity_challenge": package_integrity,
            "candidate_mutations": mutations,
            "all_mutations_rejected": all(item["rejected"] for item in mutations)
            and source_authority["rejected"]
            and package_integrity["rejected"],
        }
        if not result["all_mutations_rejected"]:
            raise RuntimeError("not all challenges rejected")
        target = ROOT / RESULT_REL
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        print(
            json.dumps(
                {
                    "status": result["status"],
                    "candidate_mutations": len(mutations),
                    "all_mutations_rejected": result["all_mutations_rejected"],
                    "determinism_identical": determinism["identical_bytes"],
                    "candidate_sha256": result["candidate_sha256"],
                    "target": RESULT_REL,
                },
                ensure_ascii=False,
            )
        )
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
