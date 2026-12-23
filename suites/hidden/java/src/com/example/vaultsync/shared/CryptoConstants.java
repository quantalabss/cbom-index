package com.example.vaultsync.shared;

public final class CryptoConstants {
    private CryptoConstants() {}

    public static final String CIPHER_AES_GCM = "AES/GCM/NoPadding";
    public static final String LEGACY_DIGEST = "SHA-1";
    public static final String PRIMARY_DIGEST = "SHA-256";
    public static final String PQC_KEM = "ML-KEM-768";
    public static final String PQC_SIG = "ML-DSA-65";
    public static final String HYBRID_KEM = "X-Wing";
    public static final boolean USE_DES_FALLBACK = false;
    public static final String DISPLAY_ALGO_LABEL = "RSA-1024-display-label";
}
