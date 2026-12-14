"""Fresh Polish beech records from Fuchs et al. (2026), Figshare v1."""
from collections import Counter
import argparse
import csv
import hashlib
from io import StringIO
from pathlib import Path
from urllib.request import urlopen

URL = "https://ndownloader.figshare.com/files/70010727"
SHA = "a5780102d7efaed621ee8f02624f573b05bba321756a96672deef8e046b64aa1"
OUT = Path(__file__).with_name("fresh.csv")
SKIP = {"Fränkisches Hügelland", "M. Joska Šk. Okrasných Rostlin", "Jednostka Nieokreślona"}
MONTH = {"mar": 3, "kwi": 4, "maj": 5, "lip": 7, "sie": 8}


def name(text):
    for ch in "ąćęłńóśźżĄĆĘŁŃÓŚŹŻ":
        wrong = "".join(bytes([b]).decode("cp1250") if b not in {129, 131, 152} else chr(b)
                        for b in ch.encode("utf8"))
        text = text.replace(wrong, ch)
    assert not set("ĂÄĹ").intersection(text)
    return text


def number(text):
    if text[-1].isalpha():
        day, month = text.split(".")
        return int(day) + MONTH[month] / 10
    return float(text.replace(",", "."))


def extract(data):
    assert hashlib.sha256(data).hexdigest() == SHA
    lines = csv.DictReader(StringIO(data.decode("utf-8-sig")), delimiter=";")
    rows, counts, districts = [], Counter(), set()
    for i, r in enumerate(lines, 1):
        counts["input"] += 1
        d = name(r["NADL"])
        fields = ["czystosc", "masa1000", "viability"]
        purity, mass, rate = (number(r[k]) for k in fields)
        repaired = "+".join(k for k in fields if r[k][-1].isalpha())
        counts["repaired"] += bool(repaired)
        if d in SKIP or r["metoda"] == "RTG":
            counts[d if d in SKIP else "RTG"] += 1
            continue
        assert 0 < purity <= 100 and 0 < mass <= 1000 and 0 <= rate <= 100
        districts.add(d)
        counts["included"] += 1
        if int(r["storage"]) == 0:
            counts["fresh"] += 1
            counts["fresh repairs"] += bool(repaired)
            rows.append([i, d, int(r["Y"]), r["metoda"], mass, rate, repaired])
    assert (counts["input"], counts["repaired"], counts["included"], len(districts),
            counts["fresh"], counts["fresh repairs"]) == (13408, 43, 13387, 380, 5405, 8)
    out = StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["row", "district", "year", "method", "mass_g_per_1000", "rate_pct", "repaired"])
    w.writerows(rows)
    print(dict(counts))
    return out.getvalue().encode("utf8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", type=Path, help="Original seedqual_MD_HF_mod.csv (Figshare 70010727)")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    b = extract(a.csv.read_bytes() if a.csv else urlopen(URL, timeout=60).read())
    if a.write:
        OUT.write_bytes(b)
    assert OUT.read_bytes() == b
    print("Verified", OUT.name, hashlib.sha256(b).hexdigest())
