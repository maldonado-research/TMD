# Fresh European beech assessments in Poland

Hanna Fuchs, Marcin K. Dyderski, Szymon Jastrzębowski and Ewelina Ratajczak (2026), [Beyond seed counts: What two decades of seed testing reveal about European beech in Poland](https://doi.org/10.1016/j.foreco.2026.124344), *Forest Ecology and Management*. [Archive v1](https://doi.org/10.6084/m9.figshare.32346645.v1), published 13 October 2026, retrieved 14 December 2026. The authors credit the Seed Assessment Stations of the State Forests National Forest Holding. Their [data dictionary](https://ndownloader.figshare.com/files/70010391) specifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for these data, as does the [DOI metadata](https://api.datacite.org/dois/10.6084/m9.figshare.32346645.v1). That license continues to apply to this subset.

## Derivation

[Original file](https://ndownloader.figshare.com/files/70010727) `seedqual_MD_HF_mod.csv` contains 13,408 observations. The 878,400-byte download matched Figshare MD5 `a0a9c12b88e91696923154f1d0a8eadf`. SHA-256 is `a5780102d7efaed621ee8f02624f573b05bba321756a96672deef8e046b64aa1`. The file uses semicolons, a UTF-8 byte order mark and decimal points in the inspected release. The dictionary describes decimal commas. The reader accepts both.

[extract.py](extract.py) implements the relevant checks from the [authors' analysis](https://ndownloader.figshare.com/files/70010382). It reverses double-encoded district names and recovers 43 spreadsheet dates as decimal numbers using the Polish month suffix. It removes 16 records from two suppliers outside Poland, three without identified districts and two X-ray records. It checks purity, mass and assessment ranges. We recovered 13,387 observations from 380 districts for harvests spanning 1996–2024. No lot identifiers link successive tests of stored seeds. We kept only records with zero reported years of storage, retaining 5,405 observations from 353 districts and 2,099 district-year combinations in 2004–2024. Distinct rows may still involve related or overlapping material. No original rows in the fresh subset were exact duplicates.

Eight retained rows have a spreadsheet repair, five for viability, two for purity and one for mass. The sensitivity series ending in `_unrepaired` excludes these rows altogether. The `_climate` series omits 2024 and Międzyzdroje, which lack the source climate coverage. This reproduces the article's 5,381 fresh observations and 2,082 district-years for that subset. Our primary comparisons have no climate inputs. The date and climate restrictions change which districts and years qualify.

## Derived fields and interpretation

- `row` is the original one-based data row excluding the header. It has no biological meaning.
- `district` comes from NADL, `year` from Y, and `method` from metoda. The methods include 1,327 germination records (KIEL), 3,264 staining assessments (BARW) and 814 cutting assessments (KROJ). All are reported for filled seeds. These methods cannot be interchanged.
- `rate_pct` is the original viability percentage. A reported percentage is one record. Denominators are unavailable, so the score targets records with equal weight within a district. We do not multiply by purity, which the dictionary describes as a mass fraction.
- `mass_g_per_1000` comes from masa1000. The records report mass for every included lot. The entry `repaired` names any repaired original field. Coordinates, purity and secondary counts are omitted from [fresh.csv](fresh.csv).

Harvest years and districts are unevenly represented. A district label need not identify the same stands or maternal trees over time. There is no within-harvest order for the fresh records. The pilot is a randomly selected row in a retrospective comparison. Selection for collection or testing, changing methods, and years without records limit transfer to other districts and years.

Run `python3 -B extract.py` here to check the data against Figshare. For offline extraction supply `--csv PATH` to the original file. Add `--write` to recreate the subset. The main report replay uses the included derived file.
