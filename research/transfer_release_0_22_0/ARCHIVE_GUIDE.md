# Does picking the winner more often mean smaller losses?

**Mutation by Natural Dominance · Report and methods supplement 0.22.0 · Ricardo Maldonado**

In Iowa oat trials, spreading three records per variety across three sites reduced the mean gap to first place by 15.5% using the same season and increased it by 10.7% using the previous season. Exact winner rates moved in the opposite direction in both comparisons. In Swiss wheat, the mean advantage of spreading records reversed when 2017 was omitted. These are retrospective forecast comparisons. They establish no mutation mechanism.

[Study report on GitHub](https://github.com/maldonado-research/TMD/blob/main/research/transfer_test/README.md) · [Preceding supplement](https://doi.org/10.5281/zenodo.25217994) · [Report series](https://doi.org/10.5281/zenodo.23068055)

## Check the download

Download the 0.22.0 ZIP and its matching checksum. Run these commands in the directory containing both files. Use a fresh directory for extraction.

```sh
sha256sum -c TMD_transfer_test_0_22_0_2026-12-15_SHA256SUMS.txt
mkdir tmd-0.22.0
python3 -m zipfile -e TMD_transfer_test_0_22_0_2026-12-15.zip tmd-0.22.0
cd tmd-0.22.0
```

Before running the analysis, check that the extracted files match the manifest.

```sh
python3 - <<'PY'
from hashlib import sha256
import json
from pathlib import Path

manifest = json.loads(Path('MANIFEST.json').read_bytes())
entries = manifest['files']
actual = {p.as_posix() for p in Path('.').rglob('*') if p.is_file()}
if actual != set(entries) | {'MANIFEST.json'}:
    raise SystemExit("Unexpected or missing files")
for name, entry in entries.items():
    data = Path(name).read_bytes()
    if len(data) != entry['bytes'] or sha256(data).hexdigest() != entry['sha256']:
        raise SystemExit(f"Failed verification for {name}")
print(f"Verified {len(entries)} source files at commit {manifest['source_commit']}")
PY
```

## Reproduce the comparisons

Start with `research/transfer_test/README.md` for the results, software requirements, source attribution and replay commands. The original analysis plan is in `research/transfer_test/DESIGN.md`. Keep the files in their extracted directories so relative paths continue to work.

## Rebuild the ZIP from Git

Check out the [repository](https://github.com/maldonado-research/TMD) at the `source_commit` listed in `MANIFEST.json`. From that checkout's root, run the following commands. The builder reads the committed files and fixes their order and timestamps so you can compare the resulting ZIP with the published checksum.

```sh
mkdir tmd-build
python3 -B research/transfer_release_0_22_0/build_archive.py --commit HEAD --output-dir tmd-build
```

The MIT license covers original code. Creative Commons Attribution 4.0 covers original documentation. Source data retain their original attribution and terms. See `LICENSE` and `LICENSING.md` in this archive.
