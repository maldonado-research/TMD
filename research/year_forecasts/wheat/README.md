# Winter wheat in Croatia

[Orkić et al. (2025), *Agronomy* 15, 2115](https://doi.org/10.3390/agronomy15092115) reported final germination percentages for 50 Croatian winter wheat cultivars across five harvests. The [publisher XML](https://mdpi-res.com/d_attachment/agronomy/agronomy-15-02115/article_deploy/agronomy-15-02115.xml) and [PDF](https://mdpi-res.com/d_attachment/agronomy/agronomy-15-02115/article_deploy/agronomy-15-02115.pdf) agree on the 250 percentages in Table 3. The article makes the underlying data available on request. This extract uses only the published tables.

**The five sets of seeds were assessed together in 2019.** Holding back 2018 tests transfer to a later harvest using earlier harvest labels. The 2019 observations on earlier crops would not have been available in 2018. Storage duration equals 2019 minus harvest year, so changes with weather, storage and seed age cannot be separated here. The authors also mention changes of site and soil with crop rotation and a separate project for the final crop. The table gives one percentage per cultivar and harvest. It contains no seed masses or separate replicate results.

## Reading the data

* [tables.xml](tables.xml) preserves the publisher's Table 1 and Table 3 elements verbatim in a shorter XML document that retains the article title, DOI and permissions.
* [germination.csv](germination.csv) keeps cultivar spelling and two decimal places from Table 3. The harvest year is the ending year of each production season. The storage column follows Tables 1 and 3, section 3.3 and the 2019 assessment date. An introductory sentence in section 2 reverses the durations of the first and last crops.
* The response is the final germination percentage. The paper also describes an earlier count called germination energy. These are different endpoints.
* Each cultivar has five rows, in chronological order. The source orders cultivars by their mean across all five years. The CSV sorts by name and drops the mean and standard deviation to avoid using information from the held-out harvest.
* Section 2.3 reports three replicates of 50 seeds per cell, giving 150 nominal starts per cell and 37,500 overall. Every printed percentage is compatible with exactly one integer total at that denominator. For percentage $p$ in the CSV, that total is the nearest integer to $1.5p$. This is a reconstruction under equal, complete replication. It does not recover the allocation to individual replicates.
* The printed percentages reproduce all 50 row means and sample standard deviations, all five seasonal means in section 3.3 and all five coefficients of variation to the displayed precision. Using reconstructed fractions changes five row standard deviations by 0.01 percentage point. We preserve the published percentages in the file.

## Verification

From this directory, run `python3 -B extract.py` for an offline comparison with the bundled excerpt. Use `--write` to rebuild the CSV. Only the Python standard library is needed for the XML check.

To repeat the comparison with the publisher, save the linked documents as `source.xml` and `source.pdf` and run the following command. It checks the XML table elements byte for byte and parses Table 3 on PDF pages 7–8 using Poppler's `pdftotext` (tested with version 25.03.0). Alternatively, use `--fetch` in place of `--xml source.xml` to request the publisher XML directly if network access is available.

~~~sh
python3 -B extract.py --xml source.xml --pdf source.pdf
~~~

| File checked on 14 December 2026 | SHA-256 |
|---|---|
| Publisher XML as retrieved via Firecrawl | `9561105151838701a3b52b78cfa0a00b4647bff08d4fd40db8cc7c2726a65fc9` |
| Publisher PDF | `a01480c3f27011d9719bf108814f703b209691a70bb6895714c1f62d5eb33d9d` |
| tables.xml | `6d98d2da97beac09cc1530c2ed60ae4a8e0b53b26519483ba2d4bb639eadce4e` |
| germination.csv | `b4748ea2b0ca24a15855790ff5e92695c2950d5e5e52138726733b1a8c413109` |

## Attribution

Tables and derived data adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). © 2025 Vedran Orkić, Sunčica Kujundžić, Sanja Grubišić Šestanj, Boris Ravnjak, Sonja Petrović, Sonja Vila, Andrijana Rebekić, Darko Kiš, Jurica Jović, Antun Jozinović, Drago Šubarić, Nicolae Marinel Horablaga, Emilian Onișan and Vlado Guberac. [*The Impact of Weather Conditions and Storage Duration on the Germination of Croatian Winter Wheat (Triticum aestivum L.) Varieties*](https://doi.org/10.3390/agronomy15092115).
