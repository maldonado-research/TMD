"""Rebuild the Orkić et al. winter wheat table with Python's standard library."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
import re
from statistics import mean, stdev
import subprocess
from urllib.request import urlopen
from xml.etree import ElementTree as ET

URL = "https://mdpi-res.com/d_attachment/agronomy/agronomy-15-02115/article_deploy/agronomy-15-02115.xml"
DOI = "10.3390/agronomy15092115"
YEARS = list(range(2018, 2013, -1))
SEASONS = [f"{y-1}/{y}" for y in YEARS]
DURATIONS = [str(2019 - y) for y in YEARS]
DEST = Path(__file__).with_name("germination.csv")
EXCERPT = DEST.with_name("tables.xml")


def require(test, reason):
    if not test:
        raise ValueError(reason)


def recover_count(pct):
    # With three 50-seed replicates, successive totals differ by 2/3 percentage point.
    # Work in hundredths of a percent to avoid ties caused by binary rounding.
    require(re.fullmatch(r"\d{1,3}\.\d\d", pct) is not None, "unexpected percentage")
    hundredths = int(pct.replace(".", ""))
    matches = [n for n in range(151) if abs(200*n - 3*hundredths) <= 1]
    require(len(matches) == 1, "percentage incompatible with 150 seeds")
    return matches[0]


def parse_xml(raw):
    root = ET.fromstring(raw)
    require(root.findtext("./front/article-meta/article-id[@pub-id-type='doi']") == DOI, "wrong article")

    def table(n):
        wrapper, = root.findall(f".//table-wrap[@id='agronomy-15-02115-t{n:03}']")
        return [[" ".join("".join(x.itertext()).split()) for x in row] for row in wrapper.iter("tr")]

    require(table(1) == [
        ["Production Year", *SEASONS],
        ["Duration of storage", "one year", "two years", "three years", "four years", "five years"]
    ], "unexpected Table 1")
    seasons, durations, *rows, tukey, cv = table(3)
    require(seasons == ["Cultivar", *SEASONS, "Mean ± SD"], "unexpected Table 3 years")
    require(durations == ["Storage Duration (years)", *DURATIONS, ""], "unexpected ages")
    require(tukey[0] == "Tukey HSD" and cv[0] == "CV (%)", "unexpected summary rows")
    require(len(rows) == len({row[0] for row in rows}) == 50, "cultivar roster differs")
    output = []
    for name, *pcts, summary in rows:
        require(len(pcts) == 5 and name, "incomplete row")
        for pct in pcts:
            recover_count(pct)
        printed = [float(pct) for pct in pcts]
        require(f"{mean(printed):.2f} ± {stdev(printed):.2f}" == summary, "row check failed for "+name)
        output.extend((name, year, 2019-year, pct) for year, pct in zip(YEARS, pcts))
    for year, reported, rel_sd in zip(YEARS, ["90.92", "96.21", "95.01", "91.57", "80.48"], cv[1:6]):
        x = [float(p) for _, y, _, p in output if y == year]
        require(len(x) == 50 and f"{mean(x):.2f}" == reported, "Section 3.3 mean differs")
        require(f"{100*stdev(x)/mean(x):.2f}" == rel_sd, "column CV differs")
    return sorted(output)


def check_pdf(pdf, rows):
    text = subprocess.check_output(
        ["pdftotext", "-layout", "-enc", "UTF-8", str(pdf.resolve()), "-"]
    ).decode("utf-8")
    body = text.split("Table 3. Germination (%) for each production year.", 1)[1].split("Tukey HSD", 1)[0]
    require(" ".join(SEASONS) in " ".join(body.split()), "PDF year labels differ")
    pdf_rows = []
    for line in body.splitlines():
        fields = line.split()
        if len(fields) >= 9 and fields[0] != "Cultivar" and fields[-2] == "±":
            name = " ".join(fields[:-8])
            pdf_rows.extend((name, y, 2019-y, p) for y, p in zip(YEARS, fields[-8:-3]))
    require(sorted(pdf_rows) == rows, "PDF and XML disagree")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--xml", type=Path, default=EXCERPT, help="publisher XML or local excerpt")
    source.add_argument("--fetch", action="store_true", help="fetch publisher XML instead")
    parser.add_argument("--pdf", type=Path, help="also compare the publisher PDF with pdftotext")
    parser.add_argument("--write", action="store_true", help="write CSV instead of checking")
    args = parser.parse_args()
    if not args.fetch:
        raw = args.xml.read_bytes()
    else:
        with urlopen(URL, timeout=60) as response:
            raw = response.read()
    print("XML SHA-256", hashlib.sha256(raw).hexdigest())
    rows = parse_xml(raw)
    if args.fetch or args.xml != EXCERPT:
        for tag in (b"t001", b"t003"):
            pattern = b'<table-wrap id="agronomy-15-02115-' + tag + b'".*?</table-wrap>'
            published, = re.findall(pattern, raw, re.S)
            local, = re.findall(pattern, EXCERPT.read_bytes(), re.S)
            require(local == published, "source table bytes differ from local excerpt")
    if args.pdf:
        print("PDF SHA-256", hashlib.sha256(args.pdf.read_bytes()).hexdigest())
        check_pdf(args.pdf, rows)
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["cultivar", "harvest_year", "storage_years", "germination_pct"])
    writer.writerows(rows)
    data = out.getvalue().encode("utf-8")
    if args.write:
        DEST.write_bytes(data)
    else:
        require(DEST.read_bytes() == data, "reference CSV differs")
    print("Rows", len(rows), "CSV SHA-256", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
