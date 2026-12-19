"""The final question set is frozen: any edit must go through build_final.py and a new manifest."""
import hashlib
import json
from pathlib import Path

import yaml

HERE = Path("bench/questions")


def test_final_set_matches_manifest():
    qs = yaml.safe_load((HERE / "final_v1.yaml").read_text())["questions"]
    man = json.loads((HERE / "final_v1.manifest.json").read_text())
    got = {q["id"]: hashlib.sha256(json.dumps(q, sort_keys=True, ensure_ascii=False).encode()).hexdigest() for q in qs}
    assert got == man["questions"]
    set_hash = hashlib.sha256("".join(f"{k}:{v}\n" for k, v in sorted(got.items())).encode()).hexdigest()
    assert set_hash == man["set_sha256"]


def test_final_set_has_a_core_split():
    qs = yaml.safe_load((HERE / "final_v1.yaml").read_text())["questions"]
    assert 25 <= sum(q["split"] == "core" for q in qs) <= 35
