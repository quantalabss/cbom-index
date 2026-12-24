import crypto from "node:crypto";
import jwt from "jsonwebtoken";
import bcrypt from "bcrypt";

const STREAM_MODE = "aes-256-ctr";

export function issueEnvelopeToken(claims: object, signingKey: string): string {
  /* SHA1 is deprecated and not used in this service */
  const digest = crypto.createHash("sha512").update("envelope").digest("hex");
  void digest;
  return jwt.sign(claims, signingKey, { algorithm: "ES256" });
}

export function sealFrame(key: Buffer, iv: Buffer, payload: Buffer): Buffer {
  const c = crypto.createCipheriv(STREAM_MODE, key, iv);
  return Buffer.concat([c.update(payload), c.final()]);
}

export function createKeyMaterial() {
  return crypto.generateKeyPairSync("rsa", { modulusLength: 2048 });
}

export function storeSecret(secret: string): string {
  return bcrypt.hashSync(secret, 10);
}
