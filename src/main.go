package main

import (
	"crypto/rand"
	_ "embed"
	"encoding/json"
	"fmt"
	"net"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"sync"
	"sync/atomic"
	"time"
)

//go:embed ui.html
var ui []byte
var mu sync.Mutex
var saves string

type progress map[string]bool

func load() (progress, error) {
	p := progress{}
	raw, e := os.ReadFile(saves)
	if os.IsNotExist(e) {
		return p, nil
	}
	if e != nil {
		return nil, e
	}
	if json.Unmarshal(raw, &p) != nil || p == nil {
		return nil, fmt.Errorf("进度文件格式异常，原文件已保留。请检查 %s", saves)
	}
	return p, nil
}
func save(p progress) error {
	return writeJSON(saves, p)
}

func writeJSON(path string, value any) error {
	if err := os.MkdirAll(filepath.Dir(path), 0700); err != nil {
		return err
	}
	f, e := os.CreateTemp(filepath.Dir(path), "pending-*.json")
	if e != nil {
		return e
	}
	defer os.Remove(f.Name())
	err := json.NewEncoder(f).Encode(value)
	if err == nil {
		err = f.Sync()
	}
	if e = f.Close(); err != nil {
		return err
	}
	if e != nil {
		return e
	}
	return os.Rename(f.Name(), path)
}

type layoutSettings struct {
	Columns int `json:"columns"`
}

func (layout layoutSettings) valid() bool {
	return layout.Columns >= 1 && layout.Columns <= 6
}

func readLayout(path string) layoutSettings {
	var layout layoutSettings
	raw, err := os.ReadFile(path)
	if err == nil && json.Unmarshal(raw, &layout) == nil && layout.valid() {
		return layout
	}
	return layoutSettings{Columns: 3}
}
func launch(addr string) error {
	if runtime.GOOS != "windows" {
		fmt.Println(addr)
		return nil
	}
	for _, browser := range []string{"Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"} {
		for _, env := range []string{"ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"} {
			if path := os.Getenv(env); path != "" {
				exe := filepath.Join(path, browser)
				if _, e := os.Stat(exe); e == nil {
					if exec.Command(exe, "--app="+addr, "--window-size=1190,860").Start() == nil {
						return nil
					}
				}
			}
		}
	}
	return exec.Command(filepath.Join(os.Getenv("SystemRoot"), "System32", "rundll32.exe"), "url.dll,FileProtocolHandler", addr).Start()
}
func run() error {
	path, err := os.Executable()
	if err != nil {
		return err
	}
	root := filepath.Dir(path)
	home, err := os.UserConfigDir()
	if err != nil {
		return err
	}
	saves = filepath.Join(home, "StarAtlas", "collection.json")
	layoutPath := filepath.Join(filepath.Dir(saves), "layout.json")
	l, err := net.Listen("tcp4", "127.0.0.1:0")
	if err != nil {
		return err
	}
	defer l.Close()
	base := "http://" + l.Addr().String()
	prefix := "/" + rand.Text() + "/"
	var live atomic.Int32
	var last atomic.Int64
	last.Store(time.Now().Unix())
	server := &http.Server{ReadHeaderTimeout: 5 * time.Second, ReadTimeout: 10 * time.Second, MaxHeaderBytes: 16384}
	server.Handler = http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("X-Content-Type-Options", "nosniff")
		w.Header().Set("Referrer-Policy", "no-referrer")
		w.Header().Set("Content-Security-Policy", "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'")
		w.Header().Set("Cache-Control", "no-store")
		if r.Host != l.Addr().String() || !strings.HasPrefix(r.URL.Path, prefix) || (r.Header.Get("Origin") != "" && r.Header.Get("Origin") != base) {
			http.NotFound(w, r)
			return
		}
		key := strings.TrimPrefix(r.URL.Path, prefix)
		switch key {
		case "":
			w.Header().Set("Content-Type", "text/html; charset=utf-8")
			w.Write(ui)
		case "alive":
			live.Add(1)
			defer func() { last.Store(time.Now().Unix()); live.Add(-1) }()
			w.Header().Set("Content-Type", "text/event-stream")
			tick := time.NewTicker(15 * time.Second)
			defer tick.Stop()
			for {
				if _, e := fmt.Fprint(w, "data: ok\n\n"); e != nil {
					return
				}
				w.(http.Flusher).Flush()
				select {
				case <-r.Context().Done():
					return
				case <-tick.C:
				}
			}
		case "load", "mark":
			mu.Lock()
			defer mu.Unlock()
			p, e := load()
			if e != nil {
				http.Error(w, e.Error(), 500)
				return
			}
			if key == "load" {
				rows, er := books(root)
				if er != nil {
					http.Error(w, er.Error(), 400)
					return
				}
				w.Header().Set("Content-Type", "application/json")
				json.NewEncoder(w).Encode(map[string]any{"rows": rows, "marks": p, "layout": readLayout(layoutPath)})
				return
			}
			var m struct {
				ID   string
				Done bool
			}
			if r.Method != "POST" || r.Header.Get("Origin") != base || r.Header.Get("Content-Type") != "application/json" || json.NewDecoder(http.MaxBytesReader(w, r.Body, 1024)).Decode(&m) != nil || !idForm.MatchString(m.ID) {
				http.Error(w, "请重新打开图鉴", 400)
				return
			}
			if m.Done {
				p[m.ID] = true
			} else {
				delete(p, m.ID)
			}
			if e = save(p); e != nil {
				http.Error(w, "无法保存收集进度。"+e.Error(), 500)
				return
			}
			w.Header().Set("Content-Type", "application/json")
			json.NewEncoder(w).Encode(p)
		case "layout":
			var layout layoutSettings
			if r.Method != http.MethodPost || r.Header.Get("Origin") != base || r.Header.Get("Content-Type") != "application/json" ||
				json.NewDecoder(http.MaxBytesReader(w, r.Body, 1024)).Decode(&layout) != nil || !layout.valid() {
				http.Error(w, "每行卡片数量须为 1 至 6", http.StatusBadRequest)
				return
			}
			mu.Lock()
			err := writeJSON(layoutPath, layout)
			mu.Unlock()
			if err != nil {
				http.Error(w, "无法保存显示设置", http.StatusInternalServerError)
				return
			}
			w.Header().Set("Content-Type", "application/json")
			json.NewEncoder(w).Encode(layout)
		default:
			if strings.HasPrefix(key, "images/") && strings.HasSuffix(key, ".png") && idForm.MatchString(strings.TrimSuffix(strings.TrimPrefix(key, "images/"), ".png")) {
				w.Header().Set("Cache-Control", "private, max-age=1800")
				w.Header().Set("Content-Type", "image/png")
				http.ServeFile(w, r, filepath.Join(root, key))
				return
			}
			http.NotFound(w, r)
		}
	})
	go func() {
		for range time.Tick(2 * time.Second) {
			if live.Load() == 0 && time.Now().Unix()-last.Load() > 30 {
				server.Close()
				return
			}
		}
	}()
	if err = launch(base + prefix); err != nil {
		return err
	}
	err = server.Serve(l)
	if err == http.ErrServerClosed {
		return nil
	}
	return err
}
func main() {
	if err := run(); err != nil {
		fmt.Println(err)
		if runtime.GOOS == "windows" {
			exe, _ := os.Executable()
			os.WriteFile(filepath.Join(filepath.Dir(exe), "启动错误.txt"), []byte(err.Error()), 0600)
		}
	}
}
