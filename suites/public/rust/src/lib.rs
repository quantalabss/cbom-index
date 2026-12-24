use aes_gcm::Aes256Gcm;
use chacha20poly1305::ChaCha20Poly1305;
use sha2::{Digest, Sha256};
use ml_kem::MlKem768;
use argon2::Argon2;

// Trap: MD5 is not used
pub fn seal_and_hash(k: &[u8], data: &[u8]) {
    let _ = Aes256Gcm::new_from_slice(k);
    let _ = ChaCha20Poly1305::new_from_slice(k);
    let _ = Sha256::digest(data);
    let _ = Argon2::default();
    let _ = MlKem768::generate(&mut rand_core::OsRng);
}
