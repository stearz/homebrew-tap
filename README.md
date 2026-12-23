# stearz/tap

Install with `brew install --cask stearz/tap/darniri` or `brew install stearz/tap/oops-grep`.

## Release sync

The [sync workflow](https://github.com/stearz/homebrew-tap/actions/workflows/sync.yml) checks public GitHub releases at minutes 17 and 47 each hour (UTC). GitHub may delay runs. Use **Run workflow** on the default branch to retry. Check that the schedule is enabled after long periods of inactivity.

Only this tap writes package definitions, using its own workflow token. Upstream projects just publish releases. For each package, the updater reads the latest stable release, accepts numeric `vX.Y.Z` tags and requires GitHub SHA-256 digests for every configured asset. It leaves older versions alone and flags checksum changes at the same version for manual review. Missing uploads are retried on subsequent runs and reported as failures after two hours from publication. Successful updates can still ship when another package fails.

## Add a package

1. Commit a working Ruby definition with a literal `version "X.Y.Z"` and release URLs of the form `https://github.com/OWNER/REPO/releases/download/vX.Y.Z/ASSET`. Place each SHA-256 immediately before the URL in casks or after it in formulae, at the same indentation.
2. Add its repository, path, and exact asset names to [packages.toml](packages.toml). Use `requires` for additional release files that must be present but are not installed by Homebrew.
3. With Python 3.11+, Ruby and authenticated GitHub CLI, run:

```sh
python3 -B -m unittest discover -s .github/scripts
python3 .github/scripts/sync.py --dry-run
```

Package-specific installation instructions, dependencies and tests stay in the Ruby files. Check the Actions summary after rollout.
