# Patch Manifest

>Note: patch naming conventions are likely to evolve rapidly.

Patches are Ghidra source components that may be used in experimental branches. All patches should be rebased as needed
for a clean commit into the tip of the Ghidra master branch.

Patches with names like `0002-Fix-conditional-constant-MULTIEQUAL-placement.patch` are fully compatible with the Ghidra
build environment and intended for eventual commitment.
`gradle buildGhidra` should perform as expected, generating a compatible Ghidra binary distribution as
a zip file.

Patches with names like `EXP0002-RISCV-Scalar-Crypto.patch` are experimental, capturing code that may be of use in some local
Ghidra deployments but not immediately part of an existing or proposed PR.  Some merge conflict resolution may be necessary
to use such patches, especially for core files like `.../certification.manifest`.
`gradle buildGhidra` should perform as expected, generating a compatible Ghidra binary distribution as
a zip file.

Other patches with names like `EXP_SRC_LIB000*.patch` are intended to patch Ghidra source distribution directories
*without* ever running a full `gradle buildGhidra` build and deploy sequence. Such patches can use alternate build systems
like Bazel, include external source dependencies like [spdlog](https://github.com/gabime/spdlog), use alternative build
options such as C++20 instead of C++11, and require more limited platform support such as POSIX.  An experimental decompiler
plugin manager might incorporate such source library patches.

## 0001-Update-RISC-V-vector-and-crypto-SLEIGH-files.patch

Based on a RVA23 profile subset of the pending Ghidra PR
[Update RISCV-64 sleigh files to support vector, bit manipulation, and crypto extensions - #5778⁠](https://github.com/NationalSecurityAgency/ghidra/pull/5778).

### Scope

* extends Processors/RISCV Sleigh files
* includes decompiler unit tests and data tests
* tested on RISC-V 64 bit binaries

## 0002-Fix-conditional-constant-MULTIEQUAL-placement.patch

Based on a pending Ghidra PR [Fix conditional constant MULTIEQUAL placement](https://github.com/NationalSecurityAgency/ghidra/pull/9204) after removal of an unrelated commit.

### Scope

* corrects non-fatal decompiler bug placing constant assignments in the wrong block
* tested on RISC-V 64 bit binaries

## Experimental patches

Experimental patches can still be used in experimental branches.  They may require branch-specific patches to merge manifest
and include file changes before a buildable and useful Ghidra can be achieved.

Some experimental patches are intended only to support experiments in Ghidra, and only on specific platforms.

### EXP0001-Decompiler-RISCV-Tests.patch

Examples of RISC-V decompiler data tests and unit tests.  Not currently used, depends on google test framework.

### EXP0002-RISCV-Scalar-Crypto.patch

RISC-V scalar crypto instructions should not be used when vector crypto instructions are available.

### EXP0003-RISCV-THead-extensions.patch

RISC-V THead custom (not tracked for standardization) extensions.

## Experimental source library patches

>None currently registered here.  Decompiler source patches supporting user plugins are likely in the near future.
