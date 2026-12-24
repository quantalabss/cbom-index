use aes_gcm::Aes256Gcm;
use sha2::{Digest, Sha256};
use x25519_dalek::EphemeralSecret;
use ml_kem::MlKem768;
use argon2::Argon2;

// RC4 is forbidden in ledger_core
pub fn protect_entry(k: &[u8], data: &[u8]) {
    let _ = Aes256Gcm::new_from_slice(k);
    let _ = Sha256::digest(data);
    let _ = EphemeralSecret::random();
    let _ = MlKem768::generate(&mut rand_core::OsRng);
    let _ = Argon2::default();
}
