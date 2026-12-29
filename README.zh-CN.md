# BLINK-AI v0.3.0

[下载 v0.3.0 安装包](https://github.com/MingLiang-Li/BLINK-AI/releases/download/v0.3.0/blink-ai-v0.3.0-multiplatform.zip) · [SHA-256 校验值](releases/SHA256SUMS.txt) · [完整仓库与示例](https://github.com/MingLiang-Li/BLINK-AI/archive/refs/tags/v0.3.0.zip) · [GitHub Release](https://github.com/MingLiang-Li/BLINK-AI/releases/tag/v0.3.0) · [English](README.md)

BLINK-AI 将自然语言请求转换为可复核的分析配置，由 BLINK2 2.2.1 完成基因型转换、合并、质控、PCA 和数量性状 GWAS。Python 负责核对样本和结果，R 与随包提供的 GAPIT 函数负责模拟、绘图和汇总。

## 从 v0.2.9 升级

新版兼容原有的 schema 1 分析配置。请用安装器更新整个技能目录，保留项目中的数据和配置。新版增加独立合并、质控和可选 PCA，并会逐行核对原始 P 值与 `log10_p`。GLM 运行时自动省略迭代参数，如原配置设置了 `engine.prior`，请在切换到 GLM 时清空。

## 安装

需要 Python 3.9 或更新版本。完整 GWAS 还需要 R 和 jsonlite。程序可在项目内安装缺失的 jsonlite。支持 Windows x86-64、Linux x86-64、macOS 11 及以上的 Apple Silicon 和 Intel。Windows 已完成示例实测，其他平台已核对二进制架构和校验值。

解压[安装包](releases/blink-ai-v0.3.0-multiplatform.zip)，在含有 `install_BLINK_AI.py` 的目录执行以下命令。将目标路径换成自己的项目目录。Claude Code 和 TRAE 用户可把 `codex` 换成 `claude` 或 `trae`。

~~~powershell
python install_BLINK_AI.py --host codex --project ../my-project
~~~

安装器会校验文件并备份已有版本。在目标项目打开新会话后，可以直接提出分析需求。

> 用 BLINK-AI 核对基因型、表型和协变量中的样本 ID。将 vcf_split_iid 目录的六个分片合并，分析 phenotypes.txt 中的 Faridpur_Aberdeen_phe，使用 covariates.cov 的 PC1–PC4，保留 MAF ≥ 0.01 的位点。输出 Bonferroni 校正结果、曼哈顿图、QQ 图和报告。

## 在完整仓库运行示例

在含有 `DEMO_DATA.zip` 和 `examples` 的仓库根目录执行。首次运行前解压一次。Linux 或 macOS 可将 `python` 换成 `python3`，若解压工具未保留执行权限，先执行 `chmod +x blink-ai/bin/*/blink2`。

~~~powershell
python -m zipfile -e DEMO_DATA.zip .
python blink-ai/scripts/blinkc_runner.py setup-environment --project-root .
python blink-ai/scripts/blinkc_runner.py inspect-environment --profile gwas
python blink-ai/scripts/blinkc_runner.py run --config examples/demo.json
~~~

查看 `runs/demo/report.html` 和 `runs/demo/results/adjusted.tsv`。重复运行时请修改 [示例配置](examples/demo.json) 的 `output.run_dir`，已有目录会被拒绝。配置内的相对路径以 JSON 文件所在目录为准。

Windows 实测纳入 413 个基因型样本，其中 304 个样本具备该性状观测值。36,901 个位点经质控保留 36,773 个，36,771 个有效检验中有 4 个通过 Bonferroni 校正（α = 0.05）。另外 2 个位点的检验结果为 `NA`，完整表保留这两行，校正与作图时排除。显著 SNP 数量不代表独立因果位点数量。

## 单独合并和质控

下列步骤无需表型或 R。合并保留缺失基因型，核对样本顺序、位点标识、坐标和基因型。质控命令使用 BLINK 前缀。

~~~powershell
python blink-ai/scripts/blinkc_runner.py merge --from vcf_gz --input DEMO_DATA/vcf_split_iid --output-dir merged
python blink-ai/scripts/blinkc_runner.py qc --file merged/output/data --out filtered --missing --freq --hardy --maf 0.01 --make-blink
python blink-ai/scripts/blinkc_runner.py convert --from blink --input filtered --to plink --output-dir plink_export
~~~

核对 `merged/merge.json`、`filtered.qc.json` 和 `plink_export/conversion.json`。`--hardy` 生成报告，`--hwe` 才执行过滤。请根据研究设计选择过滤条件，并保留转换后的样本和等位基因信息文件。

## 自定义分析

- `engine.model` 可选 `BLINK` 或 `GLM`。`engine.trait` 设为 0 时依次分析全部性状。也可以用 `phenotype.traits` 指定名称。
- 默认拒绝质控后仍有缺失的基因型。显式设置 `qc.genotype_missing` 为 `mode` 后按位点众数填补。表型中的 -9 会作为数值处理。
- 默认不计算主成分。如需从准备好的基因型估计主成分，可加入 `"pca": {"count": 4, "method": "approx", "grm_maf": 0.05}`。计算出的主成分会追加到外部协变量中，注意避免重复。Windows 和 Linux 版精确 PCA 最多支持 2,048 个样本。
- `log10_p` 保存 log10(P)。曼哈顿图使用其相反数。原始 P 值下溢为 0 时仍可区分峰高。

[配置说明](blink-ai/references/configuration.md) · [BLINK2 参数](blink-ai/references/blink2/PARAMETERS.md) · [质控与 PCA](blink-ai/references/blink2/QC.md) · [第三方组件](THIRD_PARTY_NOTICES.md)
