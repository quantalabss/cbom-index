package com.example.vaultsync;

import com.example.vaultsync.service.SettlementService;
import java.nio.charset.StandardCharsets;
import java.security.KeyPair;

public class MainTest {
    public static void main(String[] args) throws Exception {
        SettlementService svc = new SettlementService();
        byte[] sample = "cbom-smoke-test".getBytes(StandardCharsets.UTF_8);
        if (svc.legacyMd5(sample).length != 16) throw new AssertionError("MD5");
        if (svc.legacySha1(sample).length != 20) throw new AssertionError("SHA-1");
        if (svc.digestSha512(sample).length != 64) throw new AssertionError("SHA-512");
        if (svc.digestSha3(sample).length != 32) throw new AssertionError("SHA3-256");
        if (svc.legacyDesEncrypt(new byte[8], sample).length == 0) throw new AssertionError("DES");
        byte[] key32 = new byte[32];
        if (svc.getFacade().sealAesGcm(key32, sample).length == 0) throw new AssertionError("AES-GCM");
        if (svc.getFacade().hmacSha256(key32, "ok").length != 32) throw new AssertionError("HMAC");
        if (svc.getFacade().derivePbkdf2("pass".toCharArray(), new byte[16]).length != 32) throw new AssertionError("PBKDF2");
        KeyPair rsa = svc.generateRsa2048();
        KeyPair ec = svc.generateEcP256();
        if (rsa.getPublic() == null || svc.signEcdsa(ec, sample).length == 0) throw new AssertionError("Sign");
        if (svc.createTlsContext() == null) throw new AssertionError("TLS");
        System.out.println("JAVA_SMOKE_OK");
    }
}
