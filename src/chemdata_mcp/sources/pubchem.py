"""PubChem PUG REST: identifier fallback when the offline database misses.

Only used for identification (CID, formula, SMILES, CAS synonyms), never as a
source of thermophysical values: PubChem's experimental-property text fields are
free-form and unevaluated.
"""
from __future__ import annotations

import re
from functools import lru_cache
from typing import Any
from urllib.parse import quote

import logging

import httpx

logging.getLogger("httpx").setLevel(logging.WARNING)

BASE = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
CAS_RE = re.compile(r"^\d{2,7}-\d{2}-\d$")
_client = httpx.Client(timeout=15.0, headers={"User-Agent": "chemdata-mcp/0.1"})


@lru_cache(maxsize=1024)
def lookup(identifier: str) -> dict[str, Any] | None:
    # CHEMDATA_OFFLINE=1: no network at all (PubChem is the server's only outbound call), so a
    # local model + this server keeps every query on the machine. Unknown names then return None.
    import os
    if os.environ.get("CHEMDATA_OFFLINE") == "1":
        return None
    try:
        r = _client.get(f"{BASE}/compound/name/{quote(identifier)}/property/"
                        "MolecularFormula,MolecularWeight,IsomericSMILES,InChIKey,IUPACName/JSON")
        if r.status_code != 200:
            return None
        p = r.json()["PropertyTable"]["Properties"][0]
        cid = p["CID"]
        syn = _client.get(f"{BASE}/compound/cid/{cid}/synonyms/JSON")
        cas = None
        if syn.status_code == 200:
            for s in syn.json()["InformationList"]["Information"][0].get("Synonym", []):
                if CAS_RE.match(s):
                    cas = s
                    break
        return {
            "name": identifier, "iupac_name": p.get("IUPACName"), "CAS": cas, "CID": cid,
            "formula": p.get("MolecularFormula"), "smiles": p.get("IsomericSMILES") or p.get("SMILES"),
            "InChIKey": p.get("InChIKey"), "MW": float(p["MolecularWeight"]),
            "source": f"PubChem:CID {cid}",
            "citation": f"PubChem compound {cid}, https://pubchem.ncbi.nlm.nih.gov/compound/{cid}",
        }
    except (httpx.HTTPError, KeyError, IndexError, ValueError):
        return None
