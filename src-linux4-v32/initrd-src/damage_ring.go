package main

import (
	"encoding/binary"
	"image"
	"sort"
)

// The desktop input reader (input.py) publishes XDamage rectangles in a
// small ring file next to the Xvfb framebuffer so the LCD copier can
// compare only the rows that changed instead of the whole screen.
//
// Layout, all little-endian:
//
//	offset 0:      u32 head, sequence number of the newest record (0 = empty)
//	offset 4+16*k: u32 seq, u16 x, u16 y, u16 w, u16 h, u16 pad, u16 pad
//	               with k = (seq-1) mod 255
//
// The writer stores a record first and head last, so any record with
// seq <= head is complete. A file of only the 4-byte head is the legacy
// generation counter and carries no rectangles.

const damageRingSlots = 255
const damageRingSize = 4 + 16*damageRingSlots

// legacyDamageFile reports whether a damage file of this size holds only the
// old generation counter.
func legacyDamageFile(size int64) bool {
	return size <= 4
}

// damageRecords calls visit for every record lastSeen+1..head, clipped to
// bounds. any reports that at least one record fell inside the screen. full
// reports that the ring cannot reconstruct the span (records lost past the
// ring capacity, a slot holding a foreign sequence number, a restarted
// writer, or a truncated file) and the caller must compare the whole screen.
func damageRecords(data []byte, lastSeen, head uint32, bounds image.Rectangle, visit func(image.Rectangle)) (any, full bool) {
	if head == lastSeen {
		return false, false
	}
	if head < lastSeen || head-lastSeen > damageRingSlots {
		return false, true
	}
	for i := uint32(0); i < head-lastSeen; i++ {
		seq := lastSeen + 1 + i
		slot := 4 + 16*int((seq-1)%damageRingSlots)
		if slot+16 > len(data) || binary.LittleEndian.Uint32(data[slot:]) != seq {
			return false, true
		}
		x := int(binary.LittleEndian.Uint16(data[slot+4:]))
		y := int(binary.LittleEndian.Uint16(data[slot+6:]))
		w := int(binary.LittleEndian.Uint16(data[slot+8:]))
		h := int(binary.LittleEndian.Uint16(data[slot+10:]))
		if w == 0 || h == 0 {
			continue
		}
		r := bounds.Intersect(image.Rect(x, y, x+w, y+h))
		if r.Empty() {
			continue
		}
		visit(r)
		any = true
	}
	return any, false
}

// damageRects folds the records lastSeen+1..head into one rectangle clipped
// to bounds.
func damageRects(data []byte, lastSeen, head uint32, bounds image.Rectangle) (union image.Rectangle, any, full bool) {
	first := true
	any, full = damageRecords(data, lastSeen, head, bounds, func(r image.Rectangle) {
		if first {
			union, first = r, false
		} else {
			union = union.Union(r)
		}
	})
	return union, any, full
}

// damageBands is damageRects with the records kept apart: ascending row bands
// [from, to), merged where they meet or overlap. The copier compares one band
// per change, so a title bar and the tray stay two short bands instead of
// becoming the whole screen.
func damageBands(data []byte, lastSeen, head uint32, bounds image.Rectangle) (bands []image.Rectangle, full bool) {
	if _, full = damageRecords(data, lastSeen, head, bounds, func(r image.Rectangle) {
		// The LCD shares chroma between adjacent pixels. Include the
		// neighbour even when XDamage reports just one of the pair.
		r.Min.X = max(bounds.Min.X, r.Min.X&^1)
		r.Max.X = min(bounds.Max.X, (r.Max.X+1)&^1)
		bands = append(bands, r)
	}); full {
		return nil, true
	}
	sort.Slice(bands, func(i, j int) bool { return bands[i].Min.Y < bands[j].Min.Y })
	merged := bands[:0]
	for _, band := range bands {
		if n := len(merged); n > 0 && band.Min.Y <= merged[n-1].Max.Y {
			merged[n-1] = merged[n-1].Union(band)
		} else {
			merged = append(merged, band)
		}
	}
	return merged, false
}

// snapshotBands freezes only the pair-aligned XDamage spans read by the
// current drag pass. A full scan still needs just one contiguous copy.
func snapshotBands(dst, src []byte, stride int, bands []image.Rectangle) {
	for _, r := range bands {
		if r.Min.X == 0 && r.Max.X*4 == stride {
			start, end := r.Min.Y*stride, r.Max.Y*stride
			copy(dst[start:end], src[start:end])
			continue
		}
		for y := r.Min.Y; y < r.Max.Y; y++ {
			start, end := y*stride+r.Min.X*4, y*stride+r.Max.X*4
			copy(dst[start:end], src[start:end])
		}
	}
}
