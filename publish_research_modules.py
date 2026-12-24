"""Install the reviewed public research modules into generated Pages output."""
from html import escape
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

SITE = Path("site")
BASE = "/crsis47-public-site/"
REGISTRY = Path("collections/registry.json")

def registered_collection(collection_id):
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    matches = [entry for entry in registry["collections"] if entry["id"] == collection_id]
    if len(matches) != 1:
        raise ValueError(f"Missing or duplicate registered collection: {collection_id}")
    return matches[0]

OLD_BACK_LINK = "../approved-website/index.html#research"
def lab_intro(labs):
    cards = []
    for lab in labs:
        title = escape(lab["title"])
        description = escape(lab["description"])
        url = escape(lab["launch_url"], quote=True)
        cards.append(
            f'<li><h4>{title}</h4><p>{description}</p>'
            f'<p><a class="button" href="{url}" aria-label="Launch {title} in TIMEPIECE">'
            'Launch TIMEPIECE</a></p></li>'
        )
    return (
        '<div class="research-lab-intro">'
        '<img src="' + BASE + 'shield.png" alt="CRSIS-47 Evidence Chamber shield" width="72" '
        'style="display:block;height:auto;margin:1rem 0">'
        '<h3>CRSIS-47 TIMEPIECE</h3>'
        '<p>Choose an exercise. Read the evidence, decide what to do, and explain why.</p>'
        + ('<ul>' + ''.join(cards) + '</ul>' if cards else '<p>No public exercises are available yet.</p>')
        + '</div>'
    )


def public_labs():
    catalog_path = Path(registered_collection("timepiece")["manifest"])
    entries = json.loads(catalog_path.read_text(encoding="utf-8"))
    if not isinstance(entries, list):
        raise ValueError("Lab catalog must be a list")
    seen = set()
    labs = []
    for entry in entries:
        slug = entry.get("slug", "")
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or slug in seen:
            raise ValueError(f"Invalid or duplicate lab slug: {slug!r}")
        seen.add(slug)
        if entry.get("status") not in ("draft", "published"):
            raise ValueError(f"{slug}: expected draft or published status")
        if entry["status"] == "draft":
            continue
        for field in ("title", "description"):
            if not isinstance(entry.get(field), str) or not entry[field].strip():
                raise ValueError(f"{slug}: missing {field}")
        local_path = f"labs/{slug}" if "hosted_url" not in entry else None
        if local_path:
            url = BASE + local_path + "/"
        else:
            url = entry["hosted_url"]
            target = urlsplit(url)
            if target.scheme != "https" or not target.hostname or target.username is not None:
                raise ValueError(f"{slug}: hosted lab must have an HTTPS launch URL")
        labs.append(dict(entry, launch_url=url, local_path=local_path))
    return labs


SOURCE_HUB = (
    '<details id="source-hub-resource"><summary>Source Hub</summary>'
    '<p><a href="' + BASE + "source-hub" + '/">'
    'Open the Source Hub →</a></p></details>'
)


def insert_after(html, pattern, addition, page):
    updated, matches = re.subn(pattern, lambda match: match[0] + addition, html)
    if matches != 1:
        raise ValueError(f"{page}: expected one research anchor, found {matches}")
    return updated


def write_page(path, html, hashes):
    destination = SITE / path
    destination.parent.mkdir(parents=True, exist_ok=True)
    data = html.encode("utf-8")
    destination.write_bytes(data)
    hashes[path] = hashlib.sha256(data).hexdigest()



def install_public_source_records(html):
    manifest = Path("source-hub-api/reviewed-literature.json")
    articles = json.loads(manifest.read_text(encoding="utf-8"))
    records = []
    for article in articles:
        url = urlsplit(article["url"])
        if url.scheme != "https" or not url.hostname or url.username is not None:
            raise ValueError("Literature links must use public HTTPS URLs")
        access = {
            "open_access": "Open access",
            "subscription": "Subscription required",
            "unknown": "Access may vary",
        }[article["access"]]
        description = " · ".join(filter(None, [
            ", ".join(article["authors"]), article["publisher"], article["doi"], article.get("topic"),
        ]))
        records.append({
            "title": article["title"],
            "type": article.get("type", "Journal article"),
            "url": article["url"],
            "description": description,
            "status": access,
            "publication_date": article["publication_date"],
            "lenses": article.get("lenses", []),
        })
    evidence_manifest = Path("source-hub-api/reviewed-government-evidence.json")
    evidence = json.loads(evidence_manifest.read_text(encoding="utf-8"))
    fields = {"title", "url", "description", "status", "publication_date", "lenses"}
    for entry in evidence:
        if set(entry) != fields:
            raise ValueError("Unexpected government evidence fields")
        url = urlsplit(entry["url"])
        if (url.scheme != "https" or not url.hostname or not (url.hostname.endswith(".gov") or url.hostname.endswith(".gouv.fr") or url.hostname in {"cada.fr", "www.cada.fr"})
            or url.username is not None):
            raise ValueError("Government evidence links must use official HTTPS government URLs")
        records.append(dict(entry, type="Primary evidence"))

    # Explicitly approved public case-study bibliography; the intake worker never publishes.
    # One canonical URL per record; shared citations acquire additional case labels.
    case_manifest = Path("source-hub-api/reviewed-case-study-sources.json")
    citations = json.loads(case_manifest.read_text(encoding="utf-8"))
    allowed = {"case_id", "source_id", "title", "url", "description", "publication_date",
               "lenses", "type", "visibility", "publication_status", "status"}
    # New catalog cases cannot be released without a registered public bibliography.
    # Legacy cases 002–004 are explicit reconciliation exceptions, not accepted complete.
    catalog = json.loads(Path("uniform/catalog.json").read_text(encoding="utf-8"))
    indexed_cases = {entry["case_id"] for entry in citations}
    indexed_cases.update(re.findall(r"Case Study ([0-9]{3})", " ".join(entry["description"] for entry in evidence)))
    missing = {entry["id"] for entry in catalog["cases"]} - indexed_cases - {"002", "003", "004"}
    if missing:
        raise ValueError(f"Case-study source registration missing: {sorted(missing)}")
    seen_ids = set()
    by_url = {record["url"].rstrip("/"): record for record in records}
    for citation in citations:
        if set(citation) != allowed or citation["visibility"] != "public" or citation["publication_status"] != "approved":
            raise ValueError("Unapproved or unexpected case-study source fields")
        if not re.fullmatch(r"[0-9]{3}", citation["case_id"]) or not re.fullmatch(r"[A-Z0-9-]{1,80}", citation["source_id"]):
            raise ValueError("Invalid case-study reference identity")
        if citation["source_id"] in seen_ids:
            raise ValueError("Duplicate case-study source ID")
        seen_ids.add(citation["source_id"])
        url = urlsplit(citation["url"])
        if (url.scheme != "https" or not url.hostname or url.username is not None or url.password is not None
                or url.hostname in {"localhost", "chatgpt.com", "www.chatgpt.com", "github.com", "raw.githubusercontent.com"}
                or url.hostname.endswith((".local", ".internal"))):
            raise ValueError("Case-study source must use public publisher HTTPS URL")
        if citation["type"] not in {"Primary evidence", "Article", "Journal article", "Book", "Preprint"}:
            raise ValueError("Invalid citation type")
        if not set(citation["lenses"]) <= {"People", "Governance", "Data", "Technology"}:
            raise ValueError("Invalid citation lenses")
        label = f"Case Study {citation['case_id']} · {citation['source_id']}"
        key = citation["url"].rstrip("/")
        if key in by_url:
            previous = by_url[key]
            previous["description"] += " · " + label
            previous["lenses"] = sorted(set(previous["lenses"]) | set(citation["lenses"]))
        else:
            record = {k: citation[k] for k in ("title", "url", "status", "publication_date", "lenses", "type")}
            record["description"] = label + " · " + citation["description"]
            records.append(record)
            by_url[key] = record

    marker = "const records=["
    if html.count(marker) != 1:
        raise ValueError("Expected one Source Hub fallback record list")
    # Escape markup delimiters before embedding JSON in the script.
    entries = ",\n".join(json.dumps(record).replace("<", "\\u003c") for record in records)
    return html.replace(marker, marker + ("\n" + entries + "," if entries else ""))

def main():
    uniform_path = SITE / "uniform-manifest.json"
    deployment_path = SITE / "deployment-manifest.json"
    uniform = json.loads(uniform_path.read_text(encoding="utf-8"))
    deployment = json.loads(deployment_path.read_text(encoding="utf-8"))
    hashes = {}
    # Publish registry metadata for on-demand readers; preserve existing site layout.
    registry_path = "collections/registry.json"
    write_page(registry_path, REGISTRY.read_text(encoding="utf-8"), hashes)
    # Validate the approved routes before publishing research modules.
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    by_id = {item["id"]: item for item in registry["collections"]}
    for cid, expected in (("glossary", "/glossary.html"), ("research", "/research/"), ("source-hub", "/source-hub/")):
        if cid not in by_id or by_id[cid]["route"] != expected:
            raise ValueError(f"{cid}: approved route does not match registry")
    labs = public_labs()
    intro = lab_intro(labs)
    local_modules = ["source-hub", *(lab["local_path"] for lab in labs if lab["local_path"])]
    for module in local_modules:
        path = module + "/index.html"
        html = Path(path).read_text(encoding="utf-8")
        if html.count(OLD_BACK_LINK) > 1:
            raise ValueError(f"{path}: duplicate research return link")
        return_path = "research/#division-detail-03" if module.startswith("labs/") else "research/"
        html = html.replace(OLD_BACK_LINK, BASE + return_path)
        if module == "source-hub":
            html = install_public_source_records(html)
            collection = "source-hub/etsr-003/index.html"
            write_page(collection, Path(collection).read_text(encoding="utf-8"), hashes)
            html = insert_after(html, r"<main>", '<p><a href="etsr-003/">ETSR-003 technical sources</a></p>', path)
        write_page(path, html, hashes)

    workspace = "research/dr-sankey/index.html"
    write_page(workspace, Path(workspace).read_text(encoding="utf-8"), hashes)
    sankey_card = (
        '<article class="research-lab-intro">'
        '<h3>CRSIS-47 Research Program Sankey</h3>'
        '<p><strong>Original package by Cory Coleman.</strong> Shared with permission.</p>'
        '<p>Explore how the CRSIS-47 research question connects to progressive evidence, assessment, and review.</p>'
        '<p><a class="button" href="' + BASE + 'research/dr-sankey/">Open Dr. Sankey Workspace</a></p>'
        '</article>'
    )

    investigation = "research/computer-security-sankey/index.html"
    write_page(investigation, Path(investigation).read_text(encoding="utf-8"), hashes)
    investigation_card = (
        '<article class="research-lab-intro">'
        '<h3>CRSIS‑47 Computer-Security Sankey</h3>'
        '<p><strong>Original Doctoral Sankey and RTM package by Cory Coleman.</strong> Shared with permission.</p>'
        '<p>Computer-security adaptation by CRSIS‑47 | The Evidence Chamber.</p>'
        '<p>Follow a fictional incident from first signal through evidence verification and response.</p>'
        '<p><a class="button" href="' + BASE + 'research/computer-security-sankey/">Open the Computer-Security Sankey</a></p>'
        '</article>'
    )

    for page in ("index.html", "research/index.html"):
        html = (SITE / page).read_text(encoding="utf-8")
        html = insert_after(
            html, r'<details id="division-detail-04">\s*<summary>[^<]*</summary>\s*<p>[^<]*</p>',
            sankey_card, page,
        )
        html = insert_after(
            html, r'<details id="division-detail-02">\s*<summary>[^<]*</summary>\s*<p>[^<]*</p>',
            investigation_card, page,
        )
        html, matches = re.subn(
            r'(<details id="division-detail-03">\s*<summary>[^<]*</summary>)[\s\S]*?</details>',
            lambda match: match[1] + intro + '</details>',
            html,
        )
        if matches != 1:
            raise ValueError(f"{page}: expected one Division 03, found {matches}")
        html = insert_after(
            html, r'<details id="division-detail-04">(?:(?!</details>)[\s\S])*</details>',
            SOURCE_HUB, page,
        )
        write_page(page, html, hashes)

    uniform["files"].update(hashes)
    deployment["uniform_website"] = uniform
    deployment["files"].update(hashes)
    for path, manifest in ((uniform_path, uniform), (deployment_path, deployment)):
        path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("PASS: Source Hub and TIMEPIECE links installed and recorded in release manifests")


if __name__ == "__main__":
    main()
