# Cork oak harvests in OptGERM

The derived tables use Benito Garzón and colleagues' [OptGERM dataset](https://doi.org/10.5281/zenodo.22043408), released 21 August 2026, and its [data paper](https://doi.org/10.1186/s13595-026-01368-0), published 30 September 2026. The experiments took place at INRAE Bordeaux in controlled chambers. The settings represent different environments at one facility. There is no independent replication of the effect of temperature across chambers in this comparison.

## Matching the harvests

Of 15,774 seed records across six species, 1,964 are cork oak (*Quercus suber*). We retained the eight populations with matching code prefix, name, latitude, longitude and elevation in the 2021 and 2022 collections. Three populations occur only in 2021 (FAV, SAN and VIL). Only MOM also occurs in 2024. Excluding these 375 unpaired records leaves 1,589 distinct seed IDs distributed over all 48 population × harvest × temperature cells. The match identifies a source population. The archive does not establish that the same mother trees were sampled in successive years.

| Source | 2021 records | 2021 germinations | 2022 records | 2022 germinations |
|---|---:|---:|---:|---:|
| FER | 90 | 88 | 105 | 102 |
| FUE | 18 | 4 | 150 | 124 |
| LAL | 90 | 28 | 135 | 128 |
| MOM | 90 | 11 | 145 | 96 |
| PAD | 81 | 15 | 130 | 84 |
| QUI | 70 | 17 | 88 | 70 |
| TAB | 90 | 77 | 118 | 111 |
| TUS | 99 | 17 | 90 | 86 |
| All | 628 | 257 | 961 | 801 |

- **populations.csv** gives the source prefix, name, country (correcting “Potugal” to Portugal), coordinates in degrees and elevation in metres from OptGERM_Provenances.csv.
- **seeds.csv** gives the original OptGERM_Traits.csv row number counting the header as 1, source prefix, collection year, original provenance code, unique seed ID and raw mother ID. The temperature and night columns give daytime and nighttime chamber settings in °C. The three day/night pairs are 15/10, 20/15 and 25/20.
- **mass** preserves Seed_mass_fresh in grams. Eleven values coded “na” are blank in the extraction. Nine are from one TAB mother and two from QUI in 2021. For the latter two, the embedded mother number in the seed ID differs from the mother field. The parasite column records whether the original Note says “parasite” (32 QUI and one TUS record in 2021). This annotation does not establish the condition of unmarked seeds.
- **germinated** preserves the binary Germination field. Dates use ISO format. When a germination date exists, germination_time gives archived days and elapsed gives the difference between the two dates. Otherwise both timing columns are blank, including for zero placeholders with no date. Use the status flag separately.

## Checks against the original series

These studies share observations with OptGERM. Adding their data to the analysis would duplicate seeds. All three datasets are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The derived tables select records and fields, normalize missing values and dates, and add indicators and elapsed times as described above.

**2021.** The [earlier workbook](https://doi.org/10.5281/zenodo.8176786) from Benito Garzón et al. and the [article](https://doi.org/10.1007/s10342-023-01614-4) cover the European populations. All 718 workbook seed IDs occur in OptGERM with identical germination status, day temperature and maternal ID. Of these, 448 are in the paired comparison. The two additional Tunisian populations (FER, TAB) contribute 180 seeds. The workbook defines mass as a maternal average. Within each paired 2021 mother with reported values the mass is constant. Repeated entries do not represent independent mass measurements. The two blank QUI values have numeric entries in the earlier workbook. We retain OptGERM's missingness.

**2022.** Carme et al. [archived](https://doi.org/10.5281/zenodo.21707185) 965 rows. Four lack a day temperature. The remaining 961 match all OptGERM 2022 cork oak seeds after removing the QSub_ prefix. Status, daytime setting, reported mass and dates agree. The [article](https://doi.org/10.1007/s11056-026-10163-8) reports individual masses. Although the earlier workbook describes the field as an average by mother, masses vary within all 64 mother labels. An identical measurement process across harvests cannot be assumed.

The discussion in Carme et al. reports germination percentages of 69%, 74% and 73%. Pooling the archived flags by day setting yields 259/322 (80.4%), 282/324 (87.0%) and 260/315 (82.5%). The basis of that difference remains unresolved. This analysis concerns the archived flags, without claiming to reproduce the paper's estimates.

## Timing and comparability

The six paired European populations in 2021 have recorded storage of 83–107 days, compared with 55–56 days for the two Tunisian sources. The 2022 paper's Table 1 reports 2–22 days. The 2021 European article describes daily monitoring over 90 days. Carme et al. report monitoring three times weekly. Collection year, handling, storage, sowing dates and observation schedules can therefore contribute to differences.

In 2021 the 145 events dated on the day of sowing occur in FER (77) and TAB (68). In 2022, 85 such events are coded as one day in OptGERM and zero days in the Carme workbook. Sowing-day records cannot demonstrate responses to subsequent chamber exposure. One TAB record (tabar_06_02) has an elapsed time of 218 days in 2021. The two archived dates and interval agree. It is outside the earlier European study.

Four records have zero germination status and a positive later survival flag. Three have first-leaf dates (pad_05_05, tus_09_08 and alc_01_05). Only alc_01_05 also has a germination date, six days after sowing, in both archives. The fourth (QSub_fuen_10_02) has neither date. The 2022 series has no first-leaf dates. A common follow-up period or a consistent sequence of individual transitions cannot be assumed.

## Reproduction

Run from this directory. The first command needs only Python 3.9 or newer. The optional second command needs openpyxl (tested with 3.1.5). Both check SHA-256 digests of the original downloads. Use --input-dir with a local directory containing the original files to work offline.

~~~sh
python3 -B extract_oak.py --output-dir rebuilt
cmp seeds.csv rebuilt/seeds.csv
cmp populations.csv rebuilt/populations.csv
python3 -B check_sources.py
~~~
