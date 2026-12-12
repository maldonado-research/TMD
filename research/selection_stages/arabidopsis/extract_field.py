"""Recover observed denominators and fruit totals from Roles et al. (2016), Table S5."""
import argparse
import csv
import hashlib
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ZIP_SHA = "d4f5871c8e8181b0a8b8233143f872e416a0df8253f96482fe33b3508146e3ba"
PDF_SHA = "e0665df24c95eb44b37b496ac7440df5992596c581f1df7d5c1e40690fc2f3e6"
TEX_SHA = "377917519c311cab24874cd9e4586bd83a621997858d50eb6d2ef8c8e8594961"
SEEDS = 140  # 28 per subline x five sublines at each site
# Table 1. Planted MA seeds, observed total fitness, observed fruit among
# flowering plants, and corresponding means in hundredths of a fruit.
MARGINS = {"Michigan": (7000, 6986, 620, 62, 695),
           "Virginia": (7000, 7000, 1606, 4014, 17495)}
COLUMNS = ("line", "mi_observed", "mi_fruits", "va_observed", "va_fruits")


def verify(blob, digest):
    if hashlib.sha256(blob).hexdigest() != digest:
        raise ValueError(f"Source does not match SHA-256 {digest}")


def source_rows(path):
    verify(path.read_bytes(), ZIP_SHA)
    with zipfile.ZipFile(path) as archive:
        pdf = archive.read("evo12913-sup-0001-tableS1-S5.pdf")
        tex = archive.read("evo12913-sup-0002-tableS1-S5.tex")
    verify(tex, TEX_SHA)
    verify(pdf, PDF_SHA)
    pdf_text = subprocess.check_output(
        ["pdftotext", "-layout", "-", "-"], input=pdf).decode()
    table = pdf_text.split("Table S5: Line means and standard errors", 1)[1]
    pdf_rows = [r.split() for r in table.splitlines()
                if re.match(r"^\s*P?\d+\s+\d+\.\d{3}", r)]
    tex_table = tex.decode().rsplit(r"\showrowcolors", 1)[1].split(r"\end{longtable}", 1)[0]
    tex_rows = [[s.strip() for s in r.split("&")]
                for r in tex_table.split(r"\\") if r.strip()]
    if tex_rows != pdf_rows or len(tex_rows) != 56:
        raise ValueError("Table S5 rows or PDF and TeX values disagree")
    if [r[0] for r in tex_rows[50:]] != ["P1", "P14", "P26", "P35", "P7", "P87"]:
        raise ValueError("Unexpected ancestor labels")
    rows = {}
    for label, *values in tex_rows[:50]:
        if len(values) != 4 or not all(re.fullmatch(r"\d+\.\d{3}", v) for v in values):
            raise ValueError(f"Unexpected precision in line {label}")
        rows[int(label)] = tuple(int(v.replace(".", "")) for v in values)
    if len(rows) != 50:
        raise ValueError("Repeated MA identifier")
    return rows


def compatible_total(mean, n):
    """Mean in thousandths. At most one integer total for each n <= 140."""
    total = (n * mean + 500) // 1000
    if 2 * abs(1000 * total - n * mean) <= n:
        return total
    return None


def check_standard_error(total, n, se):
    # For integer observations, the sum of squares has the parity of the sum.
    # S2 = sum^2/n + n(n-1)*SE^2. Test consistency with a rounded sample SE.
    scale = 2000**2
    lower = scale * total**2 + n*n*(n-1)*(2*se-1)**2
    upper = scale * total**2 + n*n*(n-1)*(2*se+1)**2
    s2 = (lower + n*scale - 1) // (n*scale)
    s2 += (total - s2) % 2
    if s2*n*scale > upper:
        raise ValueError("No compatible sum of squares")


def recover(rows, site, offset):
    planted, observed, harvested, mean, conditional = MARGINS[site]
    out = {}
    for line, values in rows.items():
        m, se = values[offset:offset+2]
        for n in range(SEEDS, SEEDS - (planted-observed) - 1, -1):
            total = compatible_total(m, n)
            if total is not None:
                check_standard_error(total, n, se)
                out[line] = n, total
                break
        else:
            raise ValueError(f"No feasible denominator for {site} line {line}")
    # If the sum of the per-line maxima is exactly the observed count, each
    # line must attain its maximum. Otherwise do not assume uniqueness.
    if sum(n for n, t in out.values()) != observed:
        raise ValueError(f"Denominators unresolved for {site}")
    fruits = sum(t for n, t in out.values())
    for n, m in ((observed, mean), (harvested, conditional)):
        if 2 * abs(100 * fruits - n*m) > n:
            raise ValueError(f"Table 1 mean disagrees for {site}")
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("journal_zip", type=Path)
    data = source_rows(parser.parse_args().journal_zip)
    mi = recover(data, "Michigan", 0)
    va = recover(data, "Virginia", 2)
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(COLUMNS)
    for line in sorted(data):
        writer.writerow((line, *mi[line], *va[line]))
