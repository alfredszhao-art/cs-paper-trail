"""Match proceedings DOIs without replacing the paper supplied by the contributor."""
import csv
import html
import io
import json
import re
import unicodedata
from collections import defaultdict
from urllib.parse import unquote, urlsplit

from .catalog import ROOT
from .validate import require

STREAMS = {"NeurIPS": "nips", "ACM MM": "mm", "USENIX Security": "uss",
           "Findings of EMNLP": "emnlp", "LREC-COLING": "lrec"}
DBLP = "https://sparql.dblp.org/sparql"


def doi(value):
    value = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", value.strip().lower())
    return value if re.fullmatch(r"10\.\d{4,9}/[a-z0-9._();:/+-]+", value) else ""


def direct(url):
    parts = urlsplit(url)
    if parts.hostname in {"doi.org", "dx.doi.org"}:
        return doi(unquote(parts.path[1:]))
    return ""


def key(title):
    return "".join(c for c in unicodedata.normalize("NFKC", html.unescape(title)).casefold() if c.isalnum())


def stream(venue):
    return STREAMS.get(venue, venue.split()[0].lower())


def work(r):
    return r["venue"], r["year"], key(r["title"])


def query(streams, year):
    assert all(re.fullmatch(r"[a-z]+", s) for s in streams)
    values = " ".join(f"<https://dblp.org/streams/conf/{s}>" for s in sorted(streams))
    return f"""PREFIX d: <https://dblp.org/rdf/schema#>
SELECT ?stream ?year ?book ?title ?p ?doi WHERE {{
  VALUES ?stream {{ {values} }}
  ?p d:publishedInStream ?stream ; d:yearOfPublication ?year ; d:title ?title ;
     d:publishedInBook ?book ; d:doi ?doi .
  FILTER(?year >= "{int(year)}"^^<http://www.w3.org/2001/XMLSchema#gYear>)
}}"""


def match(rows, files):
    wanted = defaultdict(list)
    for r in rows:
        wanted[stream(r["venue"]), key(r["title"])].append(r)
    matches = defaultdict(dict)
    for contents in files:
        reader = csv.DictReader(io.StringIO(contents))
        require(reader.fieldnames == ["stream", "year", "book", "title", "p", "doi"], "DBLP 表头变化")
        for item in reader:
            code = item["stream"].split("/")[-1]
            book = item["book"]
            if re.search(r"workshop|^(?:cvprw|iccvw|wacvw)\b|@|companion", book, re.I):
                continue
            number = direct(item["doi"])
            if not number or number.startswith(("10.48550/", "10.5281/")):
                continue
            for r in wanted.get((code, key(item["title"])), []):
                if ("Findings" in book) != ("Findings" in r["venue"]):
                    continue
                # ECCV 2024 proceedings appeared in 2025. Require the edition in the DBLP key.
                if int(item["year"]) != r["year"] and not (
                    code == "eccv" and int(item["year"]) == r["year"] + 1
                    and item["p"].endswith(str(r["year"])[-2:])):
                    continue
                if not item["p"].startswith("https://dblp.org/rec/"):
                    continue
                matches[r["id"]][number] = dict(doi=number, source=item["p"], venue=r["venue"],
                                                 year=r["year"], title=item["title"])
    return {ident: next(iter(values.values())) for ident, values in matches.items() if len(values) == 1}


def assign(rows, extra=None):
    records = {**(extra or {}), **json.loads((ROOT / "bibliography/dois.json").read_text())}
    for r in rows:
        number = direct(r["paper"])
        ref = r["paper"]
        info = records.get(r["id"])
        if not number and info and work(info) == work(r):
            ref = info["source"]
            require(ref.startswith(("https://dblp.org/rec/", "https://aclanthology.org/",
                                    "https://www.ijcai.org/proceedings/", "https://api.crossref.org/works/",
                                    "https://proceedings.neurips.cc/paper_files/")),
                    "DOI 书目来源无效")
            number = doi(info["doi"])
            require(number, "DOI 格式错误")
        if number and not number.startswith(("10.48550/", "10.5281/")):
            r.update(doi=number, doi_source=ref)


def neurips_record(row, get):
    """Some NeurIPS volumes list individual publication DOIs only at the publisher."""
    source = row["paper"]
    if row["venue"] != "NeurIPS" or row["year"] < 2022 or not re.fullmatch(
        rf"https://proceedings\.neurips\.cc/paper_files/paper/{row['year']}/hash/[a-f0-9]{{32}}-Abstract[-\w]*\.html",
        source
    ):
        return None
    document = get(source)
    titles = re.findall(r'<meta name="citation_title" content="([^"]+)"', document)
    numbers = re.findall(r'<meta name="citation_doi" content="([^"]+)"', document)
    if len(titles) != 1 or len(numbers) != 1 or key(titles[0]) != key(row["title"]):
        return None
    number = doi(numbers[0])
    if number.startswith("10.52202/"):
        return dict(doi=number, source=source, title=row["title"], venue=row["venue"], year=row["year"])
    return None
