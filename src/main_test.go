package main

import (
	"os"
	"path/filepath"
	"testing"
)

func TestCatalog(t *testing.T) {
	groups, e := books("..")
	if e != nil {
		t.Fatal(e)
	}
	for j, g := range groups {
		ids := map[string]bool{}
		for _, r := range g {
			if _, err := os.Stat(filepath.Join("..", "images", r[8]+".png")); err != nil {
				t.Fatal(err)
			}
			if ids[r[9]] {
				t.Errorf("图鉴顺序重复 %d %s", j, r[9])
			}
			ids[r[9]] = true
		}
	}
}
func TestSave(t *testing.T) {
	saves = filepath.Join(t.TempDir(), "collection.json")
	p, e := load()
	if e != nil || len(p) > 0 {
		t.Fatal(e)
	}
	p["41104"] = true
	if e = save(p); e != nil {
		t.Fatal(e)
	}
	p, e = load()
	if e != nil || !p["41104"] {
		t.Fatal("存档读取失败")
	}
	delete(p, "41104")
	if e = save(p); e != nil {
		t.Fatal(e)
	}
	p, e = load()
	if e != nil || len(p) > 0 {
		t.Fatal("取消收集失败")
	}
	os.WriteFile(saves, []byte("malformed"), 0600)
	if _, e = load(); e == nil {
		t.Fatal("未检测出损坏的存档")
	}
}
