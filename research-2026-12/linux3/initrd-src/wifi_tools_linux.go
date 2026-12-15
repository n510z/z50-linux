package main

import (
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"os"
	"time"
)

type wifiManifest struct {
	SHA256 string
	Files  []struct {
		Path string
		Size int
	}
}

// Serialized by wifiLock. Paths and digest come exclusively from initramfs.
// Hash the very same bytes that will be written, before creating any files.
var wifiToolsReady bool

func prepareWiFiTools() error {
	if wifiToolsReady {
		return nil
	}
	if err := unpackTools("wifi", "WIFI4V.BIN"); err != nil {
		return err
	}
	wifiToolsReady = true
	return nil
}

func unpackTools(kind, name string) error {
	start := time.Now()
	meta, err := os.ReadFile("/etc/z50-desktop/" + kind + "-manifest")
	if err != nil {
		return err
	}
	var m wifiManifest
	if err = json.Unmarshal(meta, &m); err != nil {
		return err
	}
	f, err := os.Open("/run/z50-log/" + name)
	if err != nil {
		return err
	}
	defer f.Close()
	size := 0
	for _, file := range m.Files {
		if file.Size <= 0 || file.Size > 4000000 || size+file.Size > 18000000 {
			return fmt.Errorf("invalid manifest")
		}
		size += file.Size
	}
	info, err := f.Stat()
	if err != nil || !info.Mode().IsRegular() || info.Size() != int64(size) || size == 0 {
		return fmt.Errorf("invalid %s size", name)
	}
	data := make([]byte, size)
	if _, err = io.ReadFull(f, data); err != nil {
		return err
	}
	if fmt.Sprintf("%x", sha256.Sum256(data)) != m.SHA256 {
		return fmt.Errorf("%s checksum", name)
	}
	for _, file := range m.Files {
		tmp := file.Path + ".part"
		if err = os.WriteFile(tmp, data[:file.Size], 0755); err != nil {
			return err
		}
		if err = os.Rename(tmp, file.Path); err != nil {
			return err
		}
		data = data[file.Size:]
	}
	log.Printf("stage=%s.tools elapsed=%s", kind, time.Since(start))
	return nil
}
