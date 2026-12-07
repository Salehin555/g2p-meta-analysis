"""Fetch Crossref metadata for every DOI in PAPER_INDEX.csv -> data_online/crossref_metadata.csv"""
import csv, json, os, sys, time, urllib.request, urllib.parse
base = sys.argv[1]
rows = list(csv.DictReader(open(os.path.join(base, "PAPER_INDEX.csv"), encoding="utf-8-sig")))
rawdir = os.path.join(base, "data_online", "crossref_raw")
out = []
for r in rows:
    doi = r["doi"].strip().rstrip(".")
    rec = {"id": r["id"], "doi": doi}
    if doi:
        fn = os.path.join(rawdir, r["id"] + ".json")
        try:
            if not os.path.exists(fn):
                url = "https://api.crossref.org/works/" + urllib.parse.quote(doi)
                req = urllib.request.Request(url, headers={"User-Agent": "g2p-review-metadata/1.0"})
                data = urllib.request.urlopen(req, timeout=30).read()
                open(fn, "wb").write(data); time.sleep(0.3)
            m = json.load(open(fn, encoding="utf-8"))["message"]
            dp = (m.get("published-print") or m.get("published-online") or m.get("issued") or {}).get("date-parts", [[None]])[0]
            rec.update(cr_title=(m.get("title") or [""])[0], journal=(m.get("container-title") or [""])[0],
                       issn=";".join(m.get("ISSN", [])), year=dp[0] if dp else None, publisher=m.get("publisher", ""),
                       n_authors=len(m.get("author", [])),
                       first_author=(m.get("author") or [{}])[0].get("family", ""),
                       cited_by=m.get("is-referenced-by-count"),
                       license=";".join(sorted({l.get("URL", "") for l in m.get("license", [])})),
                       type=m.get("type", ""))
        except Exception as e:
            rec["error"] = str(e)[:120]
    out.append(rec)
keys = sorted({k for o in out for k in o}, key=lambda k: ["id","doi","first_author","year","journal","issn","publisher","cr_title","type","n_authors","cited_by","license","error"].index(k) if k in ["id","doi","first_author","year","journal","issn","publisher","cr_title","type","n_authors","cited_by","license","error"] else 99)
with open(os.path.join(base, "data_online", "crossref_metadata.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(out)
print(len(out), "records;", sum(1 for o in out if "error" in o), "errors;", sum(1 for o in out if not o["doi"]), "no DOI")
