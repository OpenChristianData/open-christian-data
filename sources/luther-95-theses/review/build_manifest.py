"""Write the hash-bound source manifest for the Luther 95 Theses candidate."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from build.tei import luther_95_theses_oracle as oracle  # noqa: E402
from build.tei import luther_95_theses_reconstruction as reconstruction  # noqa: E402


def sha(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


AUTHORITIES = [
    ("retained-pg274-text", "sources/luther-95-theses/pg274.txt", "primary-source"),
    ("source-attribution-readme", "sources/luther-95-theses/README.source.md", "source-attribution-readme"),
    ("reconstruction-profile", "sources/luther-95-theses/luther-95-theses.reconstruction-profile.json", "complete-source-feature-profile"),
    ("validation-policy", "sources/luther-95-theses/luther-95-theses.validation-policy.json", "independent-validation-policy"),
    ("source-accountability-schema", "sources/luther-95-theses/luther-95-theses.source-accountability.schema.json", "complete-source-accountability-schema"),
    ("tei-p5-xsd", "ocd_kernel/tei/vendor/xsd/tei_all.xsd", "tei-validation-schema"),
    ("candidate-package-schema", "ocd_kernel/reconstruction/schemas/candidate-package-v1.schema.json", "candidate-package-schema"),
    ("work-identity-config", "library/works/luther-95-theses/work.json", "work-identity-config"),
    ("acquisition-selection-authority", "library/works/luther-95-theses/forms/luther-95-theses-english/editions/luther-95-theses-pg274-english/acquisitions/luther-95-theses-pg274-acquired.json", "acquisition-selection-authority"),
]


def main() -> None:
    authorities = []
    for name, relative, role in AUTHORITIES:
        content = (ROOT / relative).read_bytes()
        authorities.append(
            {
                "name": name,
                "path": relative,
                "role": role,
                "bytes": len(content),
                "sha256": sha(content),
            }
        )
    converter_path = "build/tei/luther_95_theses_reconstruction.py"
    validator_path = "build/tei/luther_95_theses_oracle.py"
    package_schema_path = "ocd_kernel/reconstruction/schemas/candidate-package-v1.schema.json"
    manifest = {
        "contract": "ocd-source-manifest-v1",
        "source_id": "luther-95-theses-pg274-english-retained",
        "work_id": "luther-95-theses",
        "edition_id": "luther-95-theses-pg274-english",
        "acquisition_id": "luther-95-theses-pg274-acquired",
        "issue_url": "https://github.com/OpenChristianData/open-christian-data/issues/1",
        "source_selection": {
            "authority": "retained-pg274-text",
            "selection": "English work only (retained lines 38-47, 52-56, 58-65, and 67-408). Project Gutenberg wrapper and license, the Project Wittenberg conversion notice, and the separate Latin Disputatio remain in the retained file and are excluded from the English TEI.",
        },
        "authorities": authorities,
        "converter": {
            "id": reconstruction.CONVERTER_ID,
            "version": reconstruction.CONVERTER_VERSION,
            "callable": "_convert",
            "implementation_path": converter_path,
            "implementation_sha256": sha((ROOT / converter_path).read_bytes()),
        },
        "validator": {
            "id": oracle.ORACLE_ID,
            "version": oracle.ORACLE_VERSION,
            "callable": "_oracle",
            "implementation_path": validator_path,
            "implementation_sha256": sha((ROOT / validator_path).read_bytes()),
            "import_closure_sha256": oracle._closure_digest(),
        },
        "package_schema": {
            "path": package_schema_path,
            "sha256": sha((ROOT / package_schema_path).read_bytes()),
        },
    }
    target = ROOT / "sources/luther-95-theses/luther-95-theses.source-manifest.json"
    target.write_bytes((json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    print("wrote", target.relative_to(ROOT).as_posix(), len(target.read_bytes()), "bytes")


if __name__ == "__main__":
    main()
