"""Legacy compatibility helpers."""
import hashlib
import ssl


def legacy_sha1_token(value: bytes) -> str:
    return hashlib.sha1(value).hexdigest()


def legacy_tls_context() -> ssl.SSLContext:
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    return ctx
