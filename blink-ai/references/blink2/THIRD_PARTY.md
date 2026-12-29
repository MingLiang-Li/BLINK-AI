# Components and attribution

**BLINK**<br>
Written by: Mingliang Li<br>
Designed by: You Tang, Meng Huang, Zhiwu Zhang<br>
Website: https://zzlab.net

The retained engine source carries its original copyright notice. This organization and build do not grant additional rights to the algorithm source. Source archives are separate maintainer materials; binary-only packages exclude algorithm C source.

**vcflib C support**<br>
The existing BLINK VCF reader and base utilities are retained with their original source notices.

**zlib 1.4**<br>
Copyright Jean-loup Gailly and Mark Adler. Statically linked compression library; see [ZLIB-LICENSE.txt](ZLIB-LICENSE.txt). Official source: https://zlib.net/; source archive SHA-256: `02dd159783677a749c04adbdd02b55b8a2bcc7e054f51b76b549199a916ad584`.

**Build toolchain**<br>
Cross-platform release builds use Zig 0.17.1, obtained from https://ziglang.org/download/ and verified against its published SHA-256. macOS builds use Apple Clang. Compilers are not required to run BLINK2 and are not included in runtime archives.

**QC linear algebra**<br>
Apple source builds link the operating system's Accelerate framework for BLAS/LAPACK. Other targets use the portable native backend. PLINK 2 documentation/source is used for semantic comparison and separate validation only; it is not linked or bundled as a BLINK runtime dependency. See [QC.md](QC.md).
