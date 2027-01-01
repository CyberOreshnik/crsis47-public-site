"""Regression check: public bibliography, preserved legacy listings and future-release gate."""
import importlib.util
import json
from pathlib import Path
import re
import shutil
import tempfile
import os
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("publish", ROOT / "publish_research_modules.py")
publish = importlib.util.module_from_spec(spec)
spec.loader.exec_module(publish)
with tempfile.TemporaryDirectory() as tmp:
    os.chdir(tmp)
    for p in ("source-hub-api/reviewed-literature.json", "source-hub-api/reviewed-government-evidence.json",
              "source-hub-api/reviewed-case-study-sources.json", "uniform/catalog.json"):
        dest = Path(p)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / p, dest)
    stub = "const records=["
    generated = publish.install_public_source_records(stub)
    for case in ("001", "005", "006", "007", "008", "009", "011"):
        assert "Case Study " + case in generated, case
    for sid in ("FUG-S01", "FUG-S02", "FUG-S03", *(f"CASE009-S{i:02}" for i in range(1, 29)), *(f"CASE011-S{i:02}" for i in range(1, 57))):
        assert generated.count(sid) == 1, sid
    assert generated.count("https://doi.org/10.1109/PROC.1975.9939") == 1
    for shared in ("https://docs.house.gov/meetings/IF/IF02/20240501/117242/HHRG-118-IF02-Wstate-WittyS-20240501-U5.pdf",
                   "https://csrc.nist.gov/pubs/sp/800/207/final", "https://csrc.nist.gov/pubs/sp/800/61/r3/final"):
        assert generated.count(shared) == 1, shared
    manifest = Path("source-hub-api/reviewed-case-study-sources.json")
    original = json.loads(manifest.read_text())
    manifest.write_text(json.dumps(original + [dict(original[0], source_id="PRIVATE-TEST", visibility="private")]))
    try:
        publish.install_public_source_records(stub)
    except ValueError:
        pass
    else:
        raise AssertionError("Private entry accepted")
    manifest.write_text(json.dumps(original))
    catalog = Path("uniform/catalog.json")
    c = json.loads(catalog.read_text())
    c["cases"].append({"id": "010"})
    catalog.write_text(json.dumps(c))
    try:
        publish.install_public_source_records(stub)
    except ValueError as e:
        assert "010" in str(e)
    else:
        raise AssertionError("Unregistered new case accepted")
print("PASS: public case bibliography inclusion, shared DOI deduplication, private-source rejection, new case gate")
