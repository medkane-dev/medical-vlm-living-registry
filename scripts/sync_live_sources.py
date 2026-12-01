"""
Weekly live metadata harvester for the Medical VLM Living Registry.
Queries OpenAlex, arXiv, and openFDA 510(k) public APIs and stores a timestamped
snapshot in data/live_feed.json.
"""
import json, os, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))

def fetch_openalex():
    q = urllib.parse.quote("multimodal vision language model medical imaging")
    url = f"https://api.openalex.org/works?search={q}&per-page=10&sort=publication_date:desc"
    data = fetch_json(url)
    items = []
    for w in data.get("results", []):
        items.append({
            "id": w.get("id"),
            "title": w.get("display_name"),
            "publication_year": w.get("publication_year"),
            "publication_date": w.get("publication_date"),
            "cited_by_count": w.get("cited_by_count", 0),
            "doi": w.get("doi"),
        })
    return {"total_matching_works": data.get("meta", {}).get("count", 0), "latest": items}

def fetch_arxiv():
    q = urllib.parse.quote('all:"medical imaging" AND (all:"vision-language" OR all:"multimodal RAG")')
    url = f"https://export.arxiv.org/api/query?search_query={q}&start=0&max_results=8&sortBy=submittedDate&sortOrder=descending"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as resp:
        xml_text = resp.read().decode("utf-8")
    ns = {"a": "http://www.w3.org/2005/Atom"}
    root = ET.fromstring(xml_text)
    entries = []
    for e in root.findall("a:entry", ns):
        entries.append({
            "id": (e.findtext("a:id", "", ns) or "").strip(),
            "title": " ".join((e.findtext("a:title", "", ns) or "").split()),
            "published": (e.findtext("a:published", "", ns) or "")[:10],
        })
    return {"latest_preprints": entries}

def fetch_openfda_radiology_ai():
    url = 'https://api.fda.gov/device/510k.json?search=advisory_committee_description:"Radiology"+AND+device_name:("AI"+OR+"Artificial+Intelligence"+OR+"Machine+Learning")&limit=5&sort=decision_date:desc'
    data = fetch_json(url)
    recs = []
    for r in data.get("results", []):
        recs.append({
            "k_number": r.get("k_number"),
            "device_name": r.get("device_name"),
            "applicant": r.get("applicant"),
            "decision_date": r.get("decision_date"),
        })
    return {"total_matching_510k": data.get("meta", {}).get("results", {}).get("total", 0), "latest": recs}

def main():
    snapshot = {
        "synced_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sources": {},
    }
    for key, fn in [("openalex", fetch_openalex), ("arxiv", fetch_arxiv), ("openfda_510k", fetch_openfda_radiology_ai)]:
        try:
            snapshot["sources"][key] = {"status": "ok", **fn()}
        except Exception as exc:
            snapshot["sources"][key] = {"status": "error", "error": str(exc)[:180]}
    out = os.path.join(ROOT, "data", "live_feed.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(snapshot, f, indent=2)
    print(f"Live feed synced -> {out}")
    for k, v in snapshot["sources"].items():
        print(f"  {k}: {v['status']}")

if __name__ == "__main__":
    main()
