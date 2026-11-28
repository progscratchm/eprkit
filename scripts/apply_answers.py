#!/usr/bin/env python3
"""Apply a brand's onboarding answers (saved from eprkit.com/intake) to their client folder.

    python3 scripts/apply_answers.py <latest.json> clients/<brand> [--dry-run]

Download latest.json from R2: eprkit-intake > clients/<slug>/answers/latest.json.

What it changes:
  client.json            pickup_state, wholesale_tags, include_refunded_if_fulfilled, intake (revenue, CAA, contact)
  input/packaging.csv    weights the brand measured, matched to rows by component or library item name.
                         The old file is kept as packaging.before-answers.csv.
  input/bundles.csv      sets the brand listed as "SKU: 1 x A, 2 x B", if bundles.csv doesn't exist yet
What it prints:
  every change it made, and a to-do list of answers a person has to turn into packaging rows
  (shipping boxes, case packs, inserts, discontinued products, compostable items, unmatched weights).
"""
import argparse, csv, json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_reports import ROOT, num, read_csv  # noqa: E402


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower().replace("×", "x")).strip()


def parse_bundles(text):
    """'SET-A: 1 x SKU1, 2 x SKU2, in a gift box' → [(SET-A, SKU1, 1), (SET-A, SKU2, 2)]."""
    rows, skipped = [], []
    for line in (text or "").splitlines():
        if ":" not in line:
            if line.strip():
                skipped.append(line.strip())
            continue
        head, rest = line.split(":", 1)
        found = re.findall(r"(\d+)\s*[x×]\s*([A-Za-z0-9][A-Za-z0-9._/-]*)", rest)
        if not found:
            skipped.append(line.strip()); continue
        rows += [(head.strip(), sku, int(q)) for q, sku in found]
    return rows, skipped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("answers"); ap.add_argument("client"); ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    doc = json.load(open(a.answers))
    ans = doc.get("answers", doc)
    saved = (doc.get("saved") or "")[:10]
    changes, todo = [], []

    # client.json
    cpath = os.path.join(a.client, "client.json")
    cfg = json.load(open(cpath)) if os.path.exists(cpath) else {}
    if ans.get("pickup") == "yes" and ans.get("pickup_state"):
        cfg["pickup_state"] = ans["pickup_state"]; changes.append(f"pickup orders count in {ans['pickup_state']}")
    elif ans.get("pickup") == "yes":
        todo.append("They offer local pickup but didn't say which state")
    if ans.get("wholesale") == "tagged" and ans.get("wholesale_tag"):
        cfg["wholesale_tags"] = [t.strip().lower() for t in ans["wholesale_tag"].split(",") if t.strip()]
        changes.append(f"wholesale tag(s): {', '.join(cfg['wholesale_tags'])}")
    elif ans.get("wholesale") == "separate":
        todo.append("Wholesale orders are in the export but not tagged: ask how to tell them apart (customer, price, quantity)")
    elif ans.get("wholesale") == "elsewhere":
        todo.append("Wholesale is in another system: ask for that export (run it through import_sales.py --kind retail)")
    if ans.get("refunds_keep") in ("yes", "no", "mixed"):
        cfg["include_refunded_if_fulfilled"] = ans["refunds_keep"] != "no"
        changes.append("refunded orders that shipped: " + ("counted" if ans["refunds_keep"] != "no" else "left out (returned)"))
        if ans["refunds_keep"] == "mixed":
            todo.append("Refunds after shipping: 'it depends'. We count them (product usually still shipped); say so in the methodology")
    cfg["intake"] = {k: ans.get(k, "") for k in ("channels", "packer", "packer_name", "revenue", "caa_registered",
                                                   "contact_name", "contact_email")}
    cfg["intake"]["saved"] = saved

    # weights → packaging.csv
    ppath = os.path.join(a.client, "input", "packaging.csv")
    lib = {r["id"]: r for r in read_csv(os.path.join(ROOT, "data", "packaging-library.csv"))}
    weights = ans.get("weights") or []
    if weights and os.path.exists(ppath):
        rows = read_csv(ppath)
        cols = list(rows[0].keys()) if rows else []
        for w in weights:
            per = round(float(w["grams"]) / max(1, int(w.get("count") or 1)), 2)
            key, hit = norm(w["item"]), 0
            for r in rows:
                base = lib.get((r.get("library_id") or "").strip(), {})
                name = r.get("component") or base.get("name", "")
                if norm(name) != key:
                    continue
                old = num(r.get("weight_g") or base.get("weight_g"))
                r["weight_g"] = f"{per:g}"
                r["weight_source"] = f"brand weighed {w.get('count', 1)}: {w['grams']:g} g total ({saved or 'intake form'})"
                bw, bp = num(base.get("weight_g")), num(base.get("ca_plastic_weight_g"))
                if not r.get("plastic_weight_g") and bw and bp:
                    if bp >= 0.99 * bw:                      # all-plastic item: plastic weight follows the new weight
                        r["plastic_weight_g"] = f"{per:g}"
                    elif bp > per:
                        todo.append(f"{name}: library plastic part ({bp:g} g) is heavier than the weighed item ({per:g} g). Check it")
                hit += 1
                if hit == 1:
                    changes.append(f"weight: {name} {old:g} g -> {per:g} g ({(per - old) / old:+.0%})" if old else
                                   f"weight: {name} -> {per:g} g")
            if hit > 1:
                changes.append(f"  (applied to {hit} packaging rows)")
            if not hit:
                todo.append(f"Weight not matched to a packaging row: '{w['item']}' = {per:g} g each. "
                            "Put it on the right rows by hand (weight_g, weight_source)")
        if not a.dry_run:
            shutil.copy(ppath, os.path.join(a.client, "input", "packaging.before-answers.csv"))
            with open(ppath, "w", newline="") as f:
                wr = csv.DictWriter(f, fieldnames=cols); wr.writeheader(); wr.writerows(rows)
    elif weights:
        todo.append(f"{len(weights)} weights saved, but there's no packaging.csv yet. Run this again after the prefill")

    # bundles
    brows, bskip = parse_bundles(ans.get("bundles"))
    bpath = os.path.join(a.client, "input", "bundles.csv")
    if brows:
        if os.path.exists(bpath):
            todo.append(f"bundles.csv exists: compare it with their {len({r[0] for r in brows})} sets from the form")
        elif not a.dry_run:
            os.makedirs(os.path.dirname(bpath), exist_ok=True)
            with open(bpath, "w", newline="") as f:
                wr = csv.writer(f); wr.writerow(["bundle_sku", "contains_sku", "qty"]); wr.writerows(brows)
        changes.append(f"bundles: {len({r[0] for r in brows})} sets, {len(brows)} lines")
    for line in bskip:
        todo.append(f"Bundle line we couldn't read: '{line}'")

    for field, what in (("shipping_boxes", "Shipping boxes: check the order-level rows match"),
                        ("case_box", "Case boxes for retailers: add or check _WHOLESALE rows (max_units = units per case)"),
                        ("inserts", "Free samples and extras: add them as unit or order rows"),
                        ("discontinued", "Discontinued products: add packaging rows for these SKUs"),
                        ("compostable_items", "Compostable items: mark compostable=Y only with a certification"),
                        ("notes", "Their notes")):
        if (ans.get(field) or "").strip():
            todo.append(f"{what}:\n      " + ans[field].strip().replace("\n", "\n      "))
    if ans.get("packer") in ("3pl", "both"):
        todo.append(f"A 3PL packs orders ({ans.get('packer_name') or 'name not given'}): ask the 3PL for its box and fill specs")
    if ans.get("caa_registered") in ("no", "unsure"):
        todo.append("Not registered with Circular Action Alliance (or not sure): include registration in the next steps")

    if not a.dry_run:
        with open(cpath, "w") as f:
            json.dump(cfg, f, indent=1)
    print(f"{'Would change' if a.dry_run else 'Changed'} ({len(changes)}):", *[f"  - {c}" for c in changes], sep="\n")
    print(f"\nTo do by hand ({len(todo)}):", *[f"  - {t}" for t in todo], sep="\n")


if __name__ == "__main__":
    main()
