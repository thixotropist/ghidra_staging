# Experimental Branch Manifest

Experimental branches track the Ghidra master branch, applying a set of standalone patches to provide or explore additional
features.  These branches should be frequently rebased on top of the tip of the Ghidra master branch.  They should be built
with `gradle buildGhidra` and installed locally.

Experimental branches are configured in the `config.toml` file, currently:

```toml
# The authoritative Ghidra source repo and branch to be used for
# rebasing
[ghidra_remote]
origin = "git@github.com:NationalSecurityAgency/ghidra.git"
main_branch = "master"

# The local repo to update via pull from ghidra_remote
[ghidra_local]
directory = "/home/thixotropist/projects/github/ghidra"
main_branch = "master"

# The remote repo hosting the staging area
[this_remote]
origin = "git@github.com:thixotropist/ghidra_staging.git"
main_branch = "main"

# Identify the experimental branches to process and the patch files they depend upon
[[exp_branches]]
name = "exp_riscv"
patches = [
    "0001-Update-RISC-V-vector-and-crypto-SLEIGH-files.patch",
    "0002-Fix-conditional-constant-MULTIEQUAL-placement.patch",
]
```

The python script `operations.py` implements the common workflow:

1. Update the `ghidra_local` repo from the `ghidra_remote` public Ghidra source repo
2. For each experimental branch in `exp-branches` apply and commit one or more local patches as
   branches of `ghidra_local`.
3. Push the experimental branch to Github, where it can be checked out from `git@github.com:thixotropist/ghidra.git`.
   Note that the tip of these branches will be force-pushed on each rebase, with no retention of history.
4. enter `ghidra_local.directory`, checkout and build `exp_branch[].name`, verify the build and proper operation.

These steps should be followed in part with the command `operations.py update`.

## Experimental branches present

### exp_riscv

Add support for RISC-V vector instructions (and a few others) at the RVA23 profile and RVV Version 1.0 level.
The semantic section for these instructions is typically a varadic user pcode chosen for readability in the decompiler
window.  No emulation support is provided.

### pending

Add a variant of `exp_riscv` for use on Linux only, with C++20 support replacing C++11.
