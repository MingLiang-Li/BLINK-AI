# BLINK2 input and output contract

- BLINK Numeric uses a headerless SNP-by-sample matrix with space-delimited hard calls 0, 1, and 2. Code 3 represents a missing call. The map identifies SNP ID, chromosome, and position.
- Native phenotype and covariate tables have a `taxa` column followed by numeric fields. BLINK2 consumes them in genotype sample order. The skill aligns by sample ID before invoking BLINK2.
- BLINK-AI merges genotype chunks in numeric order before performing genome-wide GWAS. Input labels are preserved in the reported traits and coordinates.
- The native GWAS table has columns `taxa`, `chr`, `pos`, `maf`, and `p_value`. Here `taxa` identifies the SNP. The result validator checks unique SNPs, coordinates, order, and finite P values and MAF within range. BLINK2 also writes a synchronized `taxa, log10_p` table. The runner checks both tables for consistent order, length and P values with allowance for native rounding and underflow. Only paired NA values indicate unavailable tests. A trait without valid tests fails.
- `--cycle_size` starts at 2,000 SNPs by default. On a block workspace failure, BLINK2 resumes with smaller blocks. Exit code 20 indicates an unrecoverable allocation failure.

See [configuration](configuration.md) for result files and [parameters](parameters.md) for available options.
