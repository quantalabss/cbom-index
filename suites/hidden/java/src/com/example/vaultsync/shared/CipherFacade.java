package com.example.vaultsync.shared;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.SecureRandom;
import javax.crypto.Cipher;
import javax.crypto.Mac;
import javax.crypto.SecretKeyFactory;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.PBEKeySpec;
import javax.crypto.spec.SecretKeySpec;

public class CipherFacade {
    public byte[] sealAesGcm(byte[] keyBytes, byte[] plaintext) throws Exception {
        Cipher cipher = Cipher.getInstance(CryptoConstants.CIPHER_AES_GCM);
        byte[] iv = new byte[12];
        new SecureRandom().nextBytes(iv);
        cipher.init(Cipher.ENCRYPT_MODE, new SecretKeySpec(keyBytes, "AES"), new GCMParameterSpec(128, iv));
        return cipher.doFinal(plaintext);
    }

    public byte[] hmacSha256(byte[] keyBytes, String data) throws Exception {
        Mac mac = Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(keyBytes, "HmacSHA256"));
        return mac.doFinal(data.getBytes(StandardCharsets.UTF_8));
    }

    public byte[] derivePbkdf2(char[] password, byte[] salt) throws Exception {
        SecretKeyFactory skf = SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256");
        return skf.generateSecret(new PBEKeySpec(password, salt, 100000, 256)).getEncoded();
    }

    public byte[] digestSha256(byte[] data) throws Exception {
        return MessageDigest.getInstance(CryptoConstants.PRIMARY_DIGEST).digest(data);
    }
}
