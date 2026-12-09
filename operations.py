#!/bin/python
"""
Tools to verify and rebase Ghidra patches and apply them to create
experimental Ghidra branches
"""
import tomllib
import sys
import argparse
from datetime import datetime
from pathlib import Path
from enum import Enum
import git # pip install GitPython may be needed

class PatchStatus(Enum):
    """
    Each registered patch gets a status
    """
    UNKNOWN = 1
    NOT_FOUND = 2
    FAILS_APPLY_CHECK = 3
    READY_TO_MERGE = 4

class BranchStatus(Enum):
    """
    Each registered branch gets a status
    """
    UNKNOWN = 1
    HAS_FAILING_PATCHES = 2
    NEEDS_REBASING = 3

class Patch():
    """
    Track the status of a registered Ghidra patch
    """
    all = []
    def __init__(self, name: str, file_location: str):
        """
        Construct a basic patch with local name and file system location
        """
        self.name = name
        self.status = PatchStatus.UNKNOWN
        self.file_location = file_location
        Patch.all.append(self)
    def set_status(self, status: PatchStatus):
        """
        Update this patch's status
        """
        self.status = status

class ExperimentalBranch():
    """
    Experimental branches apply a subset of patches against the tip of the
    Ghidra development master branch.
    """
    all = []
    def __init__(self, branch_name: str, patches_to_apply: list[Patch]):
        """
        Construct an object describing a registered experimental branch
        """
        self.name = branch_name
        self.patches = patches_to_apply
        ExperimentalBranch.all.append(self)

def prepare_local_repo(repo_dir: str, main_branch_name: str) -> git.Repo:
    """
    Open a new git.Repo to use as the Ghidra baster branch
    """
    print(f"Using {repo_dir}:{main_branch_name} as the reference branch for rebasing")
    main_branch_repo = git.Repo(repo_dir)
    ok_to_proceed = not main_branch_repo.is_dirty()
    if not ok_to_proceed:
        print("This repo has active changes uncommitted - abort")
        sys.exit()
    if main_branch_repo.active_branch.name != main_branch_name:
        main_branch_repo.git.checkout(main_branch_name)
        print(f"\tNote: Switched the local Ghidra repo to the {main_branch_name} branch")
    return main_branch_repo

def pull_main_branch(this_repo, main_branch_name: str):
    """
    Pull from the developers' Ghidra remote into the main branch of our local
    Ghidra repo.
    """
    this_repo.remote(main_branch_name).pull()
    print("Pulled from the Ghidra master remote")

def patches_already_applied(pwd: str, this_repo, patch_list) -> int:
    """
    Count the number of patches that have *not* been previously applied to the
    current branch in this repo
    """
    num_changes = 0
    for pat in patch_list:
        try:
            this_repo.git.execute(["git", "apply", "--check",
                                            "--reverse", f"{pwd}/patches/{pat}"])
        except git.exc.GitCommandError:
            num_changes += 1
    return num_changes

#    try:
#        result = repo.git.execute(["git", "apply", f"{PWD}/patches/{p}"])
#    except git.exc.GitCommandError:
#        ok_to_commit = False
#        print(f"\tPatch {p} failed to apply")
#if ok_to_commit:
#        repo.git.add(A=True)
#        repo.index.commit("rebase to master")

if __name__ == "__main__":
    DESCRIPTION = "rebase a set of Ghidra experimental branches to the Ghidra development tip"
    parser = argparse.ArgumentParser(description=DESCRIPTION)
    parser.add_argument("operation", nargs="?", choices=["check", "update"], default="check")
    args = parser.parse_args()

    # prepare the environment
    with open("config.toml", "rb") as f:
        config = tomllib.load(f)
    NOW = datetime.now().strftime("%Y-%m-%d")
    PWD = Path.cwd()
    REBASE_TO_BRANCH = config["ghidra_developers"]["main_branch"]
    STAGING_REPO_LOCATION = config["ghidra_local"]["directory"]
    # the remote used in STAGING_REPO_LOCATION to access the Ghidra developers'
    # master branch
    REMOTE_UPSTREAM = config["ghidra_local"]["remote_upstream"]
    EXPORTED_BRANCHES = config["exp_branches"]
    VERBOSE = False
    repo = prepare_local_repo(STAGING_REPO_LOCATION, REBASE_TO_BRANCH)
    # pull the Ghidra remote main branch into our local repo
    pull_main_branch(repo, REMOTE_UPSTREAM)
    git_cmd = repo.git
    local_branches = [head.name for head in repo.heads]
    PATCH_DIR = Path(f"{PWD}/patches")

    # check all patches - whether used or not - for applicability against
    # the local Ghidra repo main branch
    all_patches = [f for f in PATCH_DIR.iterdir() if f.is_file()]
    all_patches.sort()
    for patch_file in all_patches:
        file_name = patch_file.name
        patch_location = str(patch_file.resolve())
        print(f"Checking patch {file_name}")
        if patch_file.is_file():
            this_patch = Patch(file_name, patch_location)
            result = git_cmd.execute(["git", "apply", "--check", patch_location])
            # result should be empty if this patch can be cleanly applied
            if result.strip():
                print(f"\tWarning! Patch check returns: {result} instead of an empty string")
                this_patch.set_status(PatchStatus.FAILS_APPLY_CHECK)
                continue
            print("\tPatch applies cleanly")
            this_patch.set_status(PatchStatus.READY_TO_MERGE)
            if VERBOSE:
                result = git_cmd.execute(["git", "apply", "--stat", patch_location])
                print(f"\tfiles changed:\n{result}")
        else:
            print(f"\tError! {file_name} not found - abort")
            this_patch.set_status(PatchStatus.NOT_FOUND)
            continue
    # iterate over all experimental branches to see if the branch's patches remain valid
    for exp in config["exp_branches"]:
        name = exp["name"]
        patches = exp["patches"]
        this_branch = ExperimentalBranch(name, patches)
        print(f"Examining the experimental branch {name}")
        if name not in local_branches:
            print("\tthis branch does not exist in the local repo - creating it")
            new_branch = repo.create_head(name)
            new_branch.checkout()
        else:
            repo.git.checkout(name)
        ancestors = repo.merge_base(REBASE_TO_BRANCH, name)
        if ancestors:
            print(f"Common ancestor is {ancestors[0].message.strip()}")
        else:
            print(f"\tNo common ancestor with {REBASE_TO_BRANCH}")
        change_count = patches_already_applied(PWD, repo, patches)
        if change_count == 0:
            print("\tthis branch is stable - all registered patches have been applied")
            continue
        print(f"\t{change_count} patches are new or modified")
        
    # always return to the main branch
    if repo.active_branch.name != REBASE_TO_BRANCH:
        repo.git.checkout(REBASE_TO_BRANCH)
        print(f"\tNote: Switched the local Ghidra repo to the {REBASE_TO_BRANCH} branch")
