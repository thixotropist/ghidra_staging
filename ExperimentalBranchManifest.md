# Experimental Branch Manifest

The first experimental branch using this staging repository is something that will never be merged entirely into Ghidra.
It is intended to research alternatives for improving Ghidra's decompiler handling of RISC-V vector instruction sequences,
both to recognize common sequences similar to `memcpy` and to understand how Ghidra's type propagation algorithms can adapt
to those instructions.

This branch replaces the existing Ghidra decompiler with a decompiler tuned for:
* a basic plugin capability, where processor-specific Rules and Actions can be loaded at runtime and kept out of the common Ghidra decompiler build.
* building on Linux, not Windows or Apple
* C++20 standard rather than the default C++11 standard
* build with a C++ logging subsystem imported by the build system
* build with Bazel rather than gradle or Makefile
* added decompiler Inspection methods to help identify internal state and integrity rules
* added decompiler block editing support to convert simple iterative vector blocks into pcode calls

No support of Ghidra code emulation is attempted in this branch.  The entire emphasis is on making the decompiler window useful
in code inspection.
