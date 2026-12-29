"""Offline unit tests and an optional full example using the distributed ZIP."""
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "blink-ai/scripts"))
import analysis_config as config
import analysis_pipeline as pipeline
import blinkc_runner as runner


class ContractTests(unittest.TestCase):
    def test_engines(self):
        manifest = runner.load_manifest()
        self.assertEqual(len(manifest["engines"]), 4)
        for item in manifest["engines"]:
            native = runner.SKILL_ROOT / item["path"]
            self.assertEqual(runner.sha256_file(native), item["sha256"])
            header = runner.binary_metadata(native)
            self.assertEqual(runner.select_engine(manifest, header["system"], header["architecture"]), item)

    def test_glm_args(self):
        params = dict(config.DEFAULTS["engine"], model="GLM")
        argv = config.engine_argv("blink2", "input", "out", params, 1, ["rs1"])
        self.assertIn("--glm", argv)
        self.assertNotIn("--cov", argv)
        self.assertNotIn("--max_loop", argv)
        params.update(model="BLINK", prior=["rs1"])
        argv = config.engine_argv("blink2", "input", "out", params, 1, ["rs1"])
        self.assertEqual(argv[-3:], ["--prior", "1", "1"])
        self.assertIn("--cov", argv)

    def test_paired_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw, logs = Path(tmp)/"p", Path(tmp)/"log"
            raw.write_text("taxa\tchr\tpos\tmaf\tp_value\nA\t1\t1\t0.2\t0\nB\t1\t2\t0.1\tNA\n")
            header = "taxa\tlog10_p\n"
            logs.write_text(header+"A\t-400\nB\tNA\n")
            rows = list(runner.iter_gwas_rows(raw, logs))
            self.assertEqual(rows[0]["log10_p"], -400)
            self.assertEqual(rows[1]["p_value"], "NA")
            for body in ("A\t-400\n", "A\t-3\nB\tNA\n", "A\t-inf\nB\tNA\n",
                         "A\t-400\nC\tNA\n", "A\t-400\nB\t0\n"):
                logs.write_text(header+body)
                with self.assertRaises(ValueError):
                    list(runner.iter_gwas_rows(raw, logs))

    def test_chunks(self):
        with tempfile.TemporaryDirectory() as tmp:
            entry = {"input": {"format": "vcf", "path": tmp, "layout": "multi"}}
            for file in ("10.vcf", "2.vcf"):
                (Path(tmp)/file).touch()
            self.assertEqual([p.name for p in pipeline.prefixes(entry)], ["2","10"])
            (Path(tmp)/"3.vcf.gz").touch()
            with self.assertRaises(ValueError):
                pipeline.prefixes(entry)

    def test_package(self):
        receipt = json.loads((runner.SKILL_ROOT / "PACKAGE.json").read_bytes())
        self.assertEqual(receipt["version"], runner.VERSION)
        for path, sha in receipt["files"].items():
            self.assertEqual(runner.sha256_file(ROOT / path), sha, path)
        catalogue = json.loads((runner.SKILL_ROOT / "references/parameters.json").read_bytes())
        self.assertEqual(catalogue, config.catalogue())

    @unittest.skipUnless(os.getenv("BLINK_AI_TEST_DEMO")=="1", "Set BLINK_AI_TEST_DEMO=1 for native + R")
    def test_missing_merge(self):
        import format_conversion as formats
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            header = "##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\ta\tb\tc\td\n"
            for i, call in enumerate(["./.", "1/1"], 1):
                row = f"{i}\t12\trs{i}\tA\tG\t.\t.\t.\tGT\t{call}\t0/0\t0/1\t1/1\n"
                (root/f"{i}.vcf").write_bytes((header + row).encode())
            result = pipeline.merge(root, "vcf", root/"merged")
            self.assertEqual(result["merge_method"], "masked_plane_copy")
            formats.convert(result["output_prefix"], "blink", "numeric", root/"numeric")
            calls = (root/"numeric/output/data.dat").read_text().split()
            self.assertEqual(calls, list("30122012"))

    @unittest.skipUnless(os.getenv("BLINK_AI_TEST_DEMO")=="1", "Set BLINK_AI_TEST_DEMO=1 for native + R")
    def test_installed_demo(self):
        with tempfile.TemporaryDirectory(prefix="BLINK AI ") as tmp:
            work = Path(tmp)
            archive = ROOT / "releases" / f"blink-ai-v{runner.VERSION}-multiplatform.zip"
            with zipfile.ZipFile(archive) as z:
                z.extractall(work)
            with zipfile.ZipFile(ROOT / "DEMO_DATA.zip") as z:
                z.extractall(work)
            (work/"examples").mkdir()
            path = work/"examples/demo.json"
            path.write_bytes((ROOT/"examples/demo.json").read_bytes())
            subprocess.run([sys.executable, "install_BLINK_AI.py", "--host", "codex"], cwd=work, check=True)
            cli = work/".agents/skills/blink-ai/scripts/blinkc_runner.py"
            subprocess.run([sys.executable, cli, "run", "--config", path], cwd=work, check=True,
                           env=dict(os.environ, BLINK_AI_INSTALL_R_PACKAGES="false"))
            out = work/"runs/demo"
            manifest = json.loads((out/"manifest.json").read_bytes())
            self.assertEqual(manifest["status"], "completed")
            self.assertEqual(manifest["engine"]["version"], "2.2.1")
            with (out/"results/adjusted.tsv").open() as f:
                rows = list(csv.DictReader(f, delimiter="\t"))
            self.assertEqual(len(rows), 36773)
            self.assertEqual(sum(row["significant"]=="TRUE" for row in rows), 4)
            self.assertEqual(sum(row["p_value"]=="NA" for row in rows), 2)
            self.assertTrue(all(row["q_BH"]=="NA" for row in rows if row["p_value"]=="NA"))
            for plot in ("manhattan", "qq"):
                self.assertTrue((out/f"plots/T0001_{plot}.pdf").read_bytes().startswith(b"%PDF"))
            self.assertTrue((out/"report.html").is_file())


if __name__ == "__main__":
    unittest.main()
