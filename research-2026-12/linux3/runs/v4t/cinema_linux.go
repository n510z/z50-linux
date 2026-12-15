package main

import (
	"bufio"
	"fmt"
	"io"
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
			conn.SetReadDeadline(time.Now().Add(3 * time.Second))
			r := bufio.NewReader(io.LimitReader(conn, 4096))
			line, err := r.ReadString('\n')
			ms, path, ok := movieRequest(strings.TrimSuffix(line, "\n"))
			if err != nil || !ok {
				fmt.Fprintln(conn, "ERROR")
				return
			}
			conn.SetReadDeadline(time.Time{})
			cmd := exec.Command(binary, "-movie", "-show", "-overlay", "-seek", ms, "-file", path)
			control, err := cmd.StdinPipe()
			if err != nil {
				return
			}
			stdout, err := cmd.StdoutPipe()
			if err != nil {
				return
			}
			if err = cmd.Start(); err != nil {
				fmt.Fprintln(conn, "ERROR")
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
			scanner := bufio.NewScanner(stdout)
			for scanner.Scan() {
				s := scanner.Text()
				if strings.HasPrefix(s, "TOTAL ") || strings.HasPrefix(s, "POS ") {
					conn.SetWriteDeadline(time.Now().Add(2 * time.Second))
					fmt.Fprintln(conn, s)
				}
			}
			if cmd.Wait() != nil {
				fmt.Fprintln(conn, "ERROR")
			} else {
				fmt.Fprintln(conn, "END")
			}
		}()
	}
}
