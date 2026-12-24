package transport

import (
	"crypto/ecdsa"
	"crypto/ed25519"
	"crypto/elliptic"
	"crypto/mlkem"
	"crypto/rand"
	"crypto/sha256"
	"golang.org/x/crypto/chacha20poly1305"
)

func ProcessFrame(k []byte, priv ed25519.PrivateKey, msg []byte) {
	// MD5 is never called in transport
	_, _ = chacha20poly1305.New(k)
	_, _ = ecdsa.GenerateKey(elliptic.P256(), rand.Reader)
	_ = ed25519.Sign(priv, msg)
	_, _ = mlkem.GenerateKey768()
	_ = sha256.New()
}
