# How to contribute

Start with a [test report](https://github.com/tylerstraub/eve-frontier-linux/issues/new?template=test-result.yml) or a [new symptom](https://github.com/tylerstraub/eve-frontier-linux/issues/new?template=new-symptom.md). A failure or refusal can narrow the affected versions. Never reproduce a GPU hang just to complete a form.

## Guides and experiments

Use `guides/` for installation, integration and observations awaiting a reproducible solution. Link each guide from the catalog, record the tested scope and include recovery for any changes. Use placeholders for machine-specific identifiers. A setting-only fix can have a stable ID. Document the exact setting as its source and test it without a running game. Keep related options that only work together under one ID.

## Describe where the fix applies

Put a “Does this fit your setup?” section before the first command in each fix README. Describe the symptom and affected component, what the code checks, what the player must check, and when to skip the fix. Separate the tested machine from actual prerequisites. Identify other changes present in a combined test. Link the [environment guide](guides/environment.md) and the local test record. Keep the catalog row consistent with those limits.

## One directory per fix

1. Pick the next unused three-digit ID and a short description, for example `fixes/005-example-symptom/`. Keep the ID even after retirement. Add its link and scope to the root catalog.
2. Give it a README with the symptom, tested versions, prerequisites, exact changes, success criteria, limitations, rollback and update triggers. Prefer per-game settings and a fresh output directory. Document every file written.
3. Add a dated RESULTS.md with a baseline, controls, actual results and unknowns. Separate build success, launch, world entry, sustained play and independent replication. Identify virtual displays and synthetic input. A passing build alone proves no gameplay.
4. Include source and repeatable tests. Reject incompatible inputs before writing output. Give tools an explicit target. Avoid global configuration edits, system driver changes and automatic downloads.
5. Run `python3 -m unittest discover -s tests -v` from the repository root. Check the staged diff and the full file list. Explain the test and recovery plan in your pull request.

## Evidence and maintenance

Use **experimental** for bounded local results, **confirmed** after a second independent setup reproduces the documented outcome, **needs retest** when a dependency changes, and **retired** after an upstream fix or incompatible update. Record who tested only with their consent. Keep the dated history and link the replacement when retiring a fix.

## Versioned snapshots

Use Semantic Versioning for the catalog and its tools. During 0.x development, increment the minor version for new fixes or breaking changes and the patch version for compatible corrections. Game builds and fix IDs are independent of release numbers.

Keep changes under **Unreleased** until review. For each snapshot, date the changelog entry, run the source tests and verify CI and an anonymous checkout of the exact commit. Create an annotated `vMAJOR.MINOR.PATCH` tag on that commit. Publish a matching GitHub prerelease for experimental builds with no binary attachments. Verify that the remote tag resolves to the reviewed commit. Never move or reuse a published tag. Correct mistakes in a new version.

Record affected IDs, compatibility changes and rollback changes in CHANGELOG.md. Keep previous releases available. Never silently replace a tested hash to admit a new client build.

## What stays private

Share only original source, documentation, synthetic test fixtures and sanitized observations. Never upload game assets, shaders, copied libraries, prefixes, launcher data, credentials, character details, raw logs or captures. Replace personal paths in examples. Check the entire commit history before making it public. Keep local game integration tests off shared runners.
