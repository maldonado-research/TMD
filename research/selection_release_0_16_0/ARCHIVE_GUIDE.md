# From starting frequencies to survival and seed production

**Mutation by Natural Dominance · Report and methods supplement 0.16.0 · Ricardo Maldonado**

A group can make up most survivors because it was common at the start, because its members survived more often, or both. This study asks how much the starting mix and differences in retention each contribute to the observed outcome. In two separate Arabidopsis studies we ask whether substitution counts help forecast fruit production and whether seed size or adult fecundity better tracks spring representation. The moth comparison tests forecasts across years. The finch comparison distinguishes individual genotypes from the allele copies those individuals carry. In wildflowers, the estimated contribution of each flower color to the seed crop depends on how much weight each year receives. The analyses concern the fate of existing variants. They cannot establish when those variants arose.

[Study report on GitHub](https://github.com/maldonado-research/TMD/blob/main/research/selection_stages/README.md) · [Preceding supplement](https://doi.org/10.5281/zenodo.24429958) · [Report series](https://doi.org/10.5281/zenodo.23068055)

## Check the download

Download the 0.16.0 ZIP and its matching checksum. Run these commands in the directory containing both files. Use a fresh directory for extraction.

```sh
sha256sum -c TMD_selection_stages_0_16_0_2026-12-11_SHA256SUMS.txt
mkdir tmd-0.16.0
python3 -m zipfile -e TMD_selection_stages_0_16_0_2026-12-11.zip tmd-0.16.0
cd tmd-0.16.0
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

Start with `research/selection_stages/README.md` for the results, software requirements, source attribution and replay commands. The original analysis plan is in `research/selection_stages/DESIGN.md`. Keep the files in their extracted directories so relative paths continue to work.

## Rebuild the ZIP from Git

Check out the [repository](https://github.com/maldonado-research/TMD) at the `source_commit` listed in `MANIFEST.json`. From that checkout's root, run the following commands. The builder reads the committed files and fixes their order and timestamps so you can compare the resulting ZIP with the published checksum.

```sh
mkdir tmd-build
python3 -B research/selection_release_0_16_0/build_archive.py --commit HEAD --output-dir tmd-build
```

The MIT license covers original code. Creative Commons Attribution 4.0 covers original documentation. Source data retain their original attribution and terms. See `LICENSE` and `LICENSING.md` in this archive.
