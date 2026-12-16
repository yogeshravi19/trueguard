import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

base = r"E:\trueguard\TRUEGUARD_Citation_Verification"
ext = json.load(open(base + r"\extracted_citations.json", encoding="utf-8"))
sch = json.load(open(base + r"\scholar_results.json", encoding="utf-8"))
ext_by_key = {r["key"]: r for r in ext}

def fetch_url(url, timeout=12):
    req = urllib.request.Request(url, headers={"User-Agent": "TRUEGUARD-CitationVerifier/1.0 (mailto:yogeshravim@gmail.com)"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="ignore")

def query_crossref(title):
    q = urllib.parse.quote(title)
    url = f"https://api.crossref.org/works?query.title={q}&rows=3"
    data = json.loads(fetch_url(url))
    items = data.get("message", {}).get("items", [])
    tn = re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()
    tw = set(w for w in tn.split() if len(w) > 2)
    for it in items:
        ct = (it.get("title") or [""])[0]
        cn = re.sub(r"[^a-z0-9]+", " ", ct.lower()).strip()
        cw = set(w for w in cn.split() if len(w) > 2)
        if not tw:
            continue
        overlap = len(tw & cw) / len(tw)
        if overlap >= 0.80:
            authors = []
            for a in it.get("author", []):
                g, f = a.get("given", ""), a.get("family", "")
                authors.append(f"{f}, {g}".strip(", "))
            yr = ""
            for dk in ("published-print", "published-online", "issued", "created"):
                parts = it.get(dk, {}).get("date-parts", [[]])[0]
                if parts and parts[0]:
                    yr = str(parts[0])
                    break
            venue = (it.get("container-title") or [""])[0]
            return {
                "source": "CrossRef",
                "title": ct,
                "authors": authors,
                "year": yr,
                "venue": venue,
                "doi": it.get("DOI", ""),
                "url": f"https://doi.org/{it['DOI']}" if it.get("DOI") else it.get("URL", ""),
                "volume": it.get("volume", ""),
                "issue": it.get("issue", ""),
                "page": it.get("page", ""),
            }
    return None

def query_arxiv(arxiv_id):
    url = f"http://export.arxiv.org/api/query?id_list={arxiv_id}"
    xml_txt = fetch_url(url)
    root = ET.fromstring(xml_txt)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    entry = root.find("a:entry", ns)
    if entry is None:
        return None
    title = " ".join((entry.findtext("a:title", "", ns) or "").split())
    authors = [a.findtext("a:name", "", ns) for a in entry.findall("a:author", ns)]
    published = (entry.findtext("a:published", "", ns) or "")[:4]
    return {
        "source": "arXiv",
        "title": title,
        "authors": authors,
        "year": published,
        "venue": f"arXiv preprint arXiv:{arxiv_id}",
        "doi": f"10.48550/arXiv.{arxiv_id}",
        "url": f"https://arxiv.org/abs/{arxiv_id}",
    }

verified = []
for s in sch:
    k = s["key"]
    orig = ext_by_key[k]
    title = s["matched_title"] or orig["title"]
    pub_url = s.get("publisher_url", "")

    # Extract arXiv ID if present in bibtex or publisher URL or original bib
    arxiv_m = re.search(r"arXiv[:/](\d{4}\.\d{4,5})", s.get("bibtex_raw", "") + " " + pub_url + " " + orig["fields"].get("journal", ""), re.I)
    arxiv_id = arxiv_m.group(1) if arxiv_m else None

    cr = None
    ax = None
    try:
        cr = query_crossref(title)
    except Exception as e:
        cr = {"error": str(e)}
    if arxiv_id:
        try:
            ax = query_arxiv(arxiv_id)
        except Exception as e:
            ax = {"error": str(e)}

    rec = {
        "index": s["index"],
        "key": k,
        "original_bib": orig["fields"],
        "scholar": s,
        "crossref": cr,
        "arxiv": ax,
        "contexts": orig["contexts"],
    }
    verified.append(rec)
    cr_doi = cr.get("doi", "") if isinstance(cr, dict) else ""
    ax_id = arxiv_id or ""
    print(f"{s['index']:02d}. [{k:22s}] CR_DOI={cr_doi:28s} | arXiv={ax_id:12s} | pub={pub_url[:45]}")
    time.sleep(0.15)

open(base + r"\cross_checked_all.json", "w", encoding="utf-8").write(json.dumps(verified, indent=2, ensure_ascii=False))
print("Saved cross_checked_all.json for", len(verified), "references")
