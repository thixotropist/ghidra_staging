The [Github Ghidra repository](https://github.com/NationalSecurityAgency/ghidra) holds many pull requests awaiting developer
reviews.  This is especially true of processor-specific PRs and PRs of more interest to Ghidra community members than to
the Ghidra project sponsors.  This repository seeks to collect experimental Ghidra variants that remain closely aligned
with - and continuously rebased on - the Ghidra master branch.

The initial domain scope is quite narrow.  We want to maintain a long-lived Ghidra source repo branch patched for experiments in
RISC-V 64 bit vector instruction analysis and decompiler block-level transforms.  Initially, that branch includes
components from two pending PRs: [Update RISCV-64 sleigh files to support vector, bit manipulation, and crypto extensions - #5778⁠](https://github.com/NationalSecurityAgency/ghidra/pull/5778)
and [Fix conditional constant MULTIEQUAL placement](https://github.com/NationalSecurityAgency/ghidra/pull/9204).  Both PRs would be
better factored into more specific feature patches, so as to be easier to review and commit to the Ghidra `master` branch.

Workflows are likely to evolve rapidly.  Initial thoughts are:
* Patches are collected in the `patches` directory, with naming conventions TBD.
  Match descriptions and metadata are included to show dependencies.
* Patches are tested for merge conflicts against and rebased onto the tip of the `master` Ghidra branch.
* Community branches are composed by applying a subset of patches against a copy of the `master` Ghidra branch, if and only if
  those patches can be cleanly applied without a merge conflict.  A successful build and deployment is *not* checked.
* Community branches may be tuned for a more narrow set of deployment hosts than the Ghidra master distribution.  In particular,
  branches marked as source libraries are more likely to be tuned for current Linux systems.

Some patch additions may not be related to Ghidra master branch pull requests.
These may be too experimental, too narrowly focused, or not compatible with the main branch gradle build system.
They may be included here as sample code or as research proof-of-concept components useful in estimating future feature
cost and complexity.

One such experimental branch and patch set adds diagnostic logging to the Ghidra decompiler.  This is used to build
*replacement* decompiler executables that may be used as drop-in replacements for the decompiler built in a full Ghidra
`gradle buildGhidra` build and deploy step.