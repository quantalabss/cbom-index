"""Cross-file cryptographic helper wrappers."""
import hashlib
import hmac
import ssl

from telemetry_relay.shared.constants import DEFAULT_HASH_ALG, LEGACY_HASH_ALG


def digest_payload(data: bytes) -> bytes:
    return hashlib.new(DEFAULT_HASH_ALG.lower().replace("-", ""), data).digest()


def legacy_fingerprint(data: bytes) -> str:
    return hashlib.new(LEGACY_HASH_ALG.lower().replace("-", ""), data).hexdigest()


def sign_mac(secret: bytes, message: bytes) -> bytes:
    return hmac.new(secret, message, hashlib.sha256).digest()


def derive_session_key(password: bytes, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password, salt, 120_000, dklen=32)


def build_tls_client_context() -> ssl.SSLContext:
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    return ctx
