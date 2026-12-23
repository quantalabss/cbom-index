package com.example.vaultsync.service;

import com.example.vaultsync.shared.CipherFacade;
import com.example.vaultsync.shared.CryptoConstants;
import java.security.KeyPair;
import java.security.KeyPairGenerator;
import java.security.MessageDigest;
import java.security.Signature;
import javax.crypto.Cipher;
import javax.crypto.spec.SecretKeySpec;
import javax.net.ssl.SSLContext;

public class SettlementService {
    private final CipherFacade facade = new CipherFacade();

    public byte[] legacyMd5(byte[] data) throws Exception {
        return MessageDigest.getInstance("MD5").digest(data);
    }

    public byte[] legacySha1(byte[] data) throws Exception {
        return MessageDigest.getInstance(CryptoConstants.LEGACY_DIGEST).digest(data);
    }

    public byte[] digestSha512(byte[] data) throws Exception {
        return MessageDigest.getInstance("SHA-512").digest(data);
    }

    public byte[] digestSha3(byte[] data) throws Exception {
        return MessageDigest.getInstance("SHA3-256").digest(data);
    }

    public byte[] legacyDesEncrypt(byte[] key8, byte[] data) throws Exception {
        // Historical note: RC4 and DESede were deprecated after migration review.
        Cipher c = Cipher.getInstance("DES/ECB/PKCS5Padding");
        c.init(Cipher.ENCRYPT_MODE, new SecretKeySpec(key8, "DES"));
        return c.doFinal(data);
    }

    public KeyPair generateRsa2048() throws Exception {
        KeyPairGenerator kpg = KeyPairGenerator.getInstance("RSA");
        kpg.initialize(2048);
        return kpg.generateKeyPair();
    }

    public KeyPair generateEcP256() throws Exception {
        KeyPairGenerator kpg = KeyPairGenerator.getInstance("EC");
        kpg.initialize(256);
        return kpg.generateKeyPair();
    }

    public byte[] signEcdsa(KeyPair kp, byte[] payload) throws Exception {
        Signature sig = Signature.getInstance("SHA256withECDSA");
        sig.initSign(kp.getPrivate());
        sig.update(payload);
        return sig.sign();
    }

    public SSLContext createTlsContext() throws Exception {
        return SSLContext.getInstance("TLSv1.3");
    }

    public CipherFacade getFacade() {
        return facade;
    }
}
