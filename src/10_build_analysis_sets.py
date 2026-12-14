"""Build the protocol section-7 analysis sets from extraction_master_v2.csv.

Outputs (data_analysis/):
  dose_set.csv        rows with n, cases and a measured noise level (mean, else midpoint of a two-sided range);
                      single-bound rows go to dose_set_single_bound.csv (sensitivity analysis 7)
  years_set.csv       exposed rows flagged exposure_years_stratum, years = stratum midpoint (open upper = low + 5;
                      open lower = high / 2)
  prevalence_set.csv  one total per study for the exposed workforce (overall row, or sum of non-overlapping
                      exposed rows); controls excluded
  contrast_set.csv    studies with an exposed total and a comparison group with a case count

Hearing-loss definition categories (protocol 8.1: PTA 0.5-4 kHz; high-frequency or notch; other) are assigned per
study in DEF_CATEGORY below, with the reason. The table is a judgement to be confirmed by both authors.
"""
import csv
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
MASTER = os.environ.get("NIHL_MASTER_V2", os.path.join(ROOT, "data_extraction", "extraction_master_v2.csv"))
OUT = os.environ.get("NIHL_SETS_OUT", os.path.join(ROOT, "data_analysis"))

DEF_CATEGORY = {   # study_no: (category, reason)
    "P40029681": ("PTA", "WHO mean 0.5,1,2,4 kHz >25 dB"),
    "40": ("PTA", "mean 0.5,1,2,4 kHz >25 dB"),
    "41": ("PTA", "PTA 0.5,1,2,4 kHz >25 dB"),
    "P38528033": ("PTA", "NIOSH mean 1,2,3,4 kHz >25 dB (speech-range average)"),
    "18": ("PTA", "average 0.5,1,2,3 kHz >25 dB (after tuning-fork screen)"),
    "P43073918": ("HF", "mean 3,4,6 kHz >25 dB"),
    "09": ("HF", ">25 dB at 4 kHz"),
    "10": ("HF", ">25 dB at 3, 4 or 6 kHz"),
    "11": ("HF", "mean 4,6,8 kHz >25 dB"),
    "24": ("HF", "4 kHz notch or high-frequency loss"),
    "36": ("HF", "high-frequency loss (criterion not stated)"),
    "38": ("HF", "binaural high-frequency average 3-8 kHz >25 dB"),
    "05": ("HF", "binaural high-frequency average >25 dB (exposed row); band not stated for strata/control"),
    "P23634321": ("HF", "notch 3-6 kHz criteria"),
    "P39618895": ("HF", "PTA >25 dB AND 3/4/6 kHz notch"),
    "P42891279": ("HF", "PTA >25 dB AND 3/4/6 kHz notch"),
    "33": ("other", "PTA-4 OR HFA-4, either ear"),
    "4": ("other", "criteria not stated"),
    "08": ("other", "WHO classification, frequencies not stated"),
    "14": ("other", ">25 dB at any frequency 0.25-8 kHz"),
    "22": ("other", "BERA, not pure-tone audiometry"),
    "23": ("other", "frequencies/threshold not stated"),
    "25": ("other", "threshold not stated"),
    "27": ("other", "any loss, rule not stated"),
    "28": ("other", ">40 dB (moderate or worse)"),
    "35": ("other", "hearing handicap >5%"),
    "42": ("other", "'raised thresholds', rule not stated"),
    "43": ("other", "criteria not stated"),
    "29": ("other", "secondary source, not stated"), "30": ("other", "secondary source, not stated"),
    "31": ("other", "secondary source, not stated"), "32": ("other", "secondary source, not stated"),
    "06": ("other", "no count"), "15": ("other", "no count"),
}


def f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def base(r):
    cat, why = DEF_CATEGORY[r["study_no"]]
    return dict(study_no=r["study_no"], author=r["first_author"].split()[0], year=r["year"], group=r["group_label"],
                is_control=int(r["is_control"] == "1"), n=int(float(r["n"])), cases=int(float(r["n_hl"])),
                definition=cat, age=f(r["age_mean"]), sector=r["sector"], flags=r["flags"],
                source_type=r["source_type"], noise_metric=r["noise_metric"])


def write(name, rows):
    os.makedirs(OUT, exist_ok=True)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def main(master=MASTER):
    rows = [r for r in csv.DictReader(open(master, encoding="utf-8")) if r["include"] == "yes"]
    have = [r for r in rows if r["n"] and r["n_hl"]]
    missing = {r["study_no"] for r in have} - set(DEF_CATEGORY)
    assert not missing, f"no definition category for {missing}"

    dose, single = [], []
    for r in have:
        if r["noise_metric"] == "not_measured" or "overlaps_other_rows" in r["flags"]:
            continue
        m, lo, hi = f(r["noise_mean_dBA"]), f(r["noise_low_dBA"]), f(r["noise_high_dBA"])
        if m is not None:
            L, how = m, "mean"
        elif lo is not None and hi is not None:
            L, how = (lo + hi) / 2, "midpoint"
        elif lo is not None or hi is not None:
            single.append(dict(base(r), L=lo if lo is not None else hi, L_low=lo, L_high=hi, L_source="single_bound"))
            continue
        else:
            continue
        dose.append(dict(base(r), L=round(L, 2), L_low=lo, L_high=hi, L_source=how))

    years = []
    for r in have:
        if "exposure_years_stratum" not in r["flags"] or r["is_control"] == "1":
            continue
        m, lo, hi = f(r["exposure_years_mean"]), f(r["exposure_years_low"]), f(r["exposure_years_high"])
        if lo is not None and hi is not None:
            y = (lo + hi) / 2
        elif lo is not None:
            y = lo + 5
        elif hi is not None:
            y = hi / 2
        elif m is not None:
            y = m
        else:
            continue
        nm, nlo, nhi = f(r["noise_mean_dBA"]), f(r["noise_low_dBA"]), f(r["noise_high_dBA"])
        L = nm if nm is not None else ((nlo + nhi) / 2 if nlo is not None and nhi is not None else None)
        if r["noise_metric"] == "not_measured":
            L = None
        years.append(dict(base(r), years=y, L=L, NIL=None if L is None else round(L + 10 * math.log10(y), 2)))

    prev, contrast = [], []
    by = {}
    for r in have:
        by.setdefault(r["study_no"], []).append(r)
    for s, rs in by.items():
        exp = [r for r in rs if r["is_control"] != "1" and "overlaps_other_rows" not in r["flags"]]
        if not exp:
            continue
        b = base(exp[0])
        n, c = sum(int(float(r["n"])) for r in exp), sum(int(float(r["n_hl"])) for r in exp)
        prev.append(dict(study_no=s, author=b["author"], year=b["year"], sector=b["sector"], n=n, cases=c,
                         definition=b["definition"], rows_summed=len(exp), source_type=b["source_type"],
                         flags=";".join(sorted({fl for r in exp for fl in r["flags"].split(";") if fl}))))
        ctrl = [r for r in rs if r["is_control"] == "1"]
        if ctrl:
            contrast.append(dict(study_no=s, author=b["author"], year=b["year"], n_exp=n, cases_exp=c,
                                 n_ctrl=sum(int(float(r["n"])) for r in ctrl),
                                 cases_ctrl=sum(int(float(r["n_hl"])) for r in ctrl), definition=b["definition"]))

    write("dose_set.csv", dose)
    write("dose_set_single_bound.csv", single)
    write("years_set.csv", years)
    write("prevalence_set.csv", prev)
    write("contrast_set.csv", contrast)
    write("definition_categories.csv", [dict(study_no=k, category=v[0], reason=v[1]) for k, v in DEF_CATEGORY.items()])
    nst = lambda x: len({r["study_no"] for r in x})
    print(f"dose {len(dose)} rows / {nst(dose)} studies (single-bound {len(single)}) | years {len(years)} / {nst(years)}"
          f" | prevalence {len(prev)} studies | contrast {len(contrast)} studies")


if __name__ == "__main__":
    main()
