"""Optional overlap audit using the original studies' workbooks and OptGERM."""
import argparse
from collections import Counter, defaultdict
from datetime import date, timedelta
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

import openpyxl

from extract_oak import load, parse


def sheet(rid, filename, digest, name, index, width, folder):
    if folder:
        data = (folder / filename).read_bytes()
    else:
        url = f"https://zenodo.org/records/{rid}/files/{quote(filename)}?download=1"
        with urlopen(url, timeout=60) as response:
            data = response.read()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected data for {rid}")
    w = openpyxl.load_workbook(BytesIO(data), read_only=True, data_only=True)
    rows = [r for r in w[name].iter_rows(min_row=2,max_col=width,values_only=True) if r[index]]
    w.close()
    by_id = {r[index]:r for r in rows}
    assert len(by_id) == len(rows)
    return by_id


def check(folder):
    rows = [r for r in load("OptGERM_Traits.csv",folder) if r["Species"] == "Quercus suber"]
    paired = [r for r in rows if r["CodeProv"][-4:] in ("2021","2022")
              and r["CodeProv"][:3] not in {"FAV","SAN","VIL"}]
    assert len(paired)==1589
    inconsistent = {r["Id_seed"] for r in paired if r["Germination"]=="0" and r["Survival"]=="1"}
    assert inconsistent=={"alc_01_05","tus_09_08","pad_05_05","QSub_fuen_10_02"}
    assert all(not r["First_leaf"] for r in paired if r["CodeProv"].endswith("2022"))
    early = {r["Id_seed"]:r for r in rows if r["CodeProv"].endswith("2021")}
    prior = sheet(8176786,"Quercus suber germination - Benito Garzon et al..xlsx",
                  "02ae24c52d7d24ecbf09fe608ac108030613d95251165dd994c853c19f68b4e6",
                  "Cork oak germination",0,19,folder)
    assert len(early)==898 and len(prior)==718 and prior.keys() <= early.keys()
    assert Counter(early[i]["CodeProv"] for i in early.keys()-prior.keys()) == {"FER2021":90,"TAB2021":90}
    for i,t in prior.items():
        x = early[i]
        assert (int(x["Germination"]),int(x["Day_temperature"]),int(x["T_Id_mother"])) == (t[13],t[10],t[6])
        if x["Seed_mass_fresh"]!="na":
            assert float(x["Seed_mass_fresh"]) == float(t[7])
    assert prior["alc_01_05"][13]==0 and prior["alc_01_05"][15]==6
    print("2021 workbook matched all 718 seed IDs, germination flags, day temperatures and maternal IDs")

    late = {r["Id_seed"].removeprefix("QSub_"):r for r in rows if r["CodeProv"].endswith("2022")}
    recent = sheet(21707185,"BDD_Quercus suber_2023.xlsx",
                   "85bf5e4af2459152c714098bdbb2ab574f8b46ae7aafe9c0c792ae43f5a36ed5",
                   "suivigermin",19,27,folder)
    assert len(late)==961 and len(recent)==965
    assert late.keys()=={i for i,t in recent.items() if t[22] is not None}
    epoch = date(1899,12,30)
    mass = defaultdict(set)
    changes = 0
    for i,x in late.items():
        t = recent[i]
        assert (int(x["Germination"]),int(x["Day_temperature"]),float(x["Seed_mass_fresh"])) == (t[24],t[22],float(t[15]))
        assert epoch+timedelta(days=t[21]) == parse(x["Sowing_Date"])
        mass[t[9]].add(t[15])
        if t[24]:
            assert epoch+timedelta(days=t[25]) == parse(x["Germination_date"])
            assert t[26] == t[25] - t[21]
            assert int(x["Germination_time"]) == max(1,t[26])
            changes += int(t[26]==0)
    assert len(mass)==64 and min(map(len,mass.values()))>1 and changes==85
    print("2022 workbook matched all 961 seed IDs with a temperature assignment, flags, masses and dates")
    print("85 sowing-day events coded day 0 in the 2022 workbook and day 1 in OptGERM")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input-dir",type=Path,help="folder containing OptGERM_Traits.csv and both workbooks")
    check(p.parse_args().input_dir)
