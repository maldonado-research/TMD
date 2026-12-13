"""Recover the paired cork oak seed harvests from OptGERM. Python stdlib."""
import argparse
from collections import Counter
from csv import DictReader, DictWriter
from datetime import datetime
from hashlib import sha256
from io import StringIO
from pathlib import Path
from urllib.request import urlopen

DOI = "10.5281/zenodo.22043408"
RECORD = "https://zenodo.org/records/22043408/files/"
DIGESTS = {
    "OptGERM_Traits.csv": "becc263ea9989b082179df7c1b3c2e981d235131f7704bcf609b097075df3881",
    "OptGERM_Provenances.csv": "a3fb6594a47887121e89d850cc694fd136f2f0805bee85440923e9cb45c1e006",
}
ROSTER = ("FER","FUE","LAL","MOM","PAD","QUI","TAB","TUS")


def load(name, local):
    if local:
        data = (local / name).read_bytes()
    else:
        with urlopen(RECORD + name + "?download=1", timeout=60) as response:
            data = response.read()
    if sha256(data).hexdigest() != DIGESTS[name]:
        raise ValueError(f"Unexpected {name}. Check against {DOI}.")
    return list(DictReader(StringIO(data.decode("latin1")), delimiter=";"))


def parse(value):
    return datetime.strptime(value, "%d/%m/%Y").date()


def extract(local):
    traits = load("OptGERM_Traits.csv", local)
    sources = load("OptGERM_Provenances.csv", local)
    assert len(traits) == 15774 and len(sources) == 53
    species = "Quercus suber"
    prov = {r["CodeProv"]:r for r in sources if r["Species"] == species}
    assert len(prov) == sum(r["Species"] == species for r in sources) == 20
    years = {2021,2022}
    for code,p in prov.items():
        assert code[-4:] == p["Collection year"]
    roster = sorted({c[:-4] for c in prov if all(c[:-4]+str(y) in prov for y in years)})
    assert tuple(roster) == ROSTER
    populations = []
    for src in roster:
        a,b = prov[src+"2021"], prov[src+"2022"]
        for key in ("Provenance","Country","Latitude","Longitude","Elevation"):
            assert a[key] == b[key]
        populations.append(dict(source=src, name=a["Provenance"],
                                country={"Potugal":"Portugal"}.get(a["Country"],a["Country"]),
                                latitude=a["Latitude"],longitude=a["Longitude"],elevation=a["Elevation"]))
    sampled = [(i,r) for i,r in enumerate(traits,2) if r["Species"] == species]
    assert len(sampled) == len({r["Id_seed"] for _,r in sampled}) == 1964
    assert {r["CodeProv"] for _,r in sampled} == set(prov)
    output = []
    for i,r in sampled:
        code = r["CodeProv"]
        p = prov[code]
        src, year = code[:-4], int(p["Collection year"])
        if src not in roster or year not in years:
            continue
        for k in ("Longitude","Latitude","Elevation"):
            assert float(p[k]) == float(r[k])
        assert r["Country"].lower() == p["Country"].replace("Potugal","Portugal").lower()
        t = int(r["Day_temperature"])
        night = int(r["Night_temperature"])
        assert t in (15,20,25) and night == t-5
        ok = int(r["Germination"])
        assert ok in (0,1)
        mass = r["Seed_mass_fresh"]
        if mass == 'na':
            mass = ''
        else:
            assert 0 < float(mass) < 20
        assert r["Note"] in ("","parasite")
        sowing = parse(r["Sowing_Date"])
        assert sowing == datetime.strptime(p["SowingDateNS"],"%d/%m/%y").date()
        gd = r["Germination_date"]
        if gd in ("","NA"):
            assert ok == 0 and r["Germination_time"] in ("0","","NA")
            date, time, elapsed = "", "", ""
        else:
            date = parse(gd).isoformat()
            time = int(r["Germination_time"])
            elapsed = (parse(gd)-sowing).days
            assert elapsed >= 0 and time in (elapsed, max(1,elapsed))
        output.append(dict(row=i,source=src,year=year,code=code,seed=r["Id_seed"],
                           mother=r["T_Id_mother"],temperature=t,night=night,mass=mass,
                           germinated=ok,parasite=int(bool(r["Note"])),sowing_date=sowing.isoformat(),
                           germination_date=date,germination_time=time,elapsed=elapsed))
    assert len({(r["source"],r["year"],r["temperature"]) for r in output}) == 48
    assert Counter(r["year"] for r in output) == {2021:628,2022:961}
    assert Counter(r["year"] for r in output if r["germinated"]) == {2021:257,2022:801}
    assert Counter(r["code"] for r in output if not r["mass"]) == {"TAB2021":9,"QUI2021":2}
    assert [r["seed"] for r in output if not r["germinated"] and r["germination_date"]] == ["alc_01_05"]
    assert sum(r["elapsed"] != r["germination_time"] for r in output) == 85
    return output,populations


def write(path,rows):
    with path.open("w",encoding="utf-8",newline="") as f:
        writer = DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir",type=Path,help="local directory with the two original CSVs")
    parser.add_argument("--output-dir",type=Path,required=True)
    args = parser.parse_args()
    seeds,sites = extract(args.input_dir)
    args.output_dir.mkdir(exist_ok=True,parents=True)
    write(args.output_dir/"seeds.csv",seeds)
    write(args.output_dir/"populations.csv",sites)
    print(f"Wrote {len(seeds)} seed records across {len(sites)} populations")
