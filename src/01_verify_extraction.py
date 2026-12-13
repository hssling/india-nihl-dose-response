"""Check every number in an extraction CSV against the plain text of its source.

For each data row, each numeric field (n, noise levels, exposure years, age, n_hl, prevalence,
hearing-protection use) must appear verbatim in the study's source text, unless the notes say the
value was computed. Rows are matched to sources by study number (file name prefix in fulltexts/_text).

Usage:  python -I src/01_verify_extraction.py <extraction.csv> [<extraction2.csv> ...]
Exit code 1 if any non-computed number is not found.
"""
import csv
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEXT_DIR = os.environ.get("NIHL_TEXT_DIR", os.path.join(HERE, "..", "fulltexts", "_text"))
FIELDS = ["n", "noise_mean_dBA", "noise_low_dBA", "noise_high_dBA", "exposure_years_mean",
          "exposure_years_low", "exposure_years_high", "age_mean", "n_hl", "prev_hl_pct", "hpd_use_pct"]


def load_sources():
    src = {}
    for f in glob.glob(os.path.join(TEXT_DIR, "*.txt")):
        stem = os.path.basename(f)[:-4]
        t = open(f, encoding="utf-8").read()
        # normalise middle dots, thin spaces and similar so "90·2" matches "90.2"
        t = t.replace("·", ".").replace(" ", " ").replace(" ", " ")
        if stem.startswith("ABSTRACTS"):
            for block in re.split(r"===== #", t)[1:]:
                num = int(block.split()[0])
                src[num] = block
        else:
            m = re.match(r"(\d+)", stem)
            if m:
                src[int(m.group(1))] = src.get(int(m.group(1)), "") + "\n" + t
    return src


def found(value, text):
    v = value.strip()
    if not v:
        return None
    try:
        f = float(v)
    except ValueError:
        return None
    cands = {v}
    if f == int(f):
        cands |= {str(int(f)), f"{int(f)}.0"}
    else:
        # include trailing-zero forms: a table may print 47.40 for the value 47.4
        cands |= {f"{f:g}", f"{f:.1f}", f"{f:.2f}", f"{f:.2f}".rstrip("0")}
    return any(re.search(r"(?<![\d.])" + re.escape(c) + r"(?![\d])", text) for c in cands if c)


def main(paths):
    src = load_sources()
    bad = total = 0
    for p in paths:
        for r in csv.DictReader(open(p, encoding="utf-8")):
            if r["group_label"].strip().upper() == "EXCLUDED":
                continue
            key = r.get("study_no") or r.get("pmid")
            try:
                num = int(str(key).strip())
            except ValueError:
                print(f"?? unknown study key {key}")
                continue
            text = src.get(num)
            if text is None:
                print(f"{num}: no source text found")
                bad += 1
                continue
            total += 1
            computed = "computed" in r["notes"].lower()
            miss = [f"{k}={r[k]}" for k in FIELDS if found(r[k], text) is False]
            if miss:
                flag = "computed-ok?" if computed else "NOT FOUND"
                print(f"{num:>3} | {r['group_label'][:34]:34} | {flag}: {', '.join(miss)}")
                if not computed:
                    bad += 1
    print(f"\nrows checked: {total} | rows with an unmatched, non-computed number: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
