#!/bin/python
"""
Tools to verify and rebase Ghidra patches and apply them to create
experimental Ghidra branches
"""
import tomllib
import sys
import argparse
from pathlib import Path
import git # pip install GitPython
with open("config.toml", "rb") as f:
    config = tomllib.load(f)

class ExperimentalBranch():
    """
    Experimental branches apply a subset of patches against the tip of the
    Ghidra development master branch.
    """
    def __init__(self, branch_name: str, patches_to_apply):
        self.name = branch_name
        self.patches_to_apply = patches_to_apply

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

if __name__ == "__main__":
    DESCRIPTION = "rebase a set of Ghidra experimental branches to the Ghidra development tip"

    parser = argparse.ArgumentParser(description=DESCRIPTION)
    parser.add_argument("operation", nargs="?", choices=["check", "update"], default="check")
    args = parser.parse_args()

    # prepare the environment
    PWD = Path.cwd()
    REBASE_TO_REPO = config["ghidra_remote"]["origin"]
    REBASE_TO_BRANCH = config["ghidra_remote"]["main_branch"]
    STAGING_REPO_LOCATION = config["ghidra_local"]["directory"]
    EXPORTED_BRANCHES = config["exp_branches"]
    repo = prepare_local_repo(STAGING_REPO_LOCATION, REBASE_TO_BRANCH)
    git_cmd = repo.git
    local_branches = [head.name for head in repo.heads]
    PATCH_DIR = Path(f"{PWD}/patches")

    # if we want to update, fetch the most recent main branch from Github
    if args.operation == "update":
        repo.remotes.origin.fetch()
    remote_branches = [head.name for head in repo.remotes.origin.refs]
    experimental_branches = []
    num_exports = len(EXPORTED_BRANCHES)

    # check all patches - whether used or not - for applicability against
    # the local Ghidra repo main branch
    all_patches = [f for f in PATCH_DIR.iterdir() if f.is_file()]
    all_patches.sort()
    for patch_file in all_patches:
        file_name = patch_file.name
        patch_path = str(patch_file.resolve())
        print(f"Checking patch {file_name}")
        if patch_file.is_file():
            result = git_cmd.execute(["git", "apply", "--check", patch_path])
            # result should be empty if this patch can be cleanly applied
            if result.strip():
                print(f"\tWarning! Patch check returns: {result} instead of an empty string")
                sys.exit()
            result = git_cmd.execute(["git", "apply", "--stat", patch_path])
            print(f"\tfiles changed:\n{result}")
        else:
            print(f"\tError! {file_name} not found - abort")
            sys.exit()
    # iterate over all experimental branches
    for exp in config["exp_branches"]:
        name = exp["name"]
        patches = exp["patches"]
        experimental_branches.append(ExperimentalBranch(name, patches))
        print(f"Examining the experimental branch {name}")
        if name not in local_branches:
            print("\tthis branch does not exist in the local repo - creating it")
            new_branch = repo.create_head(name)
            new_branch.checkout()
        else:
            repo.git.checkout(name)
        ok_to_commit = True
        new_patches = []
        for p in patches:
            ok_to_apply_patches = True
            try:
                result = repo.git.execute(["git", "apply", "--check", f"{PWD}/patches/{p}"])
                print(f"\tPatch {p} apply check results: {result}")
            except git.exc.GitCommandError:
                ok_to_apply_patches = False
                print(f"\tPatch {p} apply check resulted in failure: {result}")
            try:
                result = repo.git.execute(["git", "apply", "--check",
                                           "--reverse", f"{PWD}/patches/{p}"])
                new_patch = False
            except git.exc.GitCommandError :
                print(f"\tPatch {p} was not previously applied")
                new_patch = True
            if args.operation == "update" and ok_to_apply_patches and new_patch :
                try:
                    result = repo.git.execute(["git", "apply", f"{PWD}/patches/{p}"])
                except git.exc.GitCommandError:
                    ok_to_commit = False
                    print(f"\tPatch {p} failed to apply")
        if ok_to_commit:
            repo.git.add(A=True)
            repo.index.commit("rebase to master")
        # always return to the main branch
        repo.git.checkout(REBASE_TO_BRANCH)
