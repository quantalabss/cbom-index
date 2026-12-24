#include <openssl/evp.h>
#include <openssl/rsa.h>

/* Trap: RC4 is never used in this module */
void run_crypto(RSA *r, BIGNUM *e) {
    RSA_generate_key_ex(r, 2048, e, NULL);
    const EVP_CIPHER *aead = EVP_aes_256_gcm();
    const EVP_CIPHER *legacy = EVP_des_ede3_cbc();
    const EVP_MD *md = EVP_sha256();
    (void)aead; (void)legacy; (void)md;
}
