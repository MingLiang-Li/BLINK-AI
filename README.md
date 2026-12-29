<div align="center">

# BLINK-AI v0.3.0

**Run quantitative-trait GWAS with BLINK2 2.2.1, from genotype checks to Manhattan and QQ plots.**

For Codex, Claude Code, TRAE, and compatible hosts.

[Download v0.3.0](https://github.com/MingLiang-Li/BLINK-AI/releases/download/v0.3.0/blink-ai-v0.3.0-multiplatform.zip) · [SHA-256](releases/SHA256SUMS.txt) · [Release notes](https://github.com/MingLiang-Li/BLINK-AI/releases/tag/v0.3.0) · [中文说明](README.zh-CN.md)

</div>

## What's new in v0.3.0

BLINK-AI now bundles one BLINK2 executable per platform. Merge numbered chunks without a phenotype, run standalone QC, or estimate principal components as part of GWAS. The workflow checks each P value against its native `log10_p` result and reports unavailable tests separately.

Existing schema 1 configurations still work. When upgrading from v0.2.9, replace the complete skill directory. The [migration guide](releases/v0.3.0.md) covers changes to the GLM options and output tables.

## Install the skill

The [skill ZIP](releases/blink-ai-v0.3.0-multiplatform.zip) includes the installer and native binaries for **Windows x86-64, Linux x86-64 and macOS 11+ on Apple silicon and Intel**. Extract the ZIP and run the installer from its top-level directory. Replace the project path with your own.

```bash
python install_BLINK_AI.py --host codex --project ../my-project
```

Choose `--host claude` for Claude Code or `--host trae` for TRAE. The installer verifies package hashes and backs up any previous installation. Start a new session in the target project.

## Start with an agent

Give your agent this repository link or the downloaded skill ZIP and ask:

> Read BLINK-AI from the repository link or ZIP I provided. Download or extract the complete skill, read SKILL.md and the full GWAS R template, check the required environment, and use BLINK-AI for my analysis. Install it in this project's skill directory for future sessions.

The agent needs local files, command execution and **Python 3.9+**. The full GWAS workflow also requires **R**. Setup can install `jsonlite` in a project-local library. Conversion, merging and standalone QC can run without R.

## Main features

| Feature | What BLINK-AI does |
|---|---|
| **Merge genotype files** | Combine chromosome or numbered chunks after checking sample identity, sample order, and SNP IDs. Merge before fitting one genome-wide model. |
| **Convert formats** | Convert among PLINK binary, VCF, VCF.gz, Numeric, HapMap, and BLINK, preserving supported hard calls and metadata. |
| **QC and PCA** | Run BLINK2 missingness, frequency, HWE and LD checks. Estimate PCs from prepared genotypes when requested. |
| **Large-scale GWAS** | Run native BLINK or GLM with QC, multiple traits, covariates, sample selection, and configurable model parameters. SNP blocks start at 2,000 and shrink automatically on recoverable block workspace allocation failures. |
| **Plots and reports** | Produce GAPIT Manhattan and QQ plots, Bonferroni/BH-adjusted results, analysis reports, and reproducible run records. |

BLINK2 2.2.1 handles conversion, merging, and GWAS. Bundled GAPIT functions handle phenotype simulation and plotting. [Format requirements](blink-ai/references/format-conversion.md) and [all model settings](blink-ai/references/parameters.md) are documented separately.

## Quick start with example data

Download and unpack the [v0.3.0 repository](https://github.com/MingLiang-Li/BLINK-AI/archive/refs/tags/v0.3.0.zip). It includes [DEMO_DATA.zip](DEMO_DATA.zip) and [examples/demo.json](examples/demo.json). Run these commands from the repository root. Use `python3` where needed on Linux and macOS. If your archive tool dropped Unix execute permissions, run `chmod +x blink-ai/bin/*/blink2` first.

~~~bash
python -m zipfile -e DEMO_DATA.zip .
python blink-ai/scripts/blinkc_runner.py setup-environment --project-root .
python blink-ai/scripts/blinkc_runner.py inspect-environment --profile gwas
python blink-ai/scripts/blinkc_runner.py run --config examples/demo.json
~~~

Open `runs/demo/report.html` and `runs/demo/results/adjusted.tsv`. For a repeat run, choose a new `output.run_dir` in the configuration. The Windows demo used six VCF.gz chunks and supplied PC1–PC4. Of 36,773 retained SNPs, 36,771 yielded valid tests and four passed Bonferroni correction at 0.05. Two unavailable tests remain in the table as `NA`.

## Example prompts

**Merge genotype files**

> Use BLINK-AI to merge the numbered genotype chunks in `vcf_split_iid` into one BLINK dataset. Check sample identities and order, duplicate SNP IDs, and missing calls. Preserve the metadata and report the output location.

**Convert formats**

> Use BLINK-AI to convert the merged genotype dataset to PLINK binary and Numeric formats. Preserve sample IDs, SNP IDs, genomic positions, alleles, and genotype calls.

**Run a genome-wide analysis**

> Use BLINK-AI to perform GWAS for `Faridpur_Aberdeen_phe` in `phenotypes.txt` using the merged genotype dataset and PC1–PC4 from `covariates.cov`. Check sample alignment, apply MAF ≥ 0.01, and run a genome-wide BLINK model. Save corrected association results, GAPIT Manhattan and QQ plots, and the analysis report.

Open the generated `report.html` or `report.md` to review your analysis.

## Use your own files

Give the agent your genotype, phenotype, and covariate paths, and describe your analysis requirements in natural language. Input data and generated outputs stay in your analysis project.

## Learn more

[Detailed usage](blink-ai/references/usage.md) · [Configuration](blink-ai/references/configuration.md) · [Troubleshooting](blink-ai/references/diagnostics.md) · [Feedback](blink-ai/references/feedback.md)

Windows x86-64 passed the packaged Python/R demo. Linux and macOS binaries were checked for architecture and integrity only in this release. The distribution includes native binaries without BLINK algorithm C source.

## Citation

If you use BLINK-AI in your research, please cite the following publications:

- [BLINK: a package for the next level of genome-wide association studies with both individuals and markers in the millions](https://doi.org/10.1093/gigascience/giy154).
- [GWAS Procedures for Gene Mapping in Diverse Populations With Complex Structures](https://bio-protocol.org/en/bpdetail?id=5284&type=0).

Bundled GAPIT components retain their original attribution and license; see [third-party notices](THIRD_PARTY_NOTICES.md).
