"""Journal-level metrics from OpenAlex for each paper's journal (via DOI) -> data_online/openalex_journals.csv"""
import csv, json, os, sys, time, urllib.request, urllib.parse
base = sys.argv[1]; raw = os.path.join(base, "data_online", "openalex_raw")
H = {"User-Agent": "g2p-review-metadata/1.0"}
def get(url, fn):
    p = os.path.join(raw, fn)
    if not os.path.exists(p):
        open(p, "wb").write(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60).read()); time.sleep(0.2)
    return json.load(open(p, encoding="utf-8"))
cr = list(csv.DictReader(open(os.path.join(base, "data_online", "crossref_metadata.csv"), encoding="utf-8")))
fix = {"P063": "10.1186/1297-9686-43-7", "P155": "10.1186/s12711-014-0075-3"}
out = []; srcs = {}
for c in cr:
    doi = fix.get(c["id"], c["doi"])
    rec = {"id": c["id"], "doi": doi}
    try:
        w = get("https://api.openalex.org/works/doi:" + urllib.parse.quote(doi), c["id"] + "_work.json")
        src = ((w.get("primary_location") or {}).get("source") or {})
        rec.update(oa_journal=src.get("display_name", ""), oa_source_id=(src.get("id") or "").split("/")[-1],
                   oa_year=w.get("publication_year"), oa_is_oa=(w.get("open_access") or {}).get("is_oa"),
                   oa_cited_by=w.get("cited_by_count"), oa_type=w.get("type"),
                   oa_country_first=";".join(sorted({ct for a in (w.get("authorships") or [])[:1] for ct in a.get("countries", [])})))
        sid = rec["oa_source_id"]
        if sid and sid not in srcs:
            s = get("https://api.openalex.org/sources/" + sid, "src_" + sid + ".json")
            st = s.get("summary_stats") or {}
            srcs[sid] = dict(src_2yr_mean_citedness=st.get("2yr_mean_citedness"), src_h_index=st.get("h_index"), src_publisher=s.get("host_organization_name"))
        rec.update(srcs.get(sid, {}))
    except Exception as e:
        rec["error"] = str(e)[:100]
    out.append(rec)
keys = list(dict.fromkeys(k for o in out for k in o))
with open(os.path.join(base, "data_online", "openalex_metadata.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(out)
print(len(out), "works;", len(srcs), "journals;", sum("error" in o for o in out), "errors")
