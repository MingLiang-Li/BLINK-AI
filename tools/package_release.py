"""Build the installable ZIP from pinned package files. Run from the repository."""
import hashlib
import json
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "blink-ai"
sys.path.insert(0, str(SKILL / "scripts"))
import analysis_config
import blinkc_runner as runner


def save_json(file, data):
    file.write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())


def build():
    version = (SKILL / "VERSION").read_text().strip()
    manifest = runner.load_manifest()
    if version != runner.VERSION or version != manifest["package_version"]:
        raise ValueError("Inconsistent package version")
    executables = set()
    for item in manifest["engines"]:
        path = runner.bundled_path(SKILL, item["path"])
        info = runner.binary_metadata(path)
        if (any(item[key] != info[key] for key in ["system", "architecture"])
                or runner.sha256_file(path) != item["sha256"] or path.stat().st_size != item["bytes"]):
            raise ValueError("Engine differs from audited manifest: " + item["id"])
        executables.add(path.relative_to(ROOT).as_posix())
    save_json(SKILL / "references/parameters.json", analysis_config.catalogue())
    # Explicit allowlist keeps local run data and caches out of distribution.
    files = {"blink-ai/" + name for name in ("SKILL.md", "INSTALL.md", "VERSION", "bin/manifest.json",
                                             "evals/README.md", "evals/questions.jsonl",
                                             "assets/templates/BLINK_AI_GWAS_template.R",
                                             "assets/gapit/SOURCE.json", "assets/gapit/GPL-2.txt")}
    files.update(executables)
    for pattern in ("scripts/*.py", "scripts/*.R", "references/*.md", "references/parameters.json",
                    "references/blink2/*.md", "references/blink2/*.txt"):
        files.update(p.relative_to(ROOT).as_posix() for p in SKILL.glob(pattern))
    gapit = SKILL / "assets/gapit"
    for name, digest in json.loads((gapit / "SOURCE.json").read_bytes())["files"].items():
        if runner.sha256_file(gapit / name) != digest:
            raise ValueError("Modified GAPIT source: " + name)
        files.add("blink-ai/assets/gapit/" + name)
    receipt = {"version": version, "host": "generic", "platform": "multiplatform",
               "files": {name: runner.sha256_file(ROOT / name) for name in sorted(files)}}
    save_json(SKILL / "PACKAGE.json", receipt)
    files.update(["blink-ai/PACKAGE.json", "install_BLINK_AI.py", "THIRD_PARTY_NOTICES.md"])
    output = ROOT / "releases" / ("blink-ai-v" + version + "-multiplatform.zip")
    with zipfile.ZipFile(output, "w") as archive:
        for name in sorted(files):
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = (0o100755 if name in executables else 0o100644) << 16
            archive.writestr(info, (ROOT / name).read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
    sums = "".join(runner.sha256_file(p) + "  " + p.name + "\n"
                   for p in sorted(output.parent.glob("blink-ai-*.zip")))
    (output.parent / "SHA256SUMS.txt").write_bytes(sums.encode())
    print(output, runner.sha256_file(output))


if __name__ == "__main__":
    build()
