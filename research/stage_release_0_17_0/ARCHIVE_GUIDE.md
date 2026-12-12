# Can early measurements predict which lineages contribute more later?

**Mutation by Natural Dominance · Report and methods supplement 0.17.0 · Ricardo Maldonado**

This archive compares forecasts of the mix of plants in spring samples in Sweden and the share of pods produced by each US partridge pea family. It includes tests across regions and generations and an exploratory comparison between European and California field gardens. The analysis addresses the representation of existing lineages. It cannot identify how mutations arise.

[Study report on GitHub](https://github.com/maldonado-research/TMD/blob/main/research/stage_forecast/README.md) · [Preceding supplement](https://doi.org/10.5281/zenodo.25115096) · [Report series](https://doi.org/10.5281/zenodo.23068055)

## Check the download

Download the 0.17.0 ZIP and its matching checksum. Run these commands in the directory containing both files. Use a fresh directory for extraction.

```sh
sha256sum -c TMD_stage_forecast_0_17_0_2026-12-12_SHA256SUMS.txt
mkdir tmd-0.17.0
python3 -m zipfile -e TMD_stage_forecast_0_17_0_2026-12-12.zip tmd-0.17.0
cd tmd-0.17.0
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

Start with `research/stage_forecast/README.md` for the results, software requirements, source attribution and replay commands. The original analysis plan is in `research/stage_forecast/DESIGN.md`. Keep the files in their extracted directories so relative paths continue to work.

## Rebuild the ZIP from Git

Check out the [repository](https://github.com/maldonado-research/TMD) at the `source_commit` listed in `MANIFEST.json`. From that checkout's root, run the following commands. The builder reads the committed files and fixes their order and timestamps so you can compare the resulting ZIP with the published checksum.

```sh
mkdir tmd-build
python3 -B research/stage_release_0_17_0/build_archive.py --commit HEAD --output-dir tmd-build
```

The MIT license covers original code. Creative Commons Attribution 4.0 covers original documentation. Source data retain their original attribution and terms. See `LICENSE` and `LICENSING.md` in this archive.
