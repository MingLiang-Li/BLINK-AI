# Native BLINK quality control

`blink2 qc` reads the native BLINK `.pre` and `.pos` bit planes. It can write the filtered dataset in the same format or compute diagnostic reports. `blink2 gwas` also accepts these QC options and runs association on the retained data.


## QC and GWAS in one command

Pass QC options directly to `blink2 gwas`. BLINK2 filters the genotypes, subsets phenotype and covariate rows to the retained samples, and runs the selected BLINK or GLM analysis. Give the phenotype file `study.txt` and, when using existing covariates, the file `study.cov`. Their rows follow the input genotype order.

```sh
blink2 gwas --binary --file study --out results --autosome \
  --mind 0.02 --geno 0.02 --maf 0.01 --mac 20 --hwe 1e-6 0 \
  --missing --freq --hardy --qc-missing-policy mode
```

Any QC option activates pre-GWAS QC. Use `--qc` by itself to activate this stage with the default settings. The standalone QC options described below also work with `gwas`, including `--threads N` and `--memory MiB`. Those two limits apply to the QC stage. The filtered BLINK dataset is saved automatically, so `--make-blink` is optional.

Use `--binary` for a BLINK prefix with `.pre`, `.pos`, `.inf` and a variant map or sidecar. For a single PLINK BED, VCF, VCF.gz, Numeric or HapMap input, use the same format option as for a regular GWAS. The integrated import preserves missing calls so the QC reports measure the input missingness. For an existing BLINK dataset, use a dataset originally imported with `--noimp` if you need to measure the original missingness. The workflow can read metadata from the input format. Supply `--samples FILE` or `--variants FILE` for explicit ordered metadata, including family or phenotype details needed for founder or control-only HWE.

Add `--pca 10 approx` to use ten PCs as covariates alongside any supplied covariates. Add `--indep-pairwise 50 5 0.2` to compute those PCs from the LD-pruned markers. Association analysis uses the markers retained by QC and GWAS preparation.

The main `results.log` records QC settings, retained sample and variant counts, the number of variants removed at each filter, missing-call handling, output paths and GWAS progress. The final association tables use `results` as their prefix. If you pass `--prior`, use the original 1-based marker indices. The workflow remaps retained prior markers and records each mapping or removal. Use a fresh output prefix for each run.

| Saved files | Contents |
| --- | --- |
| `results.qc.pre`, `.pos`, `.val`, `.map`, `.inf` | Filtered native BLINK genotype data with retained missing calls preserved |
| `results.qc.samples.tsv`, `.variants.tsv`, `.sample-indices`, `.variant-indices` | Metadata and original positions for retained samples and markers |
| `results.qc.txt`, `.cov` | Retained phenotype rows and, when available, covariates including any requested PCs |
| `results.qc.smiss`, `.vmiss`, `.afreq`, `.hardy`, `.prune.in`, `.prune.out`, `.eigenvec`, `.eigenval` | Reports, LD lists and PCA output as requested |
| `results.qc.qc.log`, `.qc.json` | Standalone QC log and machine-readable counts and resource summary |
| `results.qc.ready.*` | Separate genotype, map, phenotype and optional covariate files used when preparation changes the data for GWAS |

The BLINK GWAS engine requires complete genotype calls. GWAS preparation skips invariant and entirely missing markers. With `--qc-missing-policy mode` (the default), it fills missing calls on the remaining markers with the most frequent observed hard call at each marker. Use `--qc-missing-policy reject` to stop before association if any of those calls are missing. QC statistics and the original `results.qc.*` dataset use the calls before this preparation step.

## Standalone QC commands

```sh
blink2 qc --file study --out reports --missing --freq --hardy --threads 4 --memory 1024

blink2 qc --file study --out filtered --autosome \
  --mind 0.02 --geno 0.02 --maf 0.01 --mac 20 \
  --hwe 1e-6 0 --make-blink --threads 4 --memory 1024

blink2 qc --file filtered --out ld --autosome \
  --indep-pairwise 50 5 0.2 --threads 4 --memory 1024

blink2 qc --file filtered --out ancestry --autosome \
  --extract ld.prune.in --maf 0.01 --pca 10 approx \
  --threads 4 --memory 1024
```

Thresholds above demonstrate syntax, not a universal study protocol. For large samples, consider a sample-size-adjusted HWE threshold, e.g. `--hwe 1e-5 0.001`, and/or `keep-fewhet`, after assessing the population and study design. `--hardy` only produces a report. `--hwe` filters. HWE is not automatically restricted to controls in PLINK 2 or this command; use the explicit `--hwe-controls` option when appropriate.

| Requested operation | Native option | Output / action |
| --- | --- | --- |
| Sample and variant missingness | `--missing` | `.smiss`, `.vmiss` |
| Sample missingness filter | `--mind F` | Remove samples exceeding F; `.mindrem.id` if any removed |
| Variant missingness filter | `--geno F` | Remove variants exceeding F |
| Allele frequencies | `--freq` | `.afreq`; ALT frequency and observed allele count |
| Minor frequency/count | `--maf F`, `--mac N` | Retain frequency/count at or above threshold |
| Exact Hardy–Weinberg test | `--hardy` | `.hardy`, including ordinary and log10 P |
| HWE filtering | `--hwe P [K] [midp] [keep-fewhet]` | Exclude below P × 10^(-nK) |
| Unphased LD pruning | `--indep-pairwise W[kb] [STEP] R2` | `.prune.in`, `.prune.out` |
| Exact population PCs | `--pca N [meanimpute]` | `.eigenvec`, `.eigenval` |
| Approximate population PCs | `--pca N approx` | Streamed block Krylov approximation; mean-imputed missing calls |
| Retained BLINK data | `--make-blink` | New planes, `.val`, `.inf`, `.map`, sidecars, original index lists |

Other controls: `--keep`, `--remove` (FID IID files), `--extract`, `--exclude` (variant ID files), `--samples`, `--variants`, `--nonfounders`, `--autosome`, `--autosome-num`, `--grm-maf`, `--seed`, `--pca-iterations`, and `--pca-tol`. Run `blink2 qc --help` for the complete interface.

## Input and statistical contract

- Supported genotypes are **biallelic, diploid hard calls**, encoded 0/1/2 copies of ALT and 3 for missing. Dosages, genotype probabilities, polyploid calls, and chromosome-specific haploid rules are not implemented. On human data, select autosomes explicitly; X/Y/MT are rejected when selected. Extra chromosomes are interpreted as diploid, not inferred to be haploid.
- Start with a missing-preserving import (`--noimp`) when using standalone `qc` or pre-existing BLINK input. The QC reports measure the calls present in the BLINK data. Standalone QC saves the retained missing calls. In the integrated workflow, BLINK2 applies the GWAS missing-call policy after QC.
- Dimensions come from `.inf`; variant ordering comes from the six-column variants TSV, or from the legacy three-column `.map`. Plane lengths and optional missing trailers are checked before computation. Reports can be generated without `.val`; filtered output regenerates it using the engine's missing-call convention.
- Ordered metadata defaults to `PREFIX.samples.tsv` and `PREFIX.variants.tsv`. Their headers match the existing export/prepare interface. Integrated GWAS can also read IDs and alleles from raw BED/VCF/HapMap inputs and family/phenotype metadata from FAM. For BLINK or Numeric input without a sample sidecar, read IDs from the first column of `PREFIX.txt`, with FID 0 and founder status for all samples. Standalone QC can use 1-based positions when `.txt` is absent. For BLINK or Numeric input without variant metadata, allele labels `0` and `1` describe numeric genotype coding. These assumptions are logged.
- Frequency and HWE calculations use retained founders by default. `--nonfounders` explicitly includes everyone. LD always uses founders, matching PLINK 2's LD convention. `--hwe-controls` selects control samples using phenotype code 1 in the sample sidecar or the input FAM file. PCA uses retained samples, with the selected frequency estimator for standardization.
- Selection order: initial sample/variant lists and chromosome selection; sample missingness filtering; recomputed variant statistics; variant missingness, MAF/MAC, HWE filters; requested PCA/LD/output. Reports describe the sample-filtered, **pre-variant-filter** statistics. No automatic iterative re-filtering is performed.
- Completely unobserved frequencies and HWE statistics are reported as `NA`. PLINK 2 uses a conventional P=1 for an empty HWE table; neither is evidence of equilibrium. A positive MAF threshold alone does not eliminate all-missing variants, so use `--geno` before PCA.
- Exact HWE uses conditional genotype probabilities with optional mid-P and log-domain extreme-tail calculations. Ordinary P can underflow while `LOG10_P` stays finite. Filtering uses log-P. The large-sample strictness warning/error heuristic of a particular PLINK release is not duplicated; the chosen P and K are applied directly.
- LD uses pairwise complete observations and squared correlation of unphased allele counts. It keeps the higher-MAF member of a correlated pair and resolves MAF ties in favor of the earlier variant. Default `--indep-order 2` scans backward; order 1 is also supported. ID uniqueness, chromosome grouping and increasing positions are checked. Kilobase windows require step 1. Fewer than 50 founders require explicit `--bad-ld` (minimum 2).
- Standalone `qc` writes prune lists for subsequent use with `--extract`. Integrated `gwas` uses the prune list for PCA when both options are present. The association scan uses the markers retained by QC and GWAS preparation.
- PCA standardizes each marker by sqrt(2p(1-p)). Exact PCA defaults to pairwise observation denominators; `meanimpute` uses zero-centered missing calls and a shared marker denominator. Monomorphic, unobserved-frequency and very-low-frequency variants need explicit filtering. `--grm-maf` affects PCA only; an unusually low value requires `yes-really`.
- Approximate PCA is an independently implemented, reorthogonalized **sample-space block Krylov** method, not a bit-for-bit port of PLINK's randomized implementation. Both operate on the mean-imputed relationship matrix. A seed controls reproducibility within this implementation. Compare eigenvalues, residuals and PC subspaces; vector signs and bases within repeated eigenvalues are arbitrary. `.qc.json` includes the maximum relative eigenpair residual and input-pass count. After three Krylov extensions, one convergence probe permits early stopping only if the measured residual is at most `--pca-tol` (default 1e-6). Otherwise all requested extensions run and the final residual is reported. `--pca-tol 0` disables the early probe; `--pca-iterations` changes the maximum. Increase iterations or use exact PCA if approximation error is unsuitable.

## Memory, threads and failure behavior

`--memory MiB` limits the QC-owned workspace plus a conservative reserve (8 MiB plus 0.5 MiB per compute thread). Allocations are overflow-checked, accounted and rejected before exceeding that ceiling. It is **not a hard process RSS limit**: the OS, C runtime, BLAS/LAPACK, page cache and thread implementation can allocate additional memory. The benchmark measures actual child peak RSS separately; do not equate a declared workspace size with measured RSS.

Automatic limits reuse BLINK2's OS/container-aware resource detection. CPU affinity and Linux cgroup v2 limits are considered. The default leaves at least one logical core on multicore machines and reserves at least 25% of available RAM (with the existing conservative headroom floor). An explicit memory ceiling is clamped to available headroom; `require` rejects a conflicting request. Worker count is reduced when the budget cannot support its reserve.

| Stage | Main workspace growth | Implementation |
| --- | --- | --- |
| Missingness/frequency/HWE | O(N + M + B × N/64) | Packed words, SIMD-capable popcounts; fused missingness/report pass when sample filtering is absent; bounded report buffers |
| Sample missingness filtering | Same order, additional pass | Samples must be selected before final variant statistics |
| LD | O(M + T × W × N/64) | Bounded per-worker window and input cache; independent chromosome tasks; reduce worker count if needed |
| Exact PCA | O(N² + BN + NK) | Stream decoded blocks into a relationship matrix; pairwise missingness temporarily needs a second N² denominator matrix |
| Approximate PCA | O(NK² + BN + BK²) | Stream covariance products; never store the full N×M matrix or an M×K² Krylov matrix |
| BLINK filtering/write | O(N + M + B × N/64) | Buffered plane reads, direct packed copy when all samples remain, packed reconstruction after sample filtering |

N=samples, M=variants, B=adaptive block size, W=maximum LD window occupancy, T=active workers, K=requested PCs. Metadata strings and selection lists also consume the accounted workspace. Huge IDs/metadata or very dense kilobase windows can therefore reach the ceiling independently of genotype blocks.

Apple builds use the OS Accelerate BLAS/LAPACK. Large matrix products are partitioned over BLINK's bounded worker pool; individual BLAS calls are set to single-threaded operation to avoid nested parallelism. Non-Apple builds retain a native portable algebra backend; **human-scale PCA performance is not established for that backend**. Portable exact PCA is limited to 2,048 samples. Use of an optimized cross-platform BLAS/LAPACK backend remains necessary before claiming comparable human-scale PCA on Windows/Linux.

Insufficient exact-PCA memory causes an explicit error; the command never silently switches to approximate PCA. Input/output errors, invalid metadata, oversized windows and allocations fail with a nonzero exit. Use fresh output prefixes. A failed run may leave partial files; only exit status 0 plus a completed `.qc.json` indicates a complete run. Existing output files are rejected instead of overwritten. Optional `.txt` output preserves all phenotype columns and checks sample order.
