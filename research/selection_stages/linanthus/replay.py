"""Reproduce the Pearblossom maternal flower-color comparison using Python 3."""
import argparse
import csv
import hashlib
import io
from fractions import Fraction as F
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
SOURCE_SHA256 = "931beb83cdef761f115713659ece1401ee3c0827f1d702ca9717059a097311b4"


def read_table():
    text = (HERE / "table1.csv").read_text(encoding="utf-8")
    if hashlib.sha256(text.encode()).hexdigest() != SOURCE_SHA256:
        raise ValueError("Input differs from the verified Table 1 transcription.")
    rows = []
    for row in csv.DictReader(io.StringIO(text)):
        y, b, w, a, r, percent, d, z = map(F, row.values())
        p = percent / 100
        mu = p*b + (1-p)*w
        # A rounded percentage can conceal several possible integer counts.
        # Test compatibility with the published mean without selecting a count.
        possible = any(
            abs(100*F(k, d) - percent) <= F("0.05")
            and abs((k*b + (d-k)*w)/d - a) <= F("0.005")
            for k in range(int(d) + 1)
        )
        if not possible or abs(b/w - r) > F("0.005"):
            raise ValueError(f"Inconsistent printed summaries for {y}")
        rows.append(dict(year=int(y), b=b, w=w, p=p, d=d, z=z, a=a,
                         mu=mu, q=p*b/mu, output=d*mu))
    avg = mean(t["output"] for t in rows)
    if any(abs(t["output"]/avg - t["z"]) > F("0.0005") for t in rows):
        raise ValueError("Relative output disagrees with Table 1")
    return rows


def compare(rows, weight):
    total = sum(weight(t) for t in rows)

    def average(f):
        return sum(weight(t)*f(t) for t in rows)/total

    p = average(lambda t: t["p"])
    q = average(lambda t: t["q"])
    return (100*p, 100*q, 100*(q-p), average(lambda t: t["b"]/t["w"]),
            100*average(lambda t: t["b"] < t["w"]))


def rounding_limits(rows, weighted):
    """Enclose both shifts when inputs vary by half a printed unit."""
    lo = hi = denom_lo = denom_hi = F(0)
    for t in rows:
        p, b, w, d = (t[k] for k in ("p", "b", "w", "d"))
        pl, pu = p-F("0.0005"), p+F("0.0005")
        bl, bu = b-F("0.005"), b+F("0.005")
        wl, wu = w-F("0.005"), w+F("0.005")
        # q increases in p,b and decreases in w. Bound q and p separately.
        dl = pl*bl/(pl*bl + (1-pl)*wu) - pu
        du = pu*bu/(pu*bu + (1-pu)*wl) - pl
        low = high = 1
        if weighted:
            low = d*min(x*bl + (1-x)*wl for x in (pl, pu))
            high = d*max(x*bu + (1-x)*wu for x in (pl, pu))
        lo += min(dl*low, dl*high)
        hi += max(du*low, du*high)
        denom_lo += low
        denom_hi += high
    return (100*min(lo/denom_lo, lo/denom_hi),
            100*max(hi/denom_lo, hi/denom_hi))


def csv_text(header, records):
    file = io.StringIO()
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(header.split())
    for record in records:
        writer.writerow(f"{float(x):.9f}" if isinstance(x, F) else x for x in record)
    return file.getvalue()


def outputs(rows):
    equal = lambda t: F(1)
    output = lambda t: t["output"]
    printed = lambda t: t["z"]
    total = sum(map(output, rows))
    yield "annual.csv", csv_text(
        "year blue_plants_pct blue_mothers_seed_pct shift_pp estimated_output "
        "output_share_pct mean_seeds_minus_printed relative_output_minus_printed",
        [(t["year"], 100*t["p"], 100*t["q"], 100*(t["q"]-t["p"]), output(t),
          100*output(t)/total, t["mu"]-t["a"], len(rows)*output(t)/total-t["z"])
         for t in rows])
    yield "summary.csv", csv_text(
        "year_weights blue_plants_pct blue_mothers_seed_pct shift_pp mean_blue_white_ratio "
        "weight_pct_in_white_advantage_years rounding_low_pp rounding_high_pp",
        [("equal", *compare(rows, equal), *rounding_limits(rows, False)),
         ("output", *compare(rows, output), *rounding_limits(rows, True)),
         ("printed_relative_output", *compare(rows, printed), "", "")])
    omissions = []
    for t in rows:
        keep = [r for r in rows if r["year"] != t["year"]]
        omissions.append((t["year"], compare(keep, equal)[2], compare(keep, output)[2]))
    yield "omissions.csv", csv_text(
        "omitted_year equal_shift_pp output_shift_pp", omissions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved CSVs")
    check = parser.parse_args().check
    for name, text in outputs(read_table()):
        path = HERE / name
        if check:
            if path.read_text(encoding="utf-8") != text:
                raise SystemExit(f"Mismatch in {name}")
        else:
            path.write_bytes(text.encode())
        print(("Verified " if check else "Wrote ") + name)


if __name__ == "__main__":
    main()
