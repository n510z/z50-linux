package main

import (
	_ "embed"
	"encoding/binary"
)

//go:embed early_art.bin
var earlyArt []byte

// The SAPP renderer expands the same 92x97 packed pixels at 4x.
// No direct hardware accesses here, only the pre-enable RAM image.
func seedEarlyArt(dst []byte) {
	if len(earlyArt) != 64+46*97 || len(dst) < 720*480*2 {
		return
	}
	for y := 0; y < 97; y++ {
		line := dst[(64+4*y)*1440:]
		for x := 0; x < 92; x++ {
			i := int(earlyArt[64+y*46+x/2] >> (4 * (x & 1)) & 15)
			word := binary.LittleEndian.Uint32(earlyArt[4*i:])
			binary.LittleEndian.PutUint32(line[x*8:], word)
			binary.LittleEndian.PutUint32(line[x*8+4:], word)
		}
		for j := 1; j < 4; j++ {
			copy(line[j*1440:], line[:736])
		}
	}
}
