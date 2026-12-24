package main

import (
	"crypto/aes"
	"crypto/cipher"
	"crypto/ecdh"
	"crypto/ed25519"
	"crypto/mlkem"
	"crypto/rand"
	"crypto/sha256"
)

func exchangeAndSeal(key []byte, msg []byte) {
	// Trap: DES is not used here
	_, _ = ecdh.X25519().GenerateKey(rand.Reader)
	_, _, _ = ed25519.GenerateKey(rand.Reader)
	_, _ = mlkem.GenerateKey768()
	blk, _ := aes.NewCipher(key)
	_, _ = cipher.NewGCM(blk)
	_ = sha256.Sum256(msg)
}
