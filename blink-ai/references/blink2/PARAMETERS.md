# BLINK2 functions and parameters

The native interface is shared across macOS, Windows and Linux. Replace `blink2` with `blink2.exe` on Windows.

## 1. Commands

| Command | Function | Arguments |
| :-- | :-- | :-- |
| `gwas` | Import genotypes and run BLINK or GLM, with optional QC before association. | Native options below. For integrated QC, see [QC and GWAS in one command](QC.md#qc-and-gwas-in-one-command). |
| `qc` | Read a BLINK dataset and run quality control. | See [native QC options](QC.md). |
| `import` | Convert genotypes into compact BLINK bit planes | Native options; adds `--compress` |
| `merge` | Convert/merge complete numbered chunks into BLINK | Native options; adds `--multi`; optional `--gwas` |
| `export` | Export BLINK hard calls using explicit metadata | Six positional arguments, section 4 |
| `prepare` | Subset samples and perform marker QC/imputation | Eight positional arguments, section 5 |
| `normalize-vcf` | Extract diploid GT calls into a plain VCF | `INPUT OUTPUT` |
| `normalize-hapmap` | Normalize supported HapMap genotypes | `INPUT OUTPUT` |
| `--help`, `-h` | Print command and option summary | None |
| `--version` | Print the executable version | None |

Legacy flat commands remain available, for example `blink2 --numeric --file study --out results --gwas`. Argument names must match exactly. Unknown options, missing values, invalid ranges and incompatible combinations return a nonzero exit status before entering the old parser.

## 2. Complete native option catalogue

### Files, formats and operations

| Option | Value / default | Actual behavior |
| :-- | :-- | :-- |
| `--file` | Required input prefix; directory with `--multi` | Prefix excludes the format extension. For GWAS, phenotype/covariate paths derive from this prefix. Maximum accepted path length: 850 bytes. |
| `--out` | Required output prefix | Parent directory must exist. Must differ from `--file`. Existing output files can be overwritten; choose a new prefix. |
| `--numeric` | Flag | Import `PREFIX.dat` plus `PREFIX.map`. |
| `--plink` | Flag | Import SNP-major `PREFIX.bed` plus `.bim` and `.fam`. |
| `--hapmap` | Flag | Import `PREFIX.hmp`. Supports biallelic two-letter calls and standard IUPAC heterozygotes; use numeric chromosome tokens for GWAS. |
| `--binary` | Flag | Read existing BLINK `.pre`, `.pos`, `.val`, `.map` files for ordinary GWAS. Integrated QC also uses `.inf` for dimensions and can rebuild `.val`. |
| `--vcf` | Flag | Select VCF input; use `--uvcf` or `--zvcf` for an explicit suffix. |
| `--uvcf` | Flag | Read `PREFIX.vcf`; implies VCF. Cannot combine with `--zvcf`. |
| `--zvcf` | Flag | Read `PREFIX.vcf.gz`; implies VCF. Cannot combine with `--uvcf`. |
| `--gwas` | Flag; implicit in `gwas` | Run association after import/merge. Default model: BLINK. |
| `--compress` | Flag; implicit in `import` | Convert a single input to BLINK and stop. Cannot combine with GWAS or `--recode`. |
| `--multi` | Flag; implicit in `merge` | Scan a directory, import chunks and append markers in numeric filename order. It does not run separate chromosome GWAS jobs. |
| `--recode` | Flag, legacy export | Use the format flag to select HapMap, VCF, Numeric or PLINK output from BLINK. The legacy path may substitute A/T alleles when metadata is unavailable. Prefer `export`, which requires explicit metadata. `--binary --recode` is unsupported. |
| `--noimp` | Flag for import/merge | Preserve missing calls while converting. Integrated QC preserves missing calls during import and handles them for GWAS after filtering. |
| `--keep` | Flag for legacy BLINK subsetting or `FILE` for integrated QC | The bare flag reads **1-based integer indices** from `INPUT_PREFIX.list`. The form `--keep FILE` in integrated QC reads FID and IID pairs. |

Choose one input format; `--vcf --uvcf` and `--vcf --zvcf` are allowed aliases. A VCF chunk directory must contain either all `.vcf` or all `.vcf.gz`, with consistent sample order. Prefix chunks with **unique nonnegative integers**, such as `1_part.vcf`, `2_part.vcf`, `10_part.vcf`. Duplicate numeric keys and mixed VCF suffixes are rejected. PLINK chunks must have the same FAM order. Other formats also require identical sample order; the executable cannot recover IDs that were never supplied.

### GWAS model and resource controls

| Option | Syntax / default | Actual behavior |
| :-- | :-- | :-- |
| `--glm` | Flag; absent by default | Run a covariate-adjusted single-marker GLM scan instead of iterative BLINK. Do not combine with `--cov`. |
| `--trait` | `N`; default **1** | Select a 1-based phenotype column after the ID column. **0** processes all traits. It is sequential multi-trait execution, not a multivariate model. |
| `--cycle_size` | Positive integer; default **2000** | Initial SNP count per streamed GWAS block, limited to remaining markers. Conversion has independent controls below; this option no longer sets the Numeric import batch. Automatic halving/retry applies to GWAS workspace allocation. |
| `--max_loop` | Positive integer; default **10** | Maximum number of iterative BLINK loops. GLM does not perform the BLINK selection loop. |
| `--bin_size` | `N VALUE...`; up to **30** positive values in **megabases** | Default `0.000001` Mb = **1 bp**. The first configured bin map is active. Multiple supplied values do not request an automatic grid search. |
| `--bin_selection` | `N VALUE...`; up to **100** positive integers | Default initial cap **1,000,000,000**, effectively bounded by available candidates. When specified, the **first** value sets the active initial cap. Not the number of independently analyzed genomic bins. |
| `--prior` | `N INDEX...`; up to **100** positive integers | **1-based marker indices in the actual retained input order**. Their initial P values are set to `1e-100` for candidate selection. This is not a Bayesian prior, known effect size or guaranteed final inclusion. Indices must be within the marker count; SNP IDs are not accepted by this native CLI. |
| `--cov` | **1** or **2**; default **1** | 1: include supplied covariates in each BLINK iteration. 2: include them in the initial scan only. An intercept is included automatically. Values come from `INPUT_PREFIX.cov`. |
| `--cutoff` | `0 < X <= 1`; default **0.01** | Internal candidate-screening cutoff, used with marker-count correction. It does not change an external report's significance threshold. |

List options include a count: `--bin_size 1 0.01`, `--bin_selection 1 50`, `--prior 2 6 54`. Specify each option once. Do not interpret the default `--cutoff` as a declaration that all reported GWAS results meet a significance threshold.

`blink2 gwas --binary --file study --out results` uses the fixed GAPIT-style internal LD rule in every BLINK round. Candidates follow the C engine's P-value order. The engine reads up to 1,000 variable SNPs at a time, prunes pairs with absolute Pearson correlation above 0.70 within each block, then prunes the block survivors against earlier survivors. Screening stops when more than 50 SNPs survive a completed block or the list ends. BIC evaluates the retained set subject to the engine's model dimension limit, using the C checkpoint schedule and double-precision incremental Cholesky. An unsafe factorization falls back to the original inverse. QC LD pruning has its own parameters.

### Integrated QC

Pass `--mind`, `--geno`, `--maf`, `--mac` or `--hwe` with `blink2 gwas` to filter before association. Add `--missing`, `--freq` or `--hardy` to save the corresponding reports. `--qc` activates QC with the default settings. `--pca N [approx|meanimpute]` adds PCs as GWAS covariates. When `--indep-pairwise` and `--pca` are both present, PCA uses the pruned markers. Association uses the markers retained by QC and GWAS preparation. `--threads N` and `--memory MiB` set QC resource limits. QC and GWAS progress are recorded in `OUTPUT_PREFIX.log`.

The filtered BLINK data use `OUTPUT_PREFIX.qc`, preserving retained missing calls. If GWAS preparation fills missing calls or skips invariant or entirely missing markers, it saves the association input as `OUTPUT_PREFIX.qc.ready`. `--qc-missing-policy mode` fills missing calls on variable markers by default. `--qc-missing-policy reject` stops before association if such calls remain. For integrated QC, `--prior` accepts original marker indices and remaps them after filtering. [Integrated QC usage](QC.md#qc-and-gwas-in-one-command)

### Memory behavior

The default starts at 2,000 SNPs. A failing GWAS block can shrink `2000 → 1000 → 500 → 250 → 125 → 62 → 31 → 15 → 7 → 3 → 1`. The rule is **integer division by two**, not rounding upward. A block smaller than the requested size can occur at the end of the marker set. Completed blocks are retained; the process is not restarted. The reduced size is reused in subsequent blocks and traits.

Reducing the block changes workspace size, not the statistical model. Numerical regression is still required across builds and architectures; bit-for-bit identity across operating systems is not promised. Halving covers the streamed GWAS block buffers, **not every allocation**. Genome-wide arrays, the model matrix, conversion buffers, OS termination, insufficient disk space and an allocation failure even for one SNP can still stop a run. A terminal workspace memory failure uses exit code **20**. GWAS remains serial; conversion threads are configured separately. GPU execution is unavailable.

### Conversion resources

Applies to raw PLINK, VCF/VCF.gz, Numeric and HapMap import in `import`, `merge`, `gwas` and legacy flat commands. Numbered chunks are processed sequentially; encoding within each chunk is parallel. These controls do not parallelize statistical GWAS, export, preparation or normalization.

| Option | Default | Behavior |
| :-- | :-- | :-- |
| `--convert_threads auto\|N` | `auto` | Total conversion thread budget, including the producer. Automatic mode leaves `ceil(available CPUs / 8)` logical CPUs free on multicore machines; one CPU uses one thread. Explicit N is 1–256 and clamped to available CPUs. Memory pressure can reduce it further. |
| `--convert_memory_mb auto\|N` | `auto` | Estimated conversion workspace ceiling in MiB; explicit N must be at least 16. Clamped to the safe available-memory budget. This is not a hard process-RSS limit. |
| `--convert_block_size auto\|N` | `auto` | Upper bound on markers per batch; positive integer. Actual capacity also depends on record width, memory and an internal 65,536-marker maximum. Independent of `--cycle_size`. |

On startup, the converter queries available memory and reserves at least **25%**; on low-memory machines the reserve can rise to half of the available memory. Precisely, the reserve is `max(A/4, min(512 MiB, A/2))`, where A is currently available RAM. Linux also considers process affinity and the readable current cgroup v2 limits. Explicit settings still obey the detected CPU and safe-memory ceilings.

A persistent native pool encodes deterministic marker ranges while the producer reads the next batch. Small inputs run inline to avoid startup overhead. Reusable buffers replace per-record allocation; PLINK uses byte lookup tables. Buffers target at most 32 MiB per budgeted thread, within the memory ceiling. Oversized records reduce batch capacity; failed frame allocations retry with smaller buffers. Order, dosage orientation and legacy imputation tie rules are preserved. Logs show planned CPU/RAM limits, actual worker startup, batch size and progress.

The ceiling covers estimated conversion buffers and thread overhead, not all engine allocations, filesystem cache or another process consuming RAM later. A record that cannot fit safely returns code **20**. Gzip inflation and final writes use one producer, so CPU utilization can remain below the budget when storage, decoding or output is the bottleneck. Allocating unused RAM has no inherent speed benefit.

For an optional manual limit:

```sh
blink2 import --plink --file study --out packed --convert_threads 8 --convert_memory_mb 1024
```

Existing `--binary` input bypasses encoding. BLINK files use copy-on-write cloning on supported macOS/Linux filesystems, native copying on Windows, or a bounded buffered fallback on Unix. Copies remain independent when modified; no hard links are created.

### Unavailable / unsupported options

| Option | Status |
| :-- | :-- |
| `--parallel` | Legacy GWAS parallel branch is inactive. Rejected; use `--convert_threads` for import encoding. |
| `--host`, `--device` | GPU execution is inactive. BLINK2 rejects these options. |
| `--phe`, `--impute` | Use the phenotype file contract or the supported missing-call policies. |

There is no native GS, mixed-model kinship scan, automatic parameter optimization, phenotype simulation, Manhattan/QQ plotting, genomic annotation, effect-size/SE estimation or R dependency installation in this executable.

## 3. Native input and output contracts

| Input | Required files / layout |
| :-- | :-- |
| Numeric | `.dat`: marker rows, sample columns, no header; single-digit codes `0 1 2`, separated by whitespace (spaces/tabs, LF/CRLF accepted). Missing code `3` requires `--noimp` followed by explicit preparation; implicit Numeric missing calls are rejected. `.map`: header `rs chr pos`, then marker ID, chromosome and position. |
| PLINK binary | `.bed` SNP-major, `.bim` six columns, `.fam` six columns. BLINK dosage counts BIM A1 in the native import. Preserve allele metadata when exporting. |
| VCF / VCF.gz | Biallelic diploid hard calls with a GT field. Prefer normalized GT-only input; multi-allelic, haploid, indel dosage and probabilistic fields are outside the validated common conversion contract. |
| HapMap | `.hmp`: 11 metadata columns followed by sample columns. Use numeric chromosome names for GWAS; two-letter biallelic SNP calls and standard IUPAC heterozygotes are supported. |
| BLINK | `.pre` high and `.pos` low little-endian 64-bit genotype planes; `.val` per-marker sum of squared dosages; `.map` coordinates. Keep `.inf` when available. Sample count must agree with the phenotype or sidecars used for preparation/export. |
| Phenotype | `INPUT_PREFIX.txt`: header `taxa TRAIT...`, then sample ID and numeric trait values in **exact genotype sample order**. The engine does not join by sample ID. Supported phenotype missing tokens are discussed below. |
| Covariates | Optional `INPUT_PREFIX.cov`: header `taxa COVARIATE...`, then sample ID and numeric covariates in the same order. Supply a finite, full-rank matrix without an extra intercept. |

The legacy phenotype reader uses C numeric scanning and can recognize numeric `NaN` as missing, then analyzes the remaining rows for the selected trait. Prefer explicit preprocessing and finite numeric values. The R token `NA`, `-9`, empty cells and arbitrary text are **not** a safe native missing-value contract. The executable does not provide the skill's comprehensive ID alignment, duplicate-ID checks, policy configuration or report validation. For biological analyses, use BLINK-AI or perform those checks yourself.

In merge mode, `--file parts` means phenotype `parts.txt` and optional covariates `parts.cov`, **next to** the `parts/` directory. It does not search arbitrary phenotype paths inside the directory.

Main GWAS outputs:

- `OUTPUT_PREFIX.log`: configuration, progress, timing, errors and block-size reductions. The banner includes local start time with UTC offset and hostname.
- `OUTPUT_PREFIX_TRAIT_GWAS_result.txt`: per-marker table with `taxa`, `chr`, `pos`, `maf`, `p_value`. Here `taxa` is the **marker ID**, not a sample ID. Native P-value text precision is limited by the retained output formatter.
- `OUTPUT_PREFIX_TRAIT_GWAS_log10P.txt` stores `taxa` and `log10_p` in the same order. NA marks an unavailable test in both tables.
- Native temporary/intermediate files may also be generated. Import and merge retain BLINK bit planes and the map. A single-input GWAS may remove temporary planes after finishing.

For model assessment, inspect the complete table, marker count, finite P values and matching marker coordinates; exit status alone is insufficient. A zero selected-pseudo-QTN count is not itself proof that the GWAS table is invalid.

## 4. Metadata-preserving export

```text
blink2 export BLINK_PREFIX SAMPLES_TSV VARIANTS_TSV FORMAT OUTPUT_PREFIX MARKER_COUNT
```

| Argument | Meaning |
| :-- | :-- |
| `BLINK_PREFIX` | Existing bit-plane prefix. Reads `.pre` and `.pos`. |
| `SAMPLES_TSV` | Ordered sample metadata; exact seven-column header below. |
| `VARIANTS_TSV` | Ordered marker metadata; exact six-column header below. |
| `FORMAT` | `numeric`, `plink`, `hapmap`, `vcf`, or `vcf_gz`. |
| `OUTPUT_PREFIX` | Destination prefix, distinct from input. |
| `MARKER_COUNT` | Positive expected marker count, checked against the variant rows and plane lengths. |

Headers are tab-separated and case-sensitive:

```text
sample_id	fid	iid	father	mother	sex	phenotype
snp_id	chromosome	position	ref	alt	cm
```

Dosage `0/1/2` means zero/one/two copies of `alt`; `3` means missing. REF/ALT must be known, distinct single-base A/C/G/T alleles. Do not invent them for Numeric/BLINK data with unknown allele coding. Sidecars must describe the actual input order and reference orientation. The executable does not automatically reconstruct sidecars during legacy import. BLINK-AI's conversion workflow supplies and validates them.

Outputs: `.dat + .map`, `.bed + .bim + .fam`, `.hmp`, `.vcf`, or `.vcf.gz`. VCF export retains GT hard calls, not phase, INFO, FILTER, QUAL, dosage probabilities or other FORMAT fields. HapMap export writes placeholder non-genotype metadata. Numeric output does not embed sample IDs or allele labels; keep the sidecars alongside it.

Example, with existing sidecars and 120 markers:

```sh
blink2 import --vcf --uvcf --file study --out hub --noimp
blink2 export hub study.samples.tsv study.variants.tsv plink converted 120
```

These are import-to-hub and export stages within the same executable. They are not an automatic arbitrary-file converter: metadata creation, ID alignment and loss decisions remain required. All six representations are connected through the BLINK hub subject to this hard-call/metadata contract.

## 5. Preparation and QC

```text
blink2 prepare INPUT_PREFIX OUTPUT_PREFIX SAMPLES_TSV VARIANTS_TSV KEEP_INDICES POLICY MAF_MIN MISSING_MAX
```

| Argument | Meaning |
| :-- | :-- |
| `INPUT_PREFIX` | BLINK bit-plane input. |
| `OUTPUT_PREFIX` | New BLINK dataset. |
| `SAMPLES_TSV`, `VARIANTS_TSV` | Same ordered sidecar contracts as export. |
| `KEEP_INDICES` | `-` for all samples, otherwise a whitespace-separated file of **zero-based** sample indices in desired output order. Duplicates/out-of-range entries are rejected. This differs from legacy `--keep`. |
| `POLICY` | `reject` or `mode`. Reject missing calls in retained markers, or replace them with the most frequent observed hard-call genotype. Ties choose the lowest code. |
| `MAF_MIN` | Inclusive minimum observed minor-allele frequency, `0` to `0.5`. |
| `MISSING_MAX` | Inclusive maximum missing-call rate, `0` to `1`. |

QC is calculated after sample selection and before imputation. Markers with fewer than two distinct observed dosages, including constant heterozygotes, are removed. Completely missing markers are removed. There is no HWE filter or probabilistic imputation.

Outputs: `.pre`, `.pos`, `.val`, `.map`, `.inf`, `.samples.tsv`, `.variants.tsv`, `.qc.tsv`. The JSON summary on standard output reports selected samples, markers read/retained and imputed calls. `.qc.tsv` reports per-marker missingness, observed MAF, retention and imputation counts. Preparation does not rewrite phenotype/covariate tables; reorder/subset those to match the new samples before GWAS.

Example: keep all samples, require MAF at least 0.05, permit at most 10% missingness, then mode-impute retained calls:

```sh
blink2 prepare hub ready study.samples.tsv study.variants.tsv - mode 0.05 0.10
```

## 6. Normalization helpers

`blink2 normalize-vcf INPUT OUTPUT` reads plain/gzip input through zlib, locates GT within FORMAT, and writes **plain, GT-only** VCF. Phase and non-GT fields are discarded; calls containing a missing allele become missing. This helper does not perform full variant QC or allele normalization.

`blink2 normalize-hapmap INPUT OUTPUT` accepts supported IUPAC/two-letter biallelic A/C/G/T calls and expands them to two letters. **Chromosomes are temporarily replaced by `1`** for the legacy importer. Restore original marker coordinates from a sidecar before analysis/export. This is an internal-format helper, not a standalone coordinate-preserving conversion.

## 7. Exit status and resource planning

| Code | Meaning |
| :-- | :-- |
| `0` | Command returned normally; inspect output integrity as well. |
| `2` | CLI/metadata validation or conversion-extension failure. |
| `10` | Native I/O failure where propagated. |
| `20` | Native memory/workspace failure. |
| `30`–`34` | Native VCF open/header/read/block/GT errors where propagated. |
| `40`–`42` | Native multi-file conversion/append/flush errors where propagated. |
| Other nonzero | Legacy engine failure or OS termination. Some old error paths return `-1` (usually shell status 255); not all errors use the specific codes above. |

GWAS model selection and association kernels run serially. Import uses a separate worker pool controlled by `--convert_threads`, `--convert_memory_mb` and `--convert_block_size`. The GWAS block option `--cycle_size` does not limit the dense model or speed up LD selection.

After LD filtering, let `q` be the retained candidate count plus the intercept. The two dense selection matrices require `16 × q²` bytes in total. At 62,299 retained candidates, `q = 62,300` and these matrices alone require **57.84 GiB**. The genotype planes, covariates and other workspaces add to that requirement. The count printed before LD filtering is an upper bound on the retained count.

BLINK2 checks element and byte counts before allocation. If a model allocation returns a failure, the engine reports code **20** and logs the requested dimensions and byte count. It does not drop candidates to fit RAM. On systems with memory overcommit, the OS can terminate the process after an allocation succeeds.

Use fast local storage and a fresh output prefix. Existing BLINK inputs avoid re-encoding. Ordinary GWAS still copies the planes, values and map to the output prefix. `--trait 0` shares the initial import or copy across traits. Concurrent jobs need separate output prefixes and enough free memory and storage.
