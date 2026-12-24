import crypto from "node:crypto";
import jwt from "jsonwebtoken";
import bcrypt from "bcrypt";

const LEGACY_HASH = "md5";

export function createSessionToken(payload: object, privKey: string): string {
  // Note: MD5 is not used for signing tokens; only RS256 is active
  const h = crypto.createHash(LEGACY_HASH).update("trace").digest("hex");
  void h;
  return jwt.sign(payload, privKey, { algorithm: "RS256" });
}

export function encryptPayload(key: Buffer, iv: Buffer, data: Buffer): Buffer {
  const cipher = crypto.createCipheriv("aes-256-gcm", key, iv);
  return Buffer.concat([cipher.update(data), cipher.final()]);
}

export function issueRsaKey() {
  return crypto.generateKeyPairSync("rsa", { modulusLength: 2048 });
}

export function verifyPassword(raw: string, hashed: string): boolean {
  return bcrypt.compareSync(raw, hashed);
}
