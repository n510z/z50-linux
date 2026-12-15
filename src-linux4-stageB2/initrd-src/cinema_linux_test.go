package main

import (
	"bufio"
	"errors"
	"net"
	"os"
	"testing"
	"time"
)

func TestLateMovieReply(t *testing.T) {
	server, client := net.Pipe()
	defer server.Close()
	defer client.Close()
	if err := client.SetReadDeadline(time.Now().Add(5 * time.Second)); err != nil {
		t.Fatal(err)
	}
	in := bufio.NewReader(client)
	for _, line := range []string{"TOTAL 76676 0", "TIMEOUT", "END"} {
		// Simulate a long SD read between updates without a real sleep.
		if err := server.SetWriteDeadline(time.Now().Add(-time.Second)); err != nil {
			t.Fatal(err)
		}
		if _, err := server.Write([]byte("stale")); !errors.Is(err, os.ErrDeadlineExceeded) {
			t.Fatalf("expected old write to fail, got %v", err)
		}
		result := make(chan error, 1)
		go func(s string) { result <- writeMovieLine(server, s) }(line)
		got, err := in.ReadString('\n')
		if err != nil || got != line+"\n" {
			t.Fatalf("want %q got %q err=%v", line, got, err)
		}
		if err := <-result; err != nil {
			t.Fatal(err)
		}
	}
	client.Close()
	if err := writeMovieLine(server, "END"); err == nil {
		t.Fatal("missed disconnect")
	}
}
