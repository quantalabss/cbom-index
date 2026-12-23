import unittest
from pathlib import Path

from telemetry_relay.services.ingest import load_cipher_policy, verify_frame
from telemetry_relay.services.legacy_compat import legacy_sha1_token, legacy_tls_context
from telemetry_relay.shared.crypto_wrapper import build_tls_client_context


class ServiceCryptoSmokeTest(unittest.TestCase):
    def test_verify_frame_and_policy(self):
        out = verify_frame(b"sample-payload", b"throwaway-test-key-32-bytes-long")
        self.assertEqual(len(out["md5"]), 32)
        self.assertEqual(len(out["sha512"]), 128)
        self.assertEqual(len(out["sha3"]), 64)
        self.assertEqual(len(legacy_sha1_token(b"abc")), 40)
        cfg = Path(__file__).resolve().parents[1] / "config" / "security.json"
        policy = load_cipher_policy(cfg)
        self.assertEqual(policy["cipher"], "AES-256-GCM")
        self.assertIsNotNone(build_tls_client_context())
        self.assertIsNotNone(legacy_tls_context())


if __name__ == "__main__":
    unittest.main()
