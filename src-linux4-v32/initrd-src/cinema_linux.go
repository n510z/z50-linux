package main

import (
	"bufio"
	"fmt"
	"io"
	"log"
	"net"
	"os"
	"os/exec"
	"path/filepath"
	"strconv"
	"strings"
	"syscall"
	"time"
)

// Only camera media visible in the read-only card view, never arbitrary
// commands or device paths. Serialize the hardware across all clients.
func movieRequest(line string) (string, string, bool) {
	ms, rel, ok := strings.Cut(line, " ")
	n, err := strconv.Atoi(ms)
	if !ok || err != nil || n < 0 || n > 86400000 || !strings.HasPrefix(rel, "/media/Card/") {
		return "", "", false
	}
	rel = strings.TrimPrefix(rel, "/media/Card/")
	ext := strings.ToLower(filepath.Ext(rel))
	if !filepath.IsLocal(rel) || filepath.Clean(rel) != rel || strings.ContainsAny(rel, "\x00\r\n\\") || (ext != ".mov" && ext != ".mp4") {
		return "", "", false
	}
	if strings.Contains(rel, "/") && !strings.HasPrefix(rel, "DCIM/") {
		return "", "", false
	}
	return strconv.Itoa(n), filepath.Join("/run/z50-log", rel), true
}

// A long SD read or decoder timeout may outlive the previous progress
// message's deadline. Each line, including the final result, gets its own.
func writeMovieLine(conn net.Conn, line string) error {
	if err := conn.SetWriteDeadline(time.Now().Add(2 * time.Second)); err != nil {
		return err
	}
	_, err := fmt.Fprintln(conn, line)
	return err
}

func serveMovies(binary string) error {
	path := "/run/z50-x/root/run/z50-control/movie"
	ln, e := net.Listen("unix", path)
	if e != nil {
		return e
	}
	defer ln.Close()
	if e = os.Chown(path, 0, 1000); e != nil {
		return e
	}
	if e = os.Chmod(path, 0660); e != nil {
		return e
	}
	for {
		conn, e := ln.Accept()
		if e != nil {
			return e
		}
		func() {
			defer conn.Close()
			disconnected := false
			send := func(line string) {
				if disconnected {
					return
				}
				if err := writeMovieLine(conn, line); err != nil {
					log.Printf("stage=movie.reply error=%v", err)
					disconnected = true
					conn.Close() // let the control goroutine terminate the child
				}
			}
			conn.SetReadDeadline(time.Now().Add(3 * time.Second))
			r := bufio.NewReader(io.LimitReader(conn, 4096))
			line, err := r.ReadString('\n')
			ms, path, ok := movieRequest(strings.TrimSuffix(line, "\n"))
			if err != nil || !ok {
				send("ERROR")
				return
			}
			conn.SetReadDeadline(time.Time{})
			movieWaiting29.Store(true)
			lcdOwner29.Lock()
			defer lcdOwner29.Unlock()
			defer movieWaiting29.Store(false)
			cmd := exec.Command(binary, "-movie", "-show", "-overlay", "-seek", ms, "-file", path)
			control, err := cmd.StdinPipe()
			if err != nil {
				send("ERROR")
				return
			}
			stdout, err := cmd.StdoutPipe()
			if err != nil {
				send("ERROR")
				return
			}
			if err = cmd.Start(); err != nil {
				send("ERROR")
				return
			}
			go func() {
				defer control.Close()
				for {
					b, err := r.ReadByte()
					if err != nil {
						cmd.Process.Signal(syscall.SIGTERM)
						return
					}
					if b == 'P' || b == 'R' || b == 'H' || b == 'V' {
						if _, err := control.Write([]byte{b}); err != nil {
							return
						}
					}
				}
			}()
			// Drain even after disconnect so SIGPIPE cannot bypass LCD restore.
			reason := "ERROR"
			scanner := bufio.NewScanner(stdout)
			for scanner.Scan() {
				s := scanner.Text()
				switch s {
				case "TIMEOUT", "LIMIT", "FORMAT", "BUSY", "FAILED":
					reason = s
				}
				if strings.HasPrefix(s, "shown=") || strings.HasPrefix(s, "outputs=") || strings.HasPrefix(s, "MATRIX ") || strings.HasPrefix(s, "DISPLAY ") || strings.HasPrefix(s, "CODEC ") {
					log.Printf("stage=movie.stats %s", s)
				}
				if strings.HasPrefix(s, "TOTAL ") || strings.HasPrefix(s, "POS ") || strings.HasPrefix(s, "FPS ") {
					send(s)
				}
			}
			if cmd.Wait() != nil {
				log.Printf("stage=movie.stop error=%s", reason)
				send(reason)
			} else {
				log.Print("stage=movie.stop complete")
				send("END")
			}
		}()
	}
}
