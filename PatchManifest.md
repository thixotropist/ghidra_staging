# Patch Manifest

>Note: patch naming conventions are likely to evolve rapidly

## 0001-Update-RISC-V-vector-and-crypto-SLEIGH-files.patch

> Based on a pending Ghidra PR [Update RISCV-64 sleigh files to support vector, bit manipulation, and crypto extensions - #5778⁠](https://github.com/NationalSecurityAgency/ghidra/pull/5778).

### Scope

* extends Processors/RISCV Sleigh files
* includes decompiler unit tests and data tests
* tested on RISC-V 64 bit binaries

### Pending actions

This very large patch should be split into multiple pieces:

* split out unit tests and data tests in files `datatests/riscv_isaext_memcpy.xml` and `src/decompile/unittests/riscv_isaext.cc`.
* split out the descriptive text in `data/languages/Readme_isa_extensions.md`
* split scalar crypto support from vector support
* split THead support from vector support

Note that dependencies between these splits may not mean that all patch subsets will build cleanly.

## 0002-Fix-conditional-constant-MULTIEQUAL-placement.patch

> Based on a pending Ghidra PR [Fix conditional constant MULTIEQUAL placement](https://github.com/NationalSecurityAgency/ghidra/pull/9204) after removal of an unrelated commit.

### Scope

* corrects non-fatal decompiler bug placing constant assignments in the wrong block
* tested on RISC-V 64 bit binaries
