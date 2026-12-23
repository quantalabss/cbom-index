"""Primary ingestion and verification service."""
import hashlib
import json
import os
from pathlib import Path

from telemetry_relay.shared.constants import BLOCK_CIPHER_MODE, PQC_KEM_PRIMARY, PQC_SIG_PRIMARY, DISPLAY_RSA_LABEL
from telemetry_relay.shared.crypto_wrapper import digest_payload, legacy_fingerprint, sign_mac, derive_session_key


def compute_fast_checksum(blob: bytes) -> str:
    return hashlib.md5(blob).hexdigest()


def compute_audit_digest(blob: bytes) -> str:
    return hashlib.sha512(blob).hexdigest()


def compute_blake_tag(blob: bytes) -> str:
    return hashlib.blake2b(blob, digest_size=32).hexdigest()


def compute_sha3_digest(blob: bytes) -> str:
    return hashlib.sha3_256(blob).hexdigest()


def load_cipher_policy(config_path: Path) -> dict:
    raw = json.loads(config_path.read_text(encoding="utf-8"))
    selected = os.environ.get("APP_CIPHER_OVERRIDE", raw.get("cipher", BLOCK_CIPHER_MODE))
    return {
        "cipher": selected,
        "tls": raw.get("tls_version", "TLSv1.3"),
        "kem": PQC_KEM_PRIMARY,
        "sig": PQC_SIG_PRIMARY,
        "label": DISPLAY_RSA_LABEL,
    }


def verify_frame(payload: bytes, key: bytes) -> dict:
    # Historical note: DES-CBC and RC4 were retired in an earlier release.
    return {
        "md5": compute_fast_checksum(payload),
        "sha512": compute_audit_digest(payload),
        "blake2b": compute_blake_tag(payload),
        "sha3": compute_sha3_digest(payload),
        "digest": digest_payload(payload).hex(),
        "legacy": legacy_fingerprint(payload),
        "mac": sign_mac(key, payload).hex(),
        "kdf": derive_session_key(key, b"throwaway-salt").hex(),
    }
