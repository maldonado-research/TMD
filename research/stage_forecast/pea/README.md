# Partridge pea field records

Ruth G. Shaw, Charles J. Geyer, Mason W. Kulbaba, Seema N. Sheth, Vincent M. Eckhart and Rachel E. Pain (2026). [Realization of ongoing evolutionary adaptation in the field](https://doi.org/10.1093/evlett/qrag013). *Evolution Letters* 10(3), 315–325.

These tables aggregate individual records of *Chamaecrista fasciculata* from Charles J. Geyer, Mason Kulbaba and Ruth Shaw, [cjgeyer/MeanFitness, v1.2](https://doi.org/10.5281/zenodo.20558309), published June 5, 2026. [Zenodo metadata](https://zenodo.org/api/records/20558309) lists [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The archive's README identifies the paper, and its two R Markdown supplements declare CC0. These new summaries apply the authors' data repairs and group by site and sire. They do not reproduce the paper's fitted models.

## Rebuild and verify

Run the following from this directory with Python 3.8 or later. Only the Python standard library is needed. The source archive is 1,687,804 bytes. Zenodo reports MD5 `346d2901899b69906c32a448177b46bc`. The extractor also checks SHA-256 before reading any data.

```sh
curl -fL 'https://zenodo.org/api/records/20558309/files/cjgeyer/MeanFitness-v1.2.zip/content' -o source.zip
echo '346d2901899b69906c32a448177b46bc  source.zip' | md5sum -c -
echo 'e4d6f5f32c180375985ea2e81257fac0849377a1783a25f8a0cf051c6d5babed  source.zip' | sha256sum -c -
python3 extract.py --archive source.zip --out rebuilt
python3 extract_positions.py --archive source.zip --out rebuilt
python3 audit_mothers.py --archive source.zip --out rebuilt
for file in kw_g2_agree.csv kw_mother_audit.csv kw_positions.csv kw_positions_g2.csv g1.csv g2_2017.csv mass_linkage.csv pod_repairs.csv row_audit.csv
do
    cmp "$file" "rebuilt/$file" || exit 1
done
```

The files are under `cjgeyer-MeanFitness-fd5b7dd/analysis/` in the archive. The main records are `csdat.csv`, `GCdat.csv` and `KWdat.csv`. CS is Conard Environmental Research Area (CERA), GC is Grey Cloud Dunes, and KW is Kellogg-Weaver Dunes (McCarthy Lake).

## Which plants are counted?

**G1.** The label `greenhouse` identifies pedigreed seed produced by crosses and planted in the field. A sire group within a site includes several full-sib crosses. Different seeds from the same crosses were sown each year. These constitute repeated families across years, with 314 crosses nested in 110 site-specific sire groups. A later G1 planting supplies a separate test of performance in a new year. It does not measure the descendants of earlier field plants. See `realized.Rmd` lines 838–844 and 916–919.

**G2 in 2017.** Open-pollinated seeds came from G1 mothers grown in the preceding year. The field mothers' sires are recorded in `paternalID` for these G2 seeds. Their own fathers are unknown. In `g2_2017.csv`, `sire` therefore identifies the **maternal grandfather** and links to the corresponding G1 sire within site. Seeds were sampled for planting in proportions that differed from family frequencies. Raw planted counts cannot estimate natural offspring representation. Pods per planting record can describe subsequent performance among the 96 represented maternal grandsire groups. The other 14 groups have `starts=0` and blank outcomes. Exclude them when estimating rates. This comparison is conditional on sampling and on prior reproduction. See `fixup-data.Rmd` lines 308–320 and `realized.Rmd` lines 870–897.

The following field counts agree with the authors' `realized.pdf`, sections 14.2 and 14.3. Entries give planting records and represented sire groups in parentheses.

| Cohort | CS | GC | KW | Total |
|---|---:|---:|---:|---:|
| G1 2015 | 1,748 (20) | 3,658 (42) | 3,445 (48) | 8,851 (110) |
| G1 2016 | 1,748 (20) | 3,660 (42) | 3,447 (48) | 8,855 (110) |
| G1 2017 | 1,750 (20) | 3,660 (42) | 3,516 (48) | 8,926 (110) |
| G2 2017 | 1,753 (20) | 819 (32) | 4,066 (44) | 6,638 (96) |

## Measures and interpretation

Each row in `g1.csv` or `g2_2017.csv` is keyed by `site`, `sire` and `year`. Sire identifiers must be interpreted within site. Variable definitions follow `realized.Rmd`, lines 182–198.

| Column | Meaning |
|---|---|
| starts | Number of planting records with usable pedigree data, including records without germination |
| germinants | Sum of the binary `Germ` indicator |
| flowerers | Sum of the binary `flw` survival-to-flowering indicator |
| pods | Total pods produced after the authors' correction at individual level |
| pods_raw | Original sum of `total.pods` |
| repairs | Number of individuals with more collected pods than recorded total pods |
| pods_collected | Sum of `total.pods.collected` |
| seeds_counted | Sum of `totalseeds` from collected pods |
| seed_mass_n | Count of G1 planting records with measured `seed.mass` linked in 2016, zero otherwise |
| seed_mass_mean | Arithmetic mean of those recorded masses in source units, blank when unavailable |

Pod production measures fruit output. Pod counts do not establish seed viability, recruitment or surviving offspring. The investigators subsampled pods, so `seeds_counted` omits seeds in uncollected pods. To retain zero-output plants, divide pods by all starts for mean recorded performance or by all flowerers for output conditional on flowering. A zero denominator makes a rate undefined.

## Seed mass linkage

The three `*_2015_planting_data.csv` files contain planting records that match **2016** field observations. The year assignment follows the matched data. The authors also use these files for their 2016 pedigree lookup (`fixup-data.Rmd`, lines 323–357). For each nonmissing G1 mass, the extractor verifies a unique match by site, row, position, maternal ID and paternal ID. All 1,772 records match 2016 and none match 2015 or 2017. `mass_linkage.csv` reports these checks by site. In CS the first occurrence of each repeated column heading is used, consistent with the authors' R import.

Each sire group has 3–18 recorded masses. These measurements cover a subsample from all 314 crosses. The mean describes a family sample of seeds sown for G1, with no adjustment for which mothers were sampled. The unit of `seed.mass` was not specified in the archive's data definitions. The summaries preserve the numeric scale.

## Exclusions and repairs

`row_audit.csv` accounts for all 43,385 primary records. We selected G1 in 2015–2017 and G2 in 2017 (CS `G2YR3`, GC `G2YR2`, KW `field`). The earlier G2, G3 and unlabelled rows are outside this extraction. Following `fixup-data.Rmd` lines 103–224 and 360–383, zero or missing pedigree identifiers were treated as unknown. This removes 132 G1 records missing both parents and 13 G2 records from GC, of which ten lack a mother and another three lack a maternal grandsire. The authors flag the latter three as misclassified G3. The resulting tables summarize 33,270 records.

`pod_repairs.csv` gives the original CSV line number including the header, location and counts for every repair. The authors' `consistency.fixup` in `fixup-data.Rmd` line 291 replaces each individual's recorded pod total with the larger of recorded and collected pods before aggregation. This changed four included G1 individuals (one in 2016 and three in 2017, ten additional pods combined) and eight included G2 individuals (18 additional pods). The extractor validates the recorded order of germination, flowering, pod production, pod collection and seed counting.

## Repeated positions in 2017

At KW we joined each pair of field row and position in the planting plan to the observations. All matching records agreed on cohort and parent identifiers. G1 has 3,516 records at 3,450 positions. Sixty positions occur repeatedly, accounting for 126 rows and 993 of 1,899 pods. Of these 60 positions, 46 have different recorded pod totals and nine have different germination indicators. G2 has 4,066 records at 4,020 positions. Its 41 repeated positions account for 87 records and 541 of 1,394 pods. The reason for the repeats is unknown.

Following the source analysis, the primary comparison counts records. A row may not identify a distinct seed. The sensitivity check drops **all** records at repeated positions in 2017. It could disproportionately remove prolific plants. It cannot reconstruct the true per-seed rates. [Script](extract_positions.py) · [G1 exclusions](kw_positions.csv) · [G2 exclusions](kw_positions_g2.csv)

## Checking maternal references in KW

The 2017 G2 planting plan has two references to a 2016 G1 mother. We compared `maternalpositionID` joined to `2016positionID` in `KW_2015_planting_data.csv` with the location supplied by `maternalrow` and `maternalposition`. The identifier reproduces the recorded family labels at all 4,020 positions. For 160 positions the two methods point to different plants. The seven mothers identified by number in those cases have germination recorded as zero, while their location alternatives have counted seeds. One further row has an unreadable maternal row coordinate. This does not establish which reference is correct.

The primary labels follow the authors. A separate analysis omits all 161 unresolved rows, accounting for 14 pods and removing two whole groups. These rows do not overlap repeated planting positions. That leaves 3,905 KW records, 1,380 pods and 42 KW groups. With 94 groups across the three sites, the combined sibling model still gained 0.12893 nats for siblings and lost 0.05947 for offspring, relative to planting counts. No offspring were reassigned. We did not check maternal positions at the other sites.

[Audit](audit_mothers.py) · [Discrepancies](kw_mother_audit.csv) · [Restricted totals](kw_g2_agree.csv) · [Matched sensitivity](../matched_agree.csv)
