from __future__ import annotations

import copy
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ALIASES = {
    "aes/gcm/nopadding": "aes-256-gcm",
    "aes-gcm": "aes-256-gcm",
    "aes-256-gcm": "aes-256-gcm",
    "des/ecb/pkcs5padding": "des-ecb",
    "des-ecb": "des-ecb",
    "des": "des",
    "hmacsha256": "hmac-sha256",
    "hmac-sha256": "hmac-sha256",
    "pbkdf2withhmacsha256": "pbkdf2-hmac-sha256",
    "pbkdf2-hmac-sha256": "pbkdf2-hmac-sha256",
    "pbkdf2_hmac": "pbkdf2-hmac-sha256",
    "sha256withecdsa": "sha256withecdsa",
    "sha-1": "sha-1",
    "sha1": "sha-1",
    "sha-256": "sha-256",
    "sha256": "sha-256",
    "sha-512": "sha-512",
    "sha512": "sha-512",
    "sha3-256": "sha3-256",
    "sha3_256": "sha3-256",
    "blake2b": "blake2b",
    "md5": "md5",
    "rc4": "rc4",
    "rsa": "rsa-2048",
    "rsa-2048": "rsa-2048",
    "rsa-1024": "rsa-1024",
    "ec": "ecdsa-p256",
    "ec-p256": "ecdsa-p256",
    "ecdsa-p256": "ecdsa-p256",
    "prime256v1": "ecdsa-p256",
    "ed25519": "ed25519",
    "chacha20-poly1305": "chacha20-poly1305",
    "tlsv1.3": "tlsv1.3",
    "tls 1.3": "tlsv1.3",
    "tlsv1.2": "tlsv1.2",
    "tls 1.2": "tlsv1.2",
    "tlsv1.1": "tlsv1.1",
    "tls 1.1": "tlsv1.1",
    "tlsv1.0": "tlsv1.0",
    "tls 1.0": "tlsv1.0",
    "ml-kem-768": "ml-kem-768",
    "ml-kem-1024": "ml-kem-1024",
    "ml-dsa-65": "ml-dsa-65",
    "ml-dsa-87": "ml-dsa-87",
    "slh-dsa-sha2-128s": "slh-dsa-sha2-128s",
    "x-wing": "x-wing",
    "rs256": "rs256",
    "sntrup761x25519-sha512": "sntrup761x25519-sha512",
}


def norm_algo(raw: str) -> str:
    cleaned = re.sub(r"\s+", " ", (raw or "").strip().lower())
    return ALIASES.get(cleaned, cleaned)


@dataclass
class NormalizedFinding:
    algorithm: str
    raw_name: str
    asset_type: str
    file: str | None
    line: int | None
    evidence: str


def _prop_map(props: list[dict[str, Any]] | None) -> dict[str, str]:
    out: dict[str, str] = {}
    for item in props or []:
        k = str(item.get("name", "")).strip()
        v = str(item.get("value", "")).strip()
        if k:
            out[k] = v
    return out


def parse_cbom(cbom_path: Path) -> list[NormalizedFinding]:
    if not cbom_path.exists():
        return []
    data = json.loads(cbom_path.read_text(encoding="utf-8"))
    findings: list[NormalizedFinding] = []

    for comp in data.get("components", []) or []:
        comp_type = str(comp.get("type", "")).lower()
        name = str(comp.get("name", "")).strip()
        props = _prop_map(comp.get("properties"))
        crypto_props = comp.get("cryptoProperties") or {}
        asset_type = str(crypto_props.get("assetType", "")).lower() or (
            "dependency" if comp_type in {"library", "framework", "application"} else "algorithm"
        )

        # Extract occurrences (file + line) when present
        occurrences: list[tuple[str | None, int | None]] = []
        ev = comp.get("evidence") or {}
        for occ in ev.get("occurrences", []) or []:
            loc = occ.get("location")
            line = occ.get("line")
            occurrences.append((str(loc) if loc else None, int(line) if isinstance(line, int) else None))

        if not occurrences and props.get("file"):
            line_val = props.get("line")
            occurrences.append((props["file"], int(line_val) if line_val and line_val.isdigit() else None))
        if not occurrences:
            occurrences.append((None, None))

        algo_candidate = (
            props.get("algorithm")
            or name
            or crypto_props.get("algorithmProperties", {}).get("parameterSetIdentifier")
            or crypto_props.get("algorithmProperties", {}).get("primitive")
        )

        norm = norm_algo(str(algo_candidate or name))
        for file_path, line_no in occurrences:
            findings.append(
                NormalizedFinding(
                    algorithm=norm,
                    raw_name=name,
                    asset_type=asset_type,
                    file=file_path.replace("\\", "/") if file_path else None,
                    line=line_no,
                    evidence=props.get("evidence", name),
                )
            )

    return findings


def canonical_for_determinism(cbom_path: Path) -> str:
    data = copy.deepcopy(json.loads(cbom_path.read_text(encoding="utf-8")))
    data.pop("serialNumber", None)
    meta = data.get("metadata")
    if isinstance(meta, dict):
        meta.pop("timestamp", None)
        meta.pop("lifecycles", None)
    for comp in data.get("components", []) or []:
        if isinstance(comp, dict) and isinstance(comp.get("bom-ref"), str):
            # Keep deterministic refs, strip random UUIDs if present
            if re.match(r"^[0-9a-f]{8}-[0-9a-f]{4}-", comp["bom-ref"]):
                comp.pop("bom-ref", None)
    return json.dumps(data, sort_keys=True, separators=(",", ":"))
