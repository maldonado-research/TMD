# Does seedling emergence follow the population or the harvest?

**Mutation by Natural Dominance · Report and methods supplement 0.19.0 · Ricardo Maldonado**

The same harvest predicted relative germination or emergence rates better than an earlier harvest in eight cork oak origins and six scarlet monkeyflower populations. A proportional correction for changes in seed mass made the older forecasts worse. Further comparisons cover silver birch, rockcress and the uncertainty around the first observed family. The work concerns existing plant sources and cannot establish how mutations arise.

[Study report on GitHub](https://github.com/maldonado-research/TMD/blob/main/research/harvest_forecasts/README.md) · [Preceding supplement](https://doi.org/10.5281/zenodo.25135974) · [Report series](https://doi.org/10.5281/zenodo.23068055)

## Check the download

Download the 0.19.0 ZIP and its matching checksum. Run these commands in the directory containing both files. Use a fresh directory for extraction.

```sh
sha256sum -c TMD_harvest_forecasts_0_19_0_2026-12-13_SHA256SUMS.txt
mkdir tmd-0.19.0
python3 -m zipfile -e TMD_harvest_forecasts_0_19_0_2026-12-13.zip tmd-0.19.0
cd tmd-0.19.0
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

Start with `research/harvest_forecasts/README.md` for the results, software requirements, source attribution and replay commands. The original analysis plan is in `research/harvest_forecasts/DESIGN.md`. Keep the files in their extracted directories so relative paths continue to work.

## Rebuild the ZIP from Git

Check out the [repository](https://github.com/maldonado-research/TMD) at the `source_commit` listed in `MANIFEST.json`. From that checkout's root, run the following commands. The builder reads the committed files and fixes their order and timestamps so you can compare the resulting ZIP with the published checksum.

```sh
mkdir tmd-build
python3 -B research/harvest_release_0_19_0/build_archive.py --commit HEAD --output-dir tmd-build
```

The MIT license covers original code. Creative Commons Attribution 4.0 covers original documentation. Source data retain their original attribution and terms. See `LICENSE` and `LICENSING.md` in this archive.
