"""Check the Croatian beech extract against Table 4 of the publisher PDF."""

import argparse
import csv
import hashlib
import io
from pathlib import Path
import re
import statistics
import subprocess
import sys

PDF_SHA256 = "a19fbeba5b27d5b64826f21e0629b74d3a8c51a50e902ac6eba4894072a1a36c"
CSV_SHA256 = "bec85ec7186d916742d7cbee09f0c48621c49e18e1e71f74784628c3db928b65"
YEARS = ("2016", "2018", "2020", "2022")
SITES = tuple(f"FSY{i}" for i in range(1, 7))


def extract(pdf):
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != PDF_SHA256:
        raise ValueError("Expected the publisher PDF identified in README.md")
    page = subprocess.check_output(
        ["pdftotext", "-layout", "-f", "7", "-l", "7", str(pdf.resolve()), "-"],
        encoding="utf-8",
    )
    table = page.split("Table 4. Quality of beechnuts", 1)[1]
    sites = tuple(re.findall(r"FSY\d", table))
    years = tuple(re.findall(r"^\s*(20\d\d)\s*$", table, re.M))
    if sites != SITES or years != YEARS:
        raise ValueError("Unexpected study sites or years")
    rows = []
    for year, group in zip(years, table.split("Purity (%)")[1:], strict=True):
        if year not in group:
            raise ValueError("Unexpected year order")
        mass = re.search(r"TSW \(g\)(.*)", group)[1].split()
        sv = re.search(r"SV \(%\)(.*)", group)[1].split()
        for site, m, v in zip(sites, mass, sv, strict=True):
            if (m, v) == ("-", "-"):
                continue
            if not (float(m) > 0 and 0 <= int(v) <= 100):
                raise ValueError("Invalid table entry")
            # Laboratory assignments are given in the methods on page 5.
            german = year == "2022" and site in ("FSY1", "FSY2", "FSY4")
            rows.append((year, site, m, v, "Teisendorf" if german else "LIS"))
    return rows


def as_csv(rows):
    result = io.StringIO()
    w = csv.writer(result, lineterminator="\n")
    w.writerow(["year", "site", "mass_g_per_1000", "viability_percent", "lab"])
    w.writerows(rows)
    return result.getvalue().encode("ascii")


def rounding_check(rows):
    # Hypothetical percentages only. The data used for the study stay unchanged.
    plus = {("2018", "FSY1"), ("2020", "FSY6")}
    minus = {("2022", "FSY1"), ("2022", "FSY2"), ("2022", "FSY4")}
    x = [float(t[2]) for t in rows]
    y = [int(t[3]) for t in rows]
    example = [
        int(v) + 0.25 * (((year, site) in plus) - ((year, site) in minus))
        for year, site, _, v, _ in rows
    ]
    if [round(v) for v in example] != y:
        raise ValueError("Example changes the printed percentages")
    r = statistics.correlation(x, y)
    possible = statistics.correlation(x, example)
    if round(r, 6) != 0.721757 or round(possible, 4) != 0.7271:
        raise ValueError("Check rounding example")
    print(f"Pearson r from Table 4 = {r:.8f}. Hypothetical r = {possible:.8f}.",
          file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="Local copy of gavranovic.pdf")
    parser.add_argument("--emit", action="store_true", help="Print the CSV to stdout")
    args = parser.parse_args()
    rows = extract(args.pdf)
    blob = as_csv(rows)
    if len(rows) != 19 or hashlib.sha256(blob).hexdigest() != CSV_SHA256:
        raise ValueError("Check the extracted table")
    rounding_check(rows)
    if args.emit:
        sys.stdout.buffer.write(blob)
    elif blob != Path(__file__).with_name("quality.csv").read_bytes():
        raise ValueError("quality.csv differs from the extracted table")
    else:
        print("Verified 19 site-year records against Table 4.")


if __name__ == "__main__":
    main()
