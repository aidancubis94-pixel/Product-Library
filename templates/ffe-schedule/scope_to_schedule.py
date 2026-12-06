"""Turn a project scope (CSV, one line per visible fitting) into an FF&E schedule data file, and optionally the PDF.

    python3 scope_to_schedule.py <scope.csv> <schedule.yaml> [--pdf out.pdf]
        [--project "6A Hillside Avenue, Vaucluse"] [--quote Q7091] [--rev A] [--date "3 December 2026"]
        [--prepared-for "Architect review"]

Scope columns (see scope-template.csv; only code, product and qty are needed, the rest may be blank):
  code          KP-01, TS-01 ... The prefix picks the category from categories.yaml when `category` is blank.
  category      a key from categories.yaml (needed to tell ceiling-speakers / outdoor-speakers / tv-audio apart,
                which all use SP)
  item          wording for the schedule table, e.g. "In-ceiling speaker, weather resistant" (default: the
                category's item)
  product       manufacturer and product name, e.g. "DALI Phantom E-80"
  model         model / part number, e.g. "C4-KCB-C-SW"
  finish        finish as quoted
  alternatives  other finishes, e.g. "Black; Satin Nickel" (blank = "Not reviewed"; "None identified" if looked
                for and none found)
  qty           number
  where         rooms or "As placed on the automation plans."
  size          size on the wall / ceiling, e.g. "40 mm wide, 130 mm tall and 28 mm deep"
  picture       product picture (path relative to the data file); blank prints a "to follow" card
  alt_picture   picture of the first alternative finish

The data file it writes is meant to be read over and edited: the wording of "What you are looking at", "To
confirm", the pictures and room scenes are all in it. Then build the PDF with build_ffe_schedule.py.
"""
import argparse
import csv
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP_ALT = {"", "not reviewed", "none identified", "none", "n/a", "-"}


def clean(v):
    return re.sub(r"\s+", " ", (v or "").strip())


def qty_text(q):
    q = clean(q)
    if re.fullmatch(r"\d+(\.\d+)?", q):
        return f"{float(q):g}x"
    return q


def sentence(t):
    t = clean(t)
    return t if not t or t.endswith((".", "!", "?")) else t + "."


def load_scope(path, cats):
    by_prefix = {}
    for key, c in cats.items():
        by_prefix.setdefault(c["prefix"], key)        # first category listed wins for a shared prefix
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            r = {k.strip().lower(): clean(v) for k, v in r.items() if k}
            if not r.get("code") and not r.get("product"):
                continue
            if r.get("code", "").startswith("#"):
                continue
            cat = r.get("category") or by_prefix.get(re.sub(r"[-\d\s]+$", "", r.get("code", "")).upper())
            if cat not in cats:
                sys.exit(f"{r.get('code')}: no category (give one of {', '.join(cats)})")
            r["category"] = cat
            rows.append(r)
    return rows


def selection(key, cat, items):
    """One selection page from the scope lines of one category."""
    single = len(items) == 1
    sel = {"title": cat["title"], "category": key}
    if cat.get("page", True) is False:
        sel["page"] = False
    if cat.get("card_bg"):
        sel["card_bg"] = cat["card_bg"]
    if cat.get("looking_at"):
        sel["looking_at"] = clean(cat["looking_at"])

    table = []
    for it in items:
        alts = it.get("alternatives") or "Not reviewed"
        table.append({"code": it.get("code", ""), "item": it.get("item") or cat["item"],
                      "product": it.get("product", ""), "finish": it.get("finish") or "As supplied",
                      "alternatives": alts, "qty": qty_text(it.get("qty"))})
    sel["items"] = table

    def product(it):
        p = it.get("product", "")
        return f"{p} ({it['model']})" if it.get("model") else p

    aq = []
    if single:
        it = items[0]
        aq.append(["Product", product(it)])
        aq.append(["Finish as quoted", it.get("finish") or "As supplied"])
        if it.get("size"):
            aq.append(["Size", it["size"]])
        aq.append(["Quantity", qty_text(it.get("qty"))])
        aq.append(["Where", sentence(it.get("where") or "As placed on the automation plans")])
    else:
        finishes = {it.get("finish") for it in items}
        for it in items:
            label = it.get("item") or it.get("code")
            text = product(it)
            if len(finishes) > 1 and it.get("finish"):
                text += f", {it['finish']}"
            if it.get("size"):
                text += f". {sentence(it['size'])}"
            text = sentence(text) + f" {qty_text(it.get('qty'))}" + (f": {it['where']}" if it.get("where") else "")
            aq.append([label, sentence(text)])
        if len(finishes) == 1 and items[0].get("finish"):
            aq.append(["Finish as quoted", items[0]["finish"]])
        if not any(it.get("where") for it in items):
            aq.append(["Where", "As placed on the automation plans."])
    sel["as_quoted"] = aq

    alts = []
    for it in items:
        a = it.get("alternatives", "")
        if a.lower() in SKIP_ALT:
            continue
        a = "; ".join(x.strip() for x in a.split(";") if x.strip())
        alts.append(sentence(a if single else f"{it.get('item') or it.get('code')}: {a}"))
    if not alts:
        looked = any(it.get("alternatives", "").lower() == "none identified" for it in items)
        alts = ["No alternative finish has been identified." if looked else "Alternatives have not been reviewed."]
    sel["alternatives"] = list(dict.fromkeys(alts))
    sel["to_confirm"] = list(cat.get("to_confirm") or [])

    pics = []
    for it in items:
        tag = "As quoted" if single else f"{it.get('code')}, as quoted"
        pics.append({"image": it.get("picture") or None, "tag": tag,
                     "caption": it.get("finish") or it.get("product") if single else product(it)})
    for it in items:
        a = it.get("alternatives", "")
        if a.lower() in SKIP_ALT or len(pics) >= 5:
            continue
        first = a.split(";")[0].strip()
        pics.append({"image": it.get("alt_picture") or None,
                     "tag": "Alternative" if single else f"Alternative to {it.get('code')}", "caption": first})
    sel["pictures"] = pics[:5]
    sel["scenes"] = [{"image": None, "caption": None}]
    return sel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scope")
    ap.add_argument("out")
    ap.add_argument("--pdf", default=None)
    ap.add_argument("--project", default="[Project address]")
    ap.add_argument("--quote", default=None)
    ap.add_argument("--rev", default="[Rev]")
    ap.add_argument("--date", default="[Date]")
    ap.add_argument("--prepared-for", default="Architect review")
    a = ap.parse_args()

    with open(os.path.join(HERE, "categories.yaml")) as f:
        cats = yaml.safe_load(f)
    rows = load_scope(a.scope, cats)
    sels = []
    for key, cat in cats.items():            # pages in library order
        items = [r for r in rows if r["category"] == key]
        if items:
            sels.append(selection(key, cat, items))
    data = {
        "project": {"project": a.project, "quote_ref": a.quote, "revision": a.rev, "date": a.date,
                    "prepared_for": a.prepared_for, "cover_image": None},
        "selections": sels,
    }
    with open(a.out, "w") as f:
        f.write("# FF&E schedule data, written by scope_to_schedule.py from "
                f"{os.path.basename(a.scope)}. Edit freely, then:\n"
                "#   python3 build_ffe_schedule.py <this file> [out.pdf]\n")
        yaml.safe_dump(data, f, sort_keys=False, allow_unicode=True, width=110)
    pages = sum(1 for s in sels if s.get("page", True))
    print(f"wrote {a.out}: {len(rows)} scope lines, {pages} selection pages")
    if a.pdf:
        sys.path.insert(0, HERE)
        from build_ffe_schedule import build
        build(a.out, a.pdf)


if __name__ == "__main__":
    main()
