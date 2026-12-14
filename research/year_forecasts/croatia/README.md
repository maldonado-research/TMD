# European beech in Croatia

Anđelina Gavranović Markić, Zvonimir Vujnović, Martina Kičić and Mladen Ivanković (2024). [Seed Quantity and Quality Variation in European Beech (*Fagus sylvatica* L.): A Comparative Analysis of Different Crop Years](https://doi.org/10.15177/seefor.24-03). *South-east European Forestry* 15(1), 1–12. Published online 22 March 2024. © 2024 Croatian Forest Research Institute, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) per page 1 of the paper.

[quality.csv](quality.csv) adapts the mass and viability rows of [Table 4](https://www.seefor.eu/images/arhiva/vol15_no1/gavranovic/t4.jpg) on page 7. Each line contains one reported harvest year and site, the mass in grams per thousand pure seeds (TSW), the whole-number percentage of seeds classified as viable (SV) and the laboratory described on page 5. We omitted the purity and moisture columns, retained the printed precision and skipped paired dashes. The CSV includes all 19 measured site-years.

## What the observations represent

- **Endpoint.** The authors pooled material from five trees at each site. The viability measure is a tetrazolium assessment on four sets of 100 seeds per sample. No subsequent germination or seedling emergence was recorded in this table. The published values do not identify individual trees, replicates or exact success counts. TSW used a separate sample of 800 seeds. The table does not link each seed's mass to its own outcome.
- **Coverage.** Four seed stands, FSY1 to FSY4, have data in 2016, 2018, 2020 and 2022. FSY5 and FSY6 are additional seed sources. Sampling there began in 2018 and 2020 respectively. Too little material was available for the quality measurements at FSY5 in 2020 and FSY6 in 2022. FSY5 thus has two measured harvests and FSY6 has one. The abstract names 2020 as both absent and productive. The methods, tables and results identify 2020 as productive and 2021 as a year without a crop. Missing years cannot be coded as zero viability.
- **Comparability.** The Croatian Forest Research Institute's Laboratory for Seed Testing (LIS) handled all samples except FSY1, FSY2 and FSY4 in 2022, which the Bayerisches Amt für Waldgenetik in Teisendorf, Germany, assessed. In the four-stand comparison the change of laboratory affects three of the four final observations. Restricting every year to those three stands removes the contrast between laboratories within 2022 but leaves a change of laboratory across years. The harvest schedule does not establish identical storage histories.

## Check against the article

The pooled Pearson correlation of TSW with SV across the 19 displayed pairs is **0.721757**, close to the **0.7271** in Table 5 on page 9. Rounding could account for this difference. For example, increasing the displayed SV at FSY1 in 2018 and FSY6 in 2020 by 0.25 percentage points and decreasing it by the same amount at FSY1, FSY2 and FSY4 in 2022 yields **0.727125**. All percentages still round to their printed values. This hypothetical example illustrates compatibility only. The analysis uses the original percentages. A pooled correlation includes both between-year and within-year variation and does not measure forecast performance in another year.

## Reproduction

Download the [publisher PDF](https://www.seefor.eu/images/arhiva/vol15_no1/gavranovic/gavranovic.pdf) and run the following in this directory with Python 3.10 or later and Poppler's pdftotext (tested with 25.03.0).

~~~sh
python3 -B extract.py gavranovic.pdf
python3 -B extract.py gavranovic.pdf --emit > rebuilt.csv
cmp quality.csv rebuilt.csv
~~~

The script verifies the PDF digest, extracts page 7, applies the laboratory assignments, checks the hypothetical rounding calculation and compares the result with the source extract. The separately published table image agreed with the PDF on mass, viability and the locations of dashes. The PDF retrieved on 14 December 2026 contained 1,476,019 bytes.

| File | SHA-256 |
| --- | --- |
| gavranovic.pdf | `a19fbeba5b27d5b64826f21e0629b74d3a8c51a50e902ac6eba4894072a1a36c` |
| quality.csv | `bec85ec7186d916742d7cbee09f0c48621c49e18e1e71f74784628c3db928b65` |
