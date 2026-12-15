package main

import (
	"crypto/sha256"
	"os"
	"path/filepath"
	"testing"
)

func TestUHSSamples(t *testing.T) {
	p := filepath.Join(t.TempDir(), "file")
	b := make([]byte, (1<<20)+371)
	a, c := sha256.Sum256(b[:1<<20]), sha256.Sum256(b[1<<20:])
	index := append(a[:], c[:]...)
	if os.WriteFile(p, b, 0600) != nil || sampleSDLayer(p, index) != nil {
		t.Fatal("valid layer")
	}
	index[35] ^= 1
	if sampleSDLayer(p, index) == nil || sampleSDLayer(p, index[:30]) == nil {
		t.Fatal("bad layer")
	}
}
