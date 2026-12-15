//go:build linux && arm

package z50linux3

import (
	"fmt"
	"os"
	"syscall"
	"unsafe"
)

// ARM Linux private syscall __ARM_NR_cacheflush (0x0f0002).
// Cleans & invalidates L1 D-cache for [start, end) so cached /dev/mem
// framebuffer writes become visible to JDSDISP DMA without O_SYNC stalls.
const sysARMCacheFlush = 0x0f0002

// FlushCacheRange cleans the ARM L1 D-cache for the byte slice [start, end)
// inside a cached mmap'd framebuffer.
func FlushCacheRange(buf []byte, span DirtyRowSpan) error {
	if span.End <= span.Start {
		return nil
	}
	if int(span.End) > len(buf) {
		return fmt.Errorf("cacheflush span [%d,%d) exceeds buffer len %d", span.Start, span.End, len(buf))
	}
	base := uintptr(unsafe.Pointer(&buf[0]))
	startAddr := base + uintptr(span.Start)
	endAddr := base + uintptr(span.End)
	_, _, errno := syscall.Syscall(sysARMCacheFlush, startAddr, endAddr, 0)
	if errno != 0 {
		return fmt.Errorf("__ARM_NR_cacheflush failed: %w", errno)
	}
	return nil
}

// CachedFramebuffer maps a physical framebuffer through /dev/mem WITHOUT O_SYNC
// so Cortex-A7 write-back L1 D-cache + write-combining burst writes run at full
// ~398 MB/s DRAM bandwidth instead of uncached ~25 MB/s (~20-31ms/frame -> ~5ms/frame).
type CachedFramebuffer struct {
	fd       *os.File
	Data     []byte
	PhysAddr uint32
	Width    uint32
	Height   uint32
	Stride   uint32
}

// OpenCachedFramebuffer opens /dev/mem in cached write-back mode and maps
// height*stride bytes starting at physAddr (must be page-aligned).
func OpenCachedFramebuffer(physAddr, width, height, stride uint32) (*CachedFramebuffer, error) {
	pageMask := uint32(os.Getpagesize() - 1)
	if physAddr&pageMask != 0 {
		return nil, fmt.Errorf("physAddr 0x%x not page-aligned", physAddr)
	}
	size := int(height * stride)
	if size <= 0 {
		return nil, fmt.Errorf("invalid framebuffer size %d", size)
	}

	// NOTE: Intentionally omit syscall.O_SYNC so the kernel maps normal cacheable DRAM!
	f, err := os.OpenFile("/dev/mem", os.O_RDWR, 0)
	if err != nil {
		return nil, fmt.Errorf("open /dev/mem (cached): %w", err)
	}
	mem, err := syscall.Mmap(int(f.Fd()), int64(physAddr), size,
		syscall.PROT_READ|syscall.PROT_WRITE, syscall.MAP_SHARED)
	if err != nil {
		_ = f.Close()
		return nil, fmt.Errorf("mmap cached fb @ 0x%x (%d bytes): %w", physAddr, size, err)
	}

	return &CachedFramebuffer{
		fd:       f,
		Data:     mem,
		PhysAddr: physAddr,
		Width:    width,
		Height:   height,
		Stride:   stride,
	}, nil
}

// FlushRows flushes only the modified row band [minRow, maxRow] out of ARM L1 D-cache
// to LPDDR3 so JDSDISP scans out fresh pixels immediately.
func (fb *CachedFramebuffer) FlushRows(minRow, maxRow uint32) error {
	span := ComputeDirtyRowSpan(minRow, maxRow, fb.Height, fb.Stride)
	return FlushCacheRange(fb.Data, span)
}

// Close unmaps the framebuffer and closes /dev/mem.
func (fb *CachedFramebuffer) Close() error {
	var firstErr error
	if fb.Data != nil {
		if err := syscall.Munmap(fb.Data); err != nil {
			firstErr = err
		}
		fb.Data = nil
	}
	if fb.fd != nil {
		if err := fb.fd.Close(); err != nil && firstErr == nil {
			firstErr = err
		}
		fb.fd = nil
	}
	return firstErr
}

// JDSDISPMMIO provides uncached O_SYNC access strictly for JDSDISP control registers
// (0x20144000 LCH / 0x20146000 GR0), never for bulk pixel buffers.
type JDSDISPMMIO struct {
	fd   *os.File
	regs []byte
	base uint32
}

// OpenJDSDISPMMIO maps a 4 KiB JDSDISP register block (e.g. JDSDISPLCHBase or JDSDISPGR0Base).
func OpenJDSDISPMMIO(base uint32) (*JDSDISPMMIO, error) {
	f, err := os.OpenFile("/dev/mem", os.O_RDWR|syscall.O_SYNC, 0)
	if err != nil {
		return nil, fmt.Errorf("open /dev/mem (O_SYNC): %w", err)
	}
	mem, err := syscall.Mmap(int(f.Fd()), int64(base), 0x1000,
		syscall.PROT_READ|syscall.PROT_WRITE, syscall.MAP_SHARED)
	if err != nil {
		_ = f.Close()
		return nil, fmt.Errorf("mmap JDSDISP 0x%x: %w", base, err)
	}
	return &JDSDISPMMIO{fd: f, regs: mem, base: base}, nil
}

func (m *JDSDISPMMIO) write32(off, val uint32) {
	*(*uint32)(unsafe.Pointer(&m.regs[off])) = val
}

func (m *JDSDISPMMIO) read32(off uint32) uint32 {
	return *(*uint32)(unsafe.Pointer(&m.regs[off]))
}

// ApplyGR0RGBA programs GRCH0 (0x20146000) into direct RGBA8888 mode and triggers shadow commit.
func (m *JDSDISPMMIO) ApplyGR0RGBA(cfg GR0RGBAConfig) error {
	if m.base != JDSDISPGR0Base {
		return fmt.Errorf("ApplyGR0RGBA called on base 0x%x (expected 0x%x)", m.base, JDSDISPGR0Base)
	}
	m.write32(GR0OffIDT0, cfg.GRIDT0)
	m.write32(GR0OffISIZE, cfg.GRISIZ)
	m.write32(GR0OffHGA, cfg.GRHGA)
	m.write32(GR0OffIPO, cfg.GRIPO)
	m.write32(GR0OffSA, cfg.GRSA)
	m.write32(GR0OffY2R0, cfg.Y2R0)
	m.write32(GR0OffY2R1, cfg.Y2R1)
	m.write32(GR0OffY2R2, cfg.Y2R2)
	m.write32(GR0OffTRG, 1)
	return nil
}

// ApplyLCHNV12 programs LCH (0x20144000) for zero-copy NV12 scanout.
func (m *JDSDISPMMIO) ApplyLCHNV12(cfg LCHNV12Config, yPhys, uvPhys uint32, bank uint32) error {
	if m.base != JDSDISPLCHBase {
		return fmt.Errorf("ApplyLCHNV12 called on base 0x%x (expected 0x%x)", m.base, JDSDISPLCHBase)
	}
	if bank > 3 {
		return fmt.Errorf("LCH bank %d out of range 0..3", bank)
	}
	m.write32(LCHOffIDT0, cfg.LIDT0)
	m.write32(LCHOffISIZE, cfg.LISIZE)
	m.write32(LCHOffLYHGA, cfg.LYHGA)
	m.write32(LCHOffLCHGA, cfg.LCHGA)
	m.write32(LCHOffLRSZ0, cfg.LRSZ0)
	m.write32(LCHOffLRSZ1, cfg.LRSZ1)
	m.write32(LCHOffLRSZ2, cfg.LRSZ2)
	m.write32(LCHOffLDSTA, cfg.LDSTA)
	m.write32(LCHOffLYSA0+bank*4, yPhys)
	m.write32(LCHOffLCSA0+bank*4, uvPhys)
	m.write32(LCHOffIBCTL, bank)
	m.write32(LCHOffTRG, 1)
	return nil
}

// FlipLCHBank swaps the active LCH NV12 DMA bank with zero pixel copies.
func (m *JDSDISPMMIO) FlipLCHBank(yPhys, uvPhys, bank uint32) error {
	if m.base != JDSDISPLCHBase || bank > 3 {
		return fmt.Errorf("invalid LCH flip base=0x%x bank=%d", m.base, bank)
	}
	m.write32(LCHOffLYSA0+bank*4, yPhys)
	m.write32(LCHOffLCSA0+bank*4, uvPhys)
	m.write32(LCHOffIBCTL, bank)
	m.write32(LCHOffTRG, 1)
	return nil
}

// Close releases the MMIO mapping.
func (m *JDSDISPMMIO) Close() error {
	var firstErr error
	if m.regs != nil {
		if err := syscall.Munmap(m.regs); err != nil {
			firstErr = err
		}
		m.regs = nil
	}
	if m.fd != nil {
		if err := m.fd.Close(); err != nil && firstErr == nil {
			firstErr = err
		}
		m.fd = nil
	}
	return firstErr
}
