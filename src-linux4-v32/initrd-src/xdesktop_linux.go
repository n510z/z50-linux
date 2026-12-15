package main

import (
	"bytes"
	"crypto/pbkdf2"
	"crypto/sha1"
	"crypto/sha256"
	"encoding/binary"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"image"
	"io"
	"log"
	"net"
	"os"
	"os/exec"
	"strconv"
	"strings"
	"sync"
	"sync/atomic"
	"syscall"
	"time"
	"unicode"
	"unicode/utf8"
)

const xRoot = "/run/z50-x/root"
const xRuntime = xRoot + "/run/user/1000"

var xAvailable, xVisible atomic.Bool
var xStarting atomic.Bool
var xFrames = make(chan *xFrame, 1)

type xFrame struct {
	direct                       *snesPacket
	directCount, directGap       int
	directLast                   time.Time
	wait29, draw29               int64
	lchCount29                   int
	snesColors                   []uint32
	zoomSNES, zoomBar, zoomFirst bool
	zoomFrames, zoomScans        int
	zoomStart                    time.Time
	hideCursor, cursorChanged    bool
	mapped, pixels, previous     []byte
	stride                       int
	rgba                         *image.RGBA
	point                        image.Point
	first                        bool
	lastDamage                   time.Time
	damage                       *os.File
	damageRing                   bool // the damage file carries rectangles, not just a counter
	damageBuf                    []byte
	generation                   uint32
	lastSweep                    time.Time
	nextRow                      int
	scanBudget                   time.Duration
	dragging                     bool
	snapshot                     []byte
	pending                      [uiHeight]image.Rectangle
	scanBands                    []image.Rectangle // pair-aligned regions to compare when scanLimited
	scanLimited                  bool
	input                        *os.File
	lastSentPoint                image.Point
	lastSentAt                   time.Time
}

var fullBands = []image.Rectangle{image.Rect(0, 0, uiWidth, uiHeight)}

func openXFrame(path string) (*xFrame, error) {
	f, err := os.Open(path)
	if err != nil {
		return nil, err
	}
	defer f.Close()
	info, err := f.Stat()
	if err != nil {
		return nil, err
	}
	if info.Size() < 100 || info.Size() > 8<<20 {
		return nil, fmt.Errorf("unexpected XWD size %d", info.Size())
	}
	data, err := syscall.Mmap(int(f.Fd()), 0, int(info.Size()), syscall.PROT_READ, syscall.MAP_SHARED)
	if err != nil {
		return nil, err
	}
	word := func(i int) int { return int(binary.BigEndian.Uint32(data[i*4:])) }
	stride := word(12)
	offset := int64(word(0)) + int64(word(19))*12
	if word(1) != 7 || word(2) != 2 || word(4) != uiWidth || word(5) != uiHeight || word(7) != 0 || word(11) != 32 || word(14) != 0xff0000 || word(15) != 0xff00 || word(16) != 0xff || stride < uiWidth*4 || stride > 8192 || offset < 100 || offset+int64(stride*uiHeight) > int64(len(data)) {
		syscall.Munmap(data)
		return nil, fmt.Errorf("unsupported or incomplete Xvfb screen header")
	}
	pixels := data[int(offset) : int(offset)+stride*uiHeight]
	return &xFrame{mapped: data, pixels: pixels, previous: make([]byte, len(pixels)), stride: stride, rgba: image.NewRGBA(image.Rect(0, 0, uiWidth, uiHeight)), first: true}, nil
}

func (f *xFrame) send(op string, x, y int) {
	if f.input != nil {
		fmt.Fprintf(f.input, "%s %d %d\n", op, x, y)
	}
}

// The generation is a hint. Periodic full comparisons also recover from a
// stopped observer, a window drawn without an XDamage notification, or
// records lost past the ring capacity. The caller only polls when the
// previous pass finished, so a fresh span can just replace a finished one.
func (f *xFrame) needsScan(now time.Time) bool {
	f.scanBands, f.scanLimited = nil, false
	if f.damage == nil || f.first {
		return true
	}
	var raw [4]byte
	if _, err := f.damage.ReadAt(raw[:], 0); err != nil {
		f.damage.Close()
		f.damage = nil
		return true
	}
	head := binary.LittleEndian.Uint32(raw[:])
	if head == f.generation && now.Sub(f.lastSweep) < 2500*time.Millisecond {
		return false
	}
	if f.damageRing && head != f.generation && head != 0 {
		if len(f.damageBuf) < damageRingSize {
			f.damageBuf = make([]byte, damageRingSize)
		}
		n, err := f.damage.ReadAt(f.damageBuf, 0)
		if err == nil || err == io.EOF {
			if bands, full := damageBands(f.damageBuf[:n], f.generation, head, image.Rect(0, 0, uiWidth, uiHeight)); !full {
				f.scanBands, f.scanLimited = bands, true
			}
		}
	}
	f.generation, f.lastSweep = head, now
	return true
}

func (f *xFrame) render(s *screen, p image.Point, scan bool) error {
	if f.zoomSNES && s.camera != nil && !f.first && s.w == 720 && s.h == 480 {
		f.renderSNES(s, p)
		return nil
	}
	start := time.Now()
	moved := p != f.point || f.cursorChanged
	f.cursorChanged = false
	// Throttle XTest pointer updates to ~60 Hz while moving (local LCD cursor
	// still renders at full 60 Hz!), and flush the exact final position as soon
	// as motion pauses so hover/clicks are always accurate without Xvfb storms.
	if f.first || (p != f.lastSentPoint && (!moved || start.Sub(f.lastSentAt) >= 16*time.Millisecond)) {
		f.send("move", p.X, p.Y)
		f.lastSentPoint = p
		f.lastSentAt = start
	}
	damaged := f.first
	cursorDirty := moved || f.first
	cursor := cursorBounds(p, f.rgba.Bounds())
	if scan || f.first || f.nextRow != 0 {
		// One band is the whole screen; the damage ring narrows a pass to the
		// rows that changed. A pass the budget ends early resumes at nextRow
		// inside the same bands.
		bands := fullBands
		if !f.first && f.scanLimited {
			// Compare and encode only the rows of the damaged rectangles.
			bands = f.scanBands
		}
		// During a drag keep one coherent source across time slices.
		// Publish complete spans in one pass so the LCD never waits a
		// whole tick between the top and bottom of a moving window.
		source := f.pixels
		if f.dragging && !f.first && s.camera != nil {
			if len(f.snapshot) != len(source) {
				f.snapshot = make([]byte, len(source))
			}
			if f.nextRow == 0 {
				snapshotBands(f.snapshot, source, f.stride, bands)
			}
			source = f.snapshot
		}
		startRow := f.nextRow
		f.nextRow = 0
	budget:
		for _, band := range bands {
			for y := max(startRow, band.Min.Y); y < band.Max.Y; y++ {
				// Return control to input between batches, including when every
				// row compares equal. The first presentation needs a full image.
				if !f.first && f.scanBudget > 0 && y > startRow && (y-startRow)%8 == 0 && time.Since(start) >= f.scanBudget {
					f.nextRow = y
					break budget
				}
				row := source[y*f.stride : y*f.stride+uiWidth*4]
				prev := f.previous[y*f.stride : y*f.stride+len(row)]
				left, right := band.Min.X*4, band.Max.X*4
				if !f.first && bytes.Equal(row[left:right], prev[left:right]) {
					continue
				}
				// Trim unchanged blocks on both ends. Keep pairs aligned because
				// two LCD pixels share their chroma samples.
				if !f.first {
					for right-left >= 32 && bytes.Equal(prev[left:left+32], row[left:left+32]) {
						left += 32
					}
					for right-left >= 32 && bytes.Equal(prev[right-32:right], row[right-32:right]) {
						right -= 32
					}
				}
				copy(prev[left:right], row[left:right])
				damaged = true
				if s.camera != nil && !f.first {
					// Straight from Xvfb BGRA bytes to the YYUV staging row and
					// scanout: no RGBA mirror pass on the full frame. f.rgba is
					// only kept fresh where the cursor is composited (below).
					encodeXRows(s.row, (y*s.w+left/4)*2, prev[left:], right-left)
					span := image.Rect(left/4, y, right/4, y+1)
					if f.dragging {
						f.pending[y] = span
					} else {
						copyLCDRect(s.camera, s.row, s.w, span)
					}
					cursorDirty = cursorDirty || span.Overlaps(cursor)
				} else {
					dest := f.rgba.Pix[y*f.rgba.Stride:]
					for i := left; i < right; i += 4 {
						dest[i], dest[i+1], dest[i+2], dest[i+3] = prev[i+2], prev[i+1], prev[i], 255
					}
				}
			}
		}
		if f.nextRow == 0 {
			if f.dragging && s.camera != nil {
				for y, r := range f.pending {
					if r.Empty() {
						continue
					}
					copyLCDRect(s.camera, s.row, s.w, r)
					f.pending[y] = image.Rectangle{}
					damaged = true
					cursorDirty = cursorDirty || r.Overlaps(cursor)
				}
			}
			f.scanLimited = false
		}
	}
	if damaged {
		f.lastDamage = start
	}
	if !damaged && !moved {
		return nil
	}
	if s.camera != nil {
		if f.first {
			if err := s.presentCamera(f.rgba, "yyuv", "ui"); err != nil {
				return err
			}
		} else {
			if moved {
				copyLCDRect(s.camera, s.row, s.w, cursorBounds(f.point, f.rgba.Bounds()))
			}
			// The arrow is composited from f.rgba, and the fast path no longer
			// mirrors the whole screen there: refresh just this rectangle from
			// the live Xvfb bytes first.
			if cursorDirty && !f.hideCursor {
				syncXCursor(f.rgba, p, f.previous, f.stride)
			}
		}
		if cursorDirty && !f.hideCursor {
			s.drawCameraCursor(f.rgba, p)
		}
	} else {
		im := image.NewRGBA(f.rgba.Bounds())
		copy(im.Pix, f.rgba.Pix)
		if !f.hideCursor {
			paintCursor(im, p)
		}
		if err := s.present(im); err != nil {
			return err
		}
	}
	recordRender(!damaged && moved, time.Since(start))
	f.point = p
	f.first = false
	return nil
}

// syncXCursor refreshes f.rgba inside the cursor rectangle from the live
// Xvfb bytes. The fast path encodes straight from Xvfb BGRA to YYUV and no
// longer keeps a full RGBA mirror, but drawCameraCursor still composites
// the pointer arrow from f.rgba.
func syncXCursor(im *image.RGBA, p image.Point, src []byte, stride int) {
	r := cursorBounds(p, im.Bounds())
	left, right := r.Min.X*4, r.Max.X*4
	for y := r.Min.Y; y < r.Max.Y; y++ {
		dest := im.Pix[y*im.Stride+left : y*im.Stride+right]
		row := src[y*stride:]
		for i := 0; i+3 < len(dest); i += 4 {
			dest[i], dest[i+1], dest[i+2], dest[i+3] = row[left+i+2], row[left+i+1], row[left+i], 255
		}
	}
}

func pivotDesktop() error {
	if err := syscall.Mount("", "/", "", syscall.MS_REC|syscall.MS_PRIVATE, ""); err != nil {
		return err
	}
	if err := os.Chdir(xRoot); err != nil {
		return err
	}
	// The boot filesystem is initramfs, which cannot be pivoted away.
	// Move the overlay onto this private namespace's actual root before
	// chroot, so an unprivileged browser may still create sandbox namespaces.
	if err := syscall.Mount(".", "/", "", syscall.MS_MOVE, ""); err != nil {
		return err
	}
	if err := syscall.Chroot("."); err != nil {
		return err
	}
	if err := os.Chdir("/"); err != nil {
		return err
	}
	env := []string{"PATH=/usr/local/bin:/usr/bin:/bin", "HOME=/home/desktop", "LANG=C.UTF-8", "USER=desktop", "XDG_RUNTIME_DIR=/run/user/1000"}
	return syscall.Exec("/usr/bin/setpriv", []string{"setpriv", "--reuid=1000", "--regid=1000", "--clear-groups", "/usr/bin/dbus-run-session", "--", "/bin/sh", "/opt/z50/session.sh"}, env)
}

// The R92 serial console accepts up to 32 MiB per file. Assemble its
// verified, content-addressed SD parts in RAM; a card reader can use the
// single SquashFS image directly.
func assembleDesktop(prefix string, size int64, expected string, index []byte) (path string, err error) {
	if size < 1 || size > 512<<20 {
		return "", fmt.Errorf("invalid desktop image length")
	}
	tmp, err := os.CreateTemp("/run", "desk93-*.sfs")
	if err != nil {
		return "", err
	}
	defer func() {
		tmp.Close()
		if err != nil {
			os.Remove(tmp.Name())
		}
	}()
	if len(index) != 0 {
		var parts []io.Reader
		for i, left := 0, size; left > 0; i++ {
			part, err := os.Open(fmt.Sprintf("%s.%03d", prefix, i))
			if err != nil {
				return "", err
			}
			defer part.Close()
			want := min(left, int64(16<<20))
			info, err := part.Stat()
			if err != nil || info.Size() != want {
				return "", fmt.Errorf("invalid length for desktop part %d", i)
			}
			parts = append(parts, part)
			left -= want
		}
		reader := io.TeeReader(io.MultiReader(parts...), tmp)
		if err := verifyDesktopBlocks(reader, size, index); err != nil {
			return "", err
		}
		return tmp.Name(), nil
	}
	var dest io.Writer = tmp
	h := sha256.New()
	if expected != "" {
		dest = io.MultiWriter(tmp, h)
	}
	for i := 0; size > 0; i++ {
		part, err := os.Open(fmt.Sprintf("%s.%03d", prefix, i))
		if err != nil {
			return "", err
		}
		want := min(size, int64(16<<20))
		got, err := io.Copy(dest, io.LimitReader(part, want+1))
		part.Close()
		if err != nil {
			return "", err
		}
		if got != want {
			return "", fmt.Errorf("desktop part %d: %d bytes, expected %d", i, got, want)
		}
		size -= got
	}
	if expected != "" && hex.EncodeToString(h.Sum(nil)) != expected {
		return "", fmt.Errorf("desktop layer checksum differs")
	}
	return tmp.Name(), nil
}

// Verify the exact length and every 1 MiB block against the ordered hashes
// embedded by the builder. Only three buffers are live, including the reader.
func verifyDesktopBlocks(f io.Reader, size int64, index []byte) error {
	const block = 1 << 20
	if size < 1 || size > 512<<20 || len(index) != int((size+block-1)/block)*sha256.Size {
		return fmt.Errorf("invalid desktop block index")
	}
	type job struct {
		n    int
		data []byte
	}
	free := make(chan []byte, 3)
	for i := 0; i < cap(free); i++ {
		free <- make([]byte, block)
	}
	jobs := make(chan job, 2)
	var workers sync.WaitGroup
	var mismatch atomic.Bool
	for i := 0; i < 2; i++ {
		workers.Add(1)
		go func() {
			defer workers.Done()
			for j := range jobs {
				h := sha256.Sum256(j.data)
				if !bytes.Equal(h[:], index[j.n*sha256.Size:(j.n+1)*sha256.Size]) {
					mismatch.Store(true)
				}
				free <- j.data[:block]
			}
		}()
	}
	var err error
	for n := 0; size > 0 && !mismatch.Load(); n++ {
		buf := (<-free)[:min(size, int64(block))]
		if _, err = io.ReadFull(f, buf); err != nil {
			break
		}
		jobs <- job{n, buf}
		size -= int64(len(buf))
	}
	close(jobs)
	workers.Wait()
	if err != nil {
		return err
	}
	if mismatch.Load() {
		return fmt.Errorf("desktop block checksum differs")
	}
	var tail [1]byte
	if n, err := f.Read(tail[:]); n != 0 || err != io.EOF {
		return fmt.Errorf("unexpected bytes after desktop image")
	}
	return nil
}

// One SquashFS layer of the desktop, plus the data needed to re-verify it
// in the background once the desktop already runs from it.
type imageCheck struct {
	path      string
	size      int64
	index     []byte // per-1 MiB SHA-256 hashes; empty selects the whole-image digest
	digest    string
	assembled bool // verified byte-exact while being assembled into tmpfs
}

// verify re-checks a layer the desktop already runs from. A pause after
// each 1 MiB block keeps most of the card bandwidth for the session. A bad
// block is reported with a marker file and a log line but no longer stops
// the desktop.
func (c *imageCheck) verify(layer string, boot time.Time) {
	if c.path == "" || c.assembled {
		return
	}
	const block = 1 << 20
	f, err := os.Open(c.path)
	if err != nil {
		log.Printf("stage=desktop.verify-failed layer=%s block=-1 error=%v", layer, err)
		writeVerifyFailed(layer, -1, err)
		return
	}
	defer f.Close()
	fail := func(n int, err error) {
		log.Printf("stage=desktop.verify-failed layer=%s block=%d error=%v", layer, n, err)
		writeVerifyFailed(layer, n, err)
	}
	if len(c.index) != 0 {
		if c.size < 1 || c.size > 512<<20 || len(c.index) != int((c.size+block-1)/block)*sha256.Size {
			fail(0, fmt.Errorf("invalid %s block index", layer))
			return
		}
		buf := make([]byte, block)
		for n := 0; c.size > 0; n++ {
			part := buf[:min(c.size, int64(block))]
			if _, err := f.ReadAt(part, int64(n)*block); err != nil {
				fail(n, err)
				return
			}
			if sum := sha256.Sum256(part); !bytes.Equal(sum[:], c.index[n*sha256.Size:(n+1)*sha256.Size]) {
				fail(n, fmt.Errorf("block checksum differs"))
				return
			}
			c.size -= int64(len(part))
			time.Sleep(4 * time.Millisecond)
		}
	} else {
		if len(c.digest) != 64 {
			fail(0, fmt.Errorf("no verification data for %s", layer))
			return
		}
		h := sha256.New()
		buf := make([]byte, block)
		for n := 0; ; n++ {
			got, err := f.ReadAt(buf, int64(n)*block)
			if got > 0 {
				h.Write(buf[:got])
			}
			if err == io.EOF {
				break
			}
			if err != nil {
				fail(n, err)
				return
			}
			time.Sleep(4 * time.Millisecond)
		}
		if hex.EncodeToString(h.Sum(nil)) != c.digest {
			fail(0, fmt.Errorf("image checksum differs"))
			return
		}
	}
	log.Printf("stage=desktop.image-verified layer=%s elapsed=%s", layer, time.Since(boot))
}

// The camera-menu renderer can draw a corruption banner when this marker
// appears; the desktop itself keeps running.
func writeVerifyFailed(layer string, block int, err error) {
	os.MkdirAll("/run/z50-x", 0755)
	f, e := os.Create("/run/z50-x/verify-failed")
	if e != nil {
		return
	}
	fmt.Fprintf(f, "layer=%s block=%d %v\n", layer, block, err)
	f.Close()
}

// mediaLayer locates the applications layer for mount.sh. MEDIA3D.SFS is
// the layer as one SquashFS file straight from the card; older cards carry
// five numbered parts, which are still assembled and verified in tmpfs.
// With neither present after mount the desktop starts without
// the apps layer.
func mediaLayer(boot time.Time) (imageCheck, error) {
	digest, err := os.ReadFile("/etc/z50-desktop/media.sha256")
	if os.IsNotExist(err) {
		return imageCheck{}, nil
	}
	if err != nil {
		return imageCheck{}, err
	}
	expected := strings.TrimSpace(string(digest))
	size, err := strconv.ParseInt(read("/etc/z50-desktop/media.bytes"), 10, 64)
	if err != nil || len(expected) != 64 {
		return imageCheck{}, fmt.Errorf("invalid media layer metadata")
	}
	index, err := os.ReadFile("/etc/z50-desktop/media.blocks")
	if err != nil && !os.IsNotExist(err) {
		return imageCheck{}, err
	}
	prefix := "/run/z50-log/M" + strings.ToUpper(expected[:7])
	const single = "/run/z50-log/MEDIA3D.SFS"
	if info, e := os.Stat(single); e == nil && info.Size() == size {
		return imageCheck{path: single, size: size, index: index, digest: expected}, nil
	}
	path, err := assembleDesktop(prefix, size, expected, index)
	if err == nil {
		log.Printf("stage=desktop.media-ready elapsed=%s", time.Since(boot))
		return imageCheck{path: path, size: size, index: index, digest: expected, assembled: true}, nil
	}
	if _, e := os.Stat(prefix + ".000"); os.IsNotExist(e) {
		log.Printf("stage=desktop.media-absent elapsed=%s", time.Since(boot))
		return imageCheck{}, nil
	}
	return imageCheck{}, fmt.Errorf("assemble media layer: %w", err)
}

// memMonitor keeps the memory headroom in the boot journal, which the
// collection scripts copy off the camera.
func memMonitor() {
	for {
		avail, committed := -1, -1
		if b, err := os.ReadFile("/proc/meminfo"); err == nil {
			for _, line := range strings.Split(string(b), "\n") {
				if f := strings.Fields(line); len(f) >= 2 {
					switch f[0] {
					case "MemAvailable:":
						avail, _ = strconv.Atoi(f[1])
					case "Committed_AS:":
						committed, _ = strconv.Atoi(f[1])
					}
				}
			}
		}
		log.Printf("stage=mem MemAvailable=%d Committed_AS=%d", avail, committed)
		time.Sleep(60 * time.Second)
	}
}

func startXDesktop() error {
	go memMonitor()
	boot := time.Now()
	expected := read("/etc/z50-desktop/image.sha256")
	if len(expected) != 64 {
		return nil
	}
	path := "/run/z50-log/DESK3D.SFS"
	if strings.Contains(read("/proc/cmdline"), "z50.desktop_test=1") {
		path = "/dev/vda"
	}
	var f *os.File
	var base imageCheck
	var err error
	prefix := "/run/z50-log/X" + strings.ToUpper(expected[:7])
	// mountLogCard has finished. A missing file cannot become available
	// through another mount retry. Only the virtio test device can be late.
	if path == "/dev/vda" {
		for i := 0; i < 200; i++ {
			if _, e := os.Stat(path); !os.IsNotExist(e) {
				break
			}
			time.Sleep(50 * time.Millisecond)
		}
	} else if _, e := os.Stat(path); os.IsNotExist(e) {
		if _, e := os.Stat(prefix + ".000"); os.IsNotExist(e) {
			return fmt.Errorf("desktop layer absent: %s", path)
		}
		size, e := strconv.ParseInt(read("/etc/z50-desktop/image.bytes"), 10, 64)
		if e != nil {
			return e
		}
		index, e := os.ReadFile("/etc/z50-desktop/image.blocks")
		if e != nil && !os.IsNotExist(e) {
			return e
		}
		if path, e = assembleDesktop(prefix, size, expected, index); e != nil {
			return e
		}
		defer os.Remove(path)
		base.assembled = true
	}
	if f, err = os.Open(path); err != nil {
		return err
	}
	bootStep.Store(1)
	log.Printf("stage=desktop.base-open elapsed=%s assembled=%t", time.Since(boot), base.assembled)
	var super [12]byte
	if path != "/dev/vda" {
		info, statErr := f.Stat()
		expectedBytes, sizeErr := strconv.ParseInt(read("/etc/z50-desktop/image.bytes"), 10, 64)
		if statErr != nil || sizeErr != nil || info.Size() != expectedBytes {
			f.Close()
			return fmt.Errorf("invalid desktop layer size: %s", path)
		}
	}
	if _, err := f.ReadAt(super[:], 0); err != nil {
		f.Close()
		return err
	}
	f.Close()
	base.path = path
	if !base.assembled {
		base.size, err = strconv.ParseInt(read("/etc/z50-desktop/image.bytes"), 10, 64)
		if err != nil {
			return err
		}
		base.index, err = os.ReadFile("/etc/z50-desktop/image.blocks")
		if err != nil && !os.IsNotExist(err) {
			return err
		}
		if len(base.index) == 0 {
			base.digest = expected
		}
	}
	// A camera boot can start at the Unix epoch. Use the SquashFS creation
	// time of the superblock magic as a lower bound until the Wi-Fi
	// connection can set the clock via NTP.
	if string(super[:4]) != "hsqs" {
		return fmt.Errorf("bad SquashFS magic: %s", path)
	}
	built := time.Unix(int64(binary.LittleEndian.Uint32(super[8:12])), 0)
	if time.Now().Before(built) {
		tv := syscall.NsecToTimeval(built.UnixNano())
		if err := syscall.Settimeofday(&tv); err != nil {
			log.Print(err)
		}
	}
	// A regular card boot uses both LZ4 layers directly. Full background
	// hashing is optional; the installer checks both files after copying.
	media, err := mediaLayer(boot)
	if err != nil {
		return err
	}
	if err := unpackTools("apps", "APPS4Z.BIN"); err != nil {
		log.Printf("stage=apps.unavailable error=%v", err)
	}
	mountArgs := []string{"sh", "/etc/z50-desktop/mount.sh", path}
	if err := checkHomeImage("/run/z50-log/Z50LINUX/HOME95.IMG"); err != nil {
		log.Printf("stage=desktop.home-skip error=%v", err)
		if err := os.WriteFile("/run/z50-home-skip", nil, 0600); err != nil {
			return err
		}
	}
	if media.path != "" {
		if media.assembled {
			defer os.Remove(media.path)
		}
		mountArgs = append(mountArgs, media.path)
	}
	cmd := exec.Command("/bin/busybox", mountArgs...)
	log.Print("stage=desktop.mount-begin")
	powerGate.Lock()
	if powerScreen.Load() != 0 {
		powerGate.Unlock()
		return fmt.Errorf("shutdown started")
	}
	out, err := cmd.CombinedOutput()
	powerGate.Unlock()
	if err != nil {
		return fmt.Errorf("mount desktop: %w: %s", err, out)
	}
	if len(out) != 0 {
		log.Print(strings.TrimSpace(string(out)))
	}
	bootStep.Store(2)
	log.Printf("stage=desktop.mount-ready elapsed=%s", time.Since(boot))
	// Overlap SD/loop setup with panel startup. Keep the actual X session
	// behind the splash, with the same LCD timeout as before.
	if isZ50() && xStarting.Load() {
		select {
		case <-firstFrame:
		case <-time.After(12 * time.Second):
			log.Print("stage=desktop.first-frame-timeout")
		}
	}
	go func() {
		if err := xControl(); err != nil {
			log.Print("desktop Wi-Fi: ", err)
		}
	}()
	go func() {
		var prev string
		for {
			b, err := os.ReadFile("/etc/resolv.conf")
			if err == nil && string(b) != prev {
				dst := xRoot + "/run/net/resolv.conf"
				if os.WriteFile(dst+".tmp", b, 0644) == nil && os.Rename(dst+".tmp", dst) == nil {
					prev = string(b)
				}
			}
			time.Sleep(time.Second)
		}
	}()
	cmd = exec.Command("/proc/self/exe", "desktop-session")
	cmd.SysProcAttr = &syscall.SysProcAttr{Cloneflags: syscall.CLONE_NEWNS}
	cmd.Stdout = os.Stdout
	cmd.Stderr = os.Stderr
	powerGate.Lock()
	if powerScreen.Load() != 0 {
		powerGate.Unlock()
		return fmt.Errorf("shutdown started")
	}
	startErr := cmd.Start()
	powerGate.Unlock()
	if startErr != nil {
		return startErr
	}
	// Background SHA-256 of ~285 MiB SquashFS images saturates SD and both
	// 400 MHz A7 cores for 90-150 s during/after boot. Opt-in via z50.verify=1.
	if strings.Contains(read("/proc/cmdline"), "z50.verify=1") {
		go base.verify("base", boot)
		go media.verify("media", boot)
	}
	done := make(chan error, 1)
	go func() { done <- cmd.Wait() }()
	var frame *xFrame
	for i := 0; i < 3000; i++ {
		select {
		case err := <-done:
			return fmt.Errorf("desktop session ended: %v", err)
		default:
		}
		if frame == nil {
			frame, err = openXFrame(xRuntime + "/Xvfb_screen0")
		}
		if frame != nil {
			fd, e := syscall.Open(xRuntime+"/pointer", syscall.O_WRONLY|syscall.O_NONBLOCK|syscall.O_CLOEXEC, 0)
			if e == nil {
				frame.input = os.NewFile(uintptr(fd), "X pointer")
				break
			}
			err = e
		}
		time.Sleep(50 * time.Millisecond)
	}
	if frame == nil || frame.input == nil {
		return fmt.Errorf("X display startup: %w", err)
	}
	bootStep.Store(3)
	log.Printf("stage=desktop.x-input-open elapsed=%s", time.Since(boot))
	readyDeadline := time.After(2 * time.Minute)
	for {
		_, wmErr := os.Stat(xRuntime + "/wm-ready")
		_, inputErr := os.Stat(xRuntime + "/input-ready")
		if wmErr == nil && inputErr == nil {
			break
		}
		select {
		case <-done:
			frame.input.Close()
			syscall.Munmap(frame.mapped)
			return fmt.Errorf("desktop session exited before input was ready")
		case <-readyDeadline:
			cmd.Process.Kill()
			frame.input.Close()
			syscall.Munmap(frame.mapped)
			return fmt.Errorf("desktop readiness timed out: jwm=%v input=%v", wmErr, inputErr)
		case <-time.After(50 * time.Millisecond):
		}
	}
	frame.damage, _ = os.Open(xRuntime + "/damage")
	if frame.damage != nil {
		if info, e := frame.damage.Stat(); e == nil {
			frame.damageRing = !legacyDamageFile(info.Size())
		}
	}
	bootStep.Store(4)
	if isZ50() {
		go serveSpeaker31()
		go func() {
			if err := serveMovies("/etc/z50-desktop/movie"); err != nil {
				log.Printf("stage=video.failed error=%v", err)
			}
		}()
	}
	xFrames <- frame
	xAvailable.Store(true)
	xVisible.Store(true)
	xStarting.Store(false)
	if isZ50() {
		go func() {
			if err := snesServer(); err != nil {
				log.Printf("stage=snes27.unavailable err=%v", err)
			}
		}()
		go func() {
			if err := videoPlaneServer(); err != nil {
				log.Printf("video output: %v", err)
			}
		}()
	}
	log.Printf("stage=desktop.x11-ready elapsed=%s", time.Since(boot))
	for {
		select {
		case err := <-done:
			xVisible.Store(false)
			xAvailable.Store(false)
			return fmt.Errorf("desktop session ended: %v", err)
		case <-time.After(500 * time.Millisecond):
			if os.Remove(xRuntime+"/camera-menu") == nil {
				xVisible.Store(false)
			}
		}
	}
}

func xControl() error {
	path := xRoot + "/run/z50-control/socket"
	ln, err := net.Listen("unix", path)
	if err != nil {
		return err
	}
	defer ln.Close()
	if err = os.Chown(path, 0, 1000); err != nil {
		return err
	}
	if err = os.Chmod(path, 0660); err != nil {
		return err
	}
	for {
		conn, err := ln.Accept()
		if err != nil {
			return err
		}
		func() {
			defer conn.Close()
			conn.SetDeadline(time.Now().Add(100 * time.Second))
			var req struct{ Action, SSID, NetworkID, Password string }
			if json.NewDecoder(io.LimitReader(conn, 2048)).Decode(&req) != nil {
				return
			}
			reply := map[string]any{}
			if req.Action == "bluetooth" {
				if err := startDesktopBluetooth(); err != nil {
					reply["error"] = err.Error()
				}
				json.NewEncoder(conn).Encode(reply)
				return
			}
			wifiLock.Lock()
			defer wifiLock.Unlock()
			var out bytes.Buffer
			var e error
			switch req.Action {
			case "scan":
				e = wifiClient(&out, "scan")
				var ssids []string
				var ids []string
				seen := map[string]bool{}
				for _, line := range strings.Split(out.String(), "\n") {
					i := strings.Index(line, "\"")
					if i < 0 {
						continue
					}
					s, err := strconv.Unquote(line[i:])
					if err == nil && s != "" && !seen[s] {
						title := s
						if !utf8.ValidString(s) || strings.IndexFunc(s, unicode.IsControl) >= 0 {
							title = strconv.QuoteToASCII(s)
						}
						ssids = append(ssids, title)
						ids = append(ids, hex.EncodeToString([]byte(s)))
						seen[s] = true
					}
				}
				reply["networks"] = append([]string{}, ssids...)
				reply["ids"] = ids
				reply["message"] = fmt.Sprintf("%d networks", len(ssids))
			case "join":
				if req.NetworkID != "" {
					var raw []byte
					raw, e = hex.DecodeString(req.NetworkID)
					req.SSID = string(raw)
				}
				if e == nil {
					e = writeXProfile(req.SSID, req.Password)
				}
				if e == nil {
					e = wifiClient(&out, "join")
				}
				reply["message"] = strings.TrimSpace(out.String())
				if e == nil {
					go func() { _ = exec.Command("/bin/busybox", "ntpd", "-q", "-n", "-p", "pool.ntp.org").Run() }()
				}
			default:
				e = fmt.Errorf("unknown action")
			}
			if e != nil {
				reply["message"] = e.Error()
			}
			json.NewEncoder(conn).Encode(reply)
		}()
	}
}

func startDesktopBluetooth() error {
	if _, err := os.Stat(xRoot + "/opt/z50/bluetoothd"); err != nil {
		return fmt.Errorf("Bluetooth desktop package unavailable: %w", err)
	}
	if isZ50() && !btAttached() {
		if err := btTurnOn(); err != nil {
			return err
		}
	}
	chroot := func(args ...string) *exec.Cmd {
		return exec.Command("/bin/busybox", append([]string{"chroot", xRoot}, args...)...)
	}
	if _, err := os.Stat(xRoot + "/run/dbus/system_bus_socket"); os.IsNotExist(err) {
		if out, err := chroot("/usr/bin/dbus-daemon", "--config-file=/etc/bluetooth/bus.conf", "--fork", "--nopidfile").CombinedOutput(); err != nil {
			return fmt.Errorf("Bluetooth D-Bus: %w: %s", err, out)
		}
	}
	// bluetoothd daemonizes after initialization. Query its actual D-Bus name
	// on every launch so closing the settings window leaves input connected.
	hasOwner := func() bool {
		out, err := chroot("/usr/bin/dbus-send", "--system", "--reply-timeout=2000", "--print-reply", "--dest=org.freedesktop.DBus", "/", "org.freedesktop.DBus.NameHasOwner", "string:org.bluez").Output()
		return err == nil && strings.Contains(string(out), "boolean true")
	}
	if !hasOwner() {
		powerGate.Lock()
		defer powerGate.Unlock()
		if powerScreen.Load() != 0 {
			return fmt.Errorf("shutdown started")
		}
		if out, err := exec.Command("/bin/busybox", "sh", "/etc/z50-desktop/bluetooth-store.sh").CombinedOutput(); err != nil {
			return fmt.Errorf("Bluetooth pairing storage: %w: %s", err, out)
		}
		cmd := chroot("/opt/z50/bluetoothd", "--nodetach", "--noplugin=sap")
		const path = "/run/z50-bluetoothd.log"
		f, err := os.OpenFile(path, os.O_CREATE|os.O_TRUNC|os.O_WRONLY, 0600)
		if err != nil {
			return err
		}
		cmd.Stdout, cmd.Stderr = f, f
		err = cmd.Start()
		f.Close()
		if err != nil {
			return err
		}
		done := make(chan error, 1)
		go func() { done <- cmd.Wait() }()
		deadline := time.Now().Add(25 * time.Second)
		for !hasOwner() {
			select {
			case err := <-done:
				return fmt.Errorf("bluetoothd exited (%v): %s", err, read(path))
			case <-time.After(250 * time.Millisecond):
			}
			if time.Now().After(deadline) {
				cmd.Process.Kill()
				return fmt.Errorf("bluetoothd startup timed out: %s", read(path))
			}
		}
	}
	return nil
}

func writeXProfile(ssid, pass string) error {
	if len(ssid) < 1 || len(ssid) > 32 {
		return fmt.Errorf("SSID must be 1–32 bytes")
	}
	var key []byte
	var err error
	if len(pass) == 64 {
		key, err = hex.DecodeString(pass)
	} else if len(pass) >= 8 && len(pass) <= 63 {
		key, err = pbkdf2.Key(sha1.New, pass, []byte(ssid), 4096, 32)
	} else {
		return fmt.Errorf("WPA2 password must be 8–63 bytes or 64 hex digits")
	}
	if err != nil {
		return fmt.Errorf("invalid WPA2 key")
	}
	cfg := fmt.Sprintf("ctrl_interface=%s\nnetwork={\n ssid=%x\n scan_ssid=1\n key_mgmt=WPA-PSK\n proto=RSN\n psk=%x\n}\n", wifiDir, ssid, key)
	if err := os.MkdirAll(wifiDir, 0700); err != nil {
		return err
	}
	name := wifiDir + "/network.conf"
	if err := os.WriteFile(name+".new", []byte(cfg), 0600); err != nil {
		return err
	}
	return os.Rename(name+".new", name)
}

// Only reject definite errors. A powered-off, non-journaled ext2 volume
// normally lacks EXT2_VALID_FS until unmounted. That alone is not damage.
func checkHomeImage(path string) error {
	f, err := os.Open(path)
	if os.IsNotExist(err) {
		return nil
	}
	if err != nil {
		return err
	}
	defer f.Close()
	var super [64]byte
	if _, err := f.ReadAt(super[:], 1024); err != nil {
		return err
	}
	if binary.LittleEndian.Uint16(super[56:]) != 0xef53 {
		return fmt.Errorf("bad ext magic")
	}
	if binary.LittleEndian.Uint16(super[58:])&2 != 0 {
		return fmt.Errorf("ext filesystem flagged errors; offline e2fsck required")
	}
	return nil
}
