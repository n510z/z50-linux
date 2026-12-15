package z50linux3

import (
	"testing"
	"time"
)

func TestFloatToSMAPHF24(t *testing.T) {
	cases := []struct {
		in   float64
		want uint32
	}{
		{0.0, 0x00000000},
		{1.0, 0x003f0000},  // exp=63 (0x3f), mant=0
		{-1.0, 0x00bf0000}, // sign=1, exp=63, mant=0
		{2.0, 0x00400000},  // exp=64 (0x40), mant=0
		{0.5, 0x003e0000},  // exp=62 (0x3e), mant=0
		{1.5, 0x003f8000},  // exp=63, mant=0.5*65536 = 0x8000
		{4.0, 0x00410000},  // exp=65 (0x41), mant=0
	}
	for _, tc := range cases {
		got := FloatToSMAPHF24(tc.in)
		if got != tc.want {
			t.Errorf("FloatToSMAPHF24(%v) = 0x%06x, want 0x%06x", tc.in, got, tc.want)
		}
	}
}

func TestPlanVideoDisplayRouting(t *testing.T) {
	// 720p (1280x720) -> 720x480 LCD: 720/1280 = 0.5625 >= 0.5 -> LCH zero-copy allowed!
	p720 := PlanVideoDisplay(1280, 720, LCDWidth, LCDHeight)
	if p720.Route != RouteLCH {
		t.Fatalf("720p route = %s, want LCH_ZEROCOPY", p720.Route)
	}
	if p720.Rect.W != 720 || p720.Rect.H != 405 {
		t.Fatalf("720p rect = %+v, want 720x405", p720.Rect)
	}
	if p720.Rect.Y&1 != 0 || p720.Rect.X&1 != 0 {
		t.Fatalf("720p rect offsets must be even: %+v", p720.Rect)
	}

	// 1080p (1920x1080) -> 720x480 LCD: 720/1920 = 0.375 < 0.5 -> MUST use GEVG!
	p1080 := PlanVideoDisplay(1920, 1080, LCDWidth, LCDHeight)
	if p1080.Route != RouteGEVG {
		t.Fatalf("1080p route = %s, want GEVG_DOWNSCALE", p1080.Route)
	}

	// 4K UHD (3840x2160) -> 720x480 LCD: 720/3840 = 0.1875 < 0.5 -> MUST use GEVG!
	p4k := PlanVideoDisplay(3840, 2160, LCDWidth, LCDHeight)
	if p4k.Route != RouteGEVG {
		t.Fatalf("4K route = %s, want GEVG_DOWNSCALE", p4k.Route)
	}
	if p4k.Rect.W != 720 || p4k.Rect.H != 405 {
		t.Fatalf("4K rect = %+v, want 720x405", p4k.Rect)
	}
	// Inverse scale for 3840 -> 720 is 5.3333... (exp=2 -> 65=0x41, frac=5.3333/4 - 1 = 0.3333 -> 0x5555)
	if p4k.F24SX != 0x00415555 {
		t.Fatalf("4K F24SX = 0x%06x, want 0x00415555", p4k.F24SX)
	}
}

func TestBuildLCHNV12ConfigBounds(t *testing.T) {
	// 720p -> 720x405 must succeed
	rect720 := ComputeLetterbox(1280, 720, LCDWidth, LCDHeight)
	cfg, err := BuildLCHNV12Config(1280, 720, 1280, 1280, rect720)
	if err != nil {
		t.Fatalf("BuildLCHNV12Config(720p) unexpected error: %v", err)
	}
	if cfg.LIDT0 != LCHIDTNV12 {
		t.Fatalf("LIDT0 = 0x%x, want 0x%x", cfg.LIDT0, LCHIDTNV12)
	}
	if cfg.LRSZ0 != 1 {
		t.Fatalf("LRSZ0 = %d, want 1", cfg.LRSZ0)
	}
	// 720/1280 reduces to 9/16 -> (16<<16)|9
	if cfg.LRSZ1 != ((16 << 16) | 9) {
		t.Fatalf("LRSZ1 = 0x%08x, want 0x%08x", cfg.LRSZ1, (16<<16)|9)
	}

	// 4K -> 720x405 must FAIL because 0.1875 < 0.5 hardware LCH limit
	rect4k := ComputeLetterbox(3840, 2160, LCDWidth, LCDHeight)
	if _, err := BuildLCHNV12Config(3840, 2160, 3840, 3840, rect4k); err == nil {
		t.Fatal("BuildLCHNV12Config(4K) expected error for <0.5x downscale, got nil")
	}

	// 1080p -> 720x405 must FAIL because 0.375 < 0.5 hardware LCH limit
	rect1080 := ComputeLetterbox(1920, 1080, LCDWidth, LCDHeight)
	if _, err := BuildLCHNV12Config(1920, 1080, 1920, 1920, rect1080); err == nil {
		t.Fatal("BuildLCHNV12Config(1080p) expected error for <0.5x downscale, got nil")
	}
}

func TestComputeDirtyRowSpan(t *testing.T) {
	// Stride = 2880 (already multiple of 32), rows 10..19 -> bytes [28800, 57600)
	span := ComputeDirtyRowSpan(10, 19, LCDHeight, GR0StrideRGBA)
	if span.Start != 28800 || span.End != 57600 {
		t.Fatalf("span = %+v, want [28800, 57600)", span)
	}
	if span.Start%ArmL1CacheLineBytes != 0 || span.End%ArmL1CacheLineBytes != 0 {
		t.Fatalf("span not 32B aligned: %+v", span)
	}

	// Non-multiple-of-32 stride (e.g. 100 bytes/row), row 1..1 -> raw [100,200) -> aligned [96, 224)
	span2 := ComputeDirtyRowSpan(1, 1, 100, 100)
	if span2.Start != 96 || span2.End != 224 {
		t.Fatalf("span2 = %+v, want [96, 224)", span2)
	}

	// Clamping beyond height
	span3 := ComputeDirtyRowSpan(470, 999, LCDHeight, GR0StrideY0Y1UV)
	if span3.End != LCDHeight*GR0StrideY0Y1UV {
		t.Fatalf("span3.End = %d, want %d", span3.End, LCDHeight*GR0StrideY0Y1UV)
	}
}

func TestBuildGR0RGBAConfig(t *testing.T) {
	cfg, err := BuildGR0RGBAConfig(0x88000000, LCDWidth, LCDHeight)
	if err != nil {
		t.Fatalf("BuildGR0RGBAConfig failed: %v", err)
	}
	if cfg.GRIDT0 != GR0IDTRGBA8888 || cfg.GRIPO != GR0IPOBGRAtoRGBA || cfg.GRHGA != 2880 {
		t.Fatalf("unexpected GR0 config: %+v", cfg)
	}
	if _, err := BuildGR0RGBAConfig(0x88000004, LCDWidth, LCDHeight); err == nil {
		t.Fatal("expected alignment error for 4-byte aligned address")
	}
}

func TestAdaptivePoller(t *testing.T) {
	p := NewExMCUPoller()
	if p.Current() != 250*time.Microsecond {
		t.Fatalf("initial = %v, want 250us", p.Current())
	}
	// First 19 empty polls stay at 250us
	for i := 0; i < 19; i++ {
		if d := p.Next(false); d != 250*time.Microsecond {
			t.Fatalf("empty #%d = %v, want 250us", i+1, d)
		}
	}
	// 20th empty poll doubles to 500us, then 1ms, 2ms, 4ms (capped)
	want := []time.Duration{500 * time.Microsecond, time.Millisecond, 2 * time.Millisecond, 4 * time.Millisecond, 4 * time.Millisecond}
	for i, w := range want {
		if got := p.Next(false); got != w {
			t.Fatalf("backoff step %d = %v, want %v", i, got, w)
		}
	}
	// Any incoming event snaps straight back to 250us
	if got := p.Next(true); got != 250*time.Microsecond {
		t.Fatalf("wakeup = %v, want 250us", got)
	}
	if p.EmptyStreak() != 0 {
		t.Fatalf("EmptyStreak after event = %d, want 0", p.EmptyStreak())
	}
}
