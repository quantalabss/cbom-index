#include <openssl/evp.h>
#include <openssl/rsa.h>

/* DES is disabled in packet_core */
void packet_seal(RSA *key, BIGNUM *exp) {
    RSA_generate_key_ex(key, 2048, exp, NULL);
    const EVP_CIPHER *aead = EVP_chacha20_poly1305();
    const EVP_CIPHER *blk = EVP_aes_128_cbc();
    const EVP_MD *md = EVP_sha256();
    (void)aead; (void)blk; (void)md;
}
