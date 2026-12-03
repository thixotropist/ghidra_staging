The [Github Ghidra repository](https://github.com/NationalSecurityAgency/ghidra) holds many pull requests awaiting developer
reviews.  This is especially true of processor-specific PRs and PRs of more interest to Ghidra community members than to
the Ghidra project sponsors.  This repository seeks to collect support experimental Ghidra variants that remain closely aligned
with - and continuously rebased on - the Ghidra master branch.

The initial domain scope is quite narrow.  We want to maintain a long-lived Ghidra source repo branch patched for experiments in
RISC-V 64 bit vector instruction analysis and decompiler block-level transforms.  Initially, that branch should include
components from two pending PRs: [Update RISCV-64 sleigh files to support vector, bit manipulation, and crypto extensions - #5778⁠](https://github.com/NationalSecurityAgency/ghidra/pull/5778)
and [Fix conditional constant MULTIEQUAL placement](https://github.com/NationalSecurityAgency/ghidra/pull/9204).  Both PRs would be
better factored into more specific feature patches, so as to be easier to review and commit to the Ghidra `master` branch.

Workflows are likely to evolve rapidly.  Initial thoughts are:
* this repository may be included as a git submodule under a fork of the Ghidra master repo
* patches are collected in the `patches` directory, with naming TBD.  Match descriptions and metadata are included to show
  dependencies.
* patches are tested against and rebased onto the tip of the `master` Ghidra branch.
* community branches are composed by applying a subset of patches against a copy of the `master` Ghidra branch, if and only if
  those patches can be cleanly applied without conflict.
* community branches may be tuned for a more narrow set of deployment hosts than the Ghidra master distribution.

Future patch additions may not be related to master branch Ghidra pull requests.  These may be too experimental or too narrowly focused.  They may be included here as sample code or as research proof-of-concept components useful in estimating future feature
cost and complexity.