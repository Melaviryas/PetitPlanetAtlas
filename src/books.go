package main

import (
	"archive/zip"
	"encoding/xml"
	"fmt"
	"io"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"
)

type record [10]string
type rich struct {
	Text string   `xml:"t"`
	Runs []string `xml:"r>t"`
}

func (r rich) value() string { return r.Text + strings.Join(r.Runs, "") }

type cell struct {
	Ref    string `xml:"r,attr"`
	Type   string `xml:"t,attr"`
	V      string `xml:"v"`
	Inline rich   `xml:"is"`
}
type line struct {
	N     int    `xml:"r,attr"`
	Cells []cell `xml:"c"`
}

var idForm = regexp.MustCompile("^[0-9]{1,15}$")

func part(z *zip.ReadCloser, name string, out any) error {
	f, e := z.Open("xl/" + name + ".xml")
	if e != nil {
		return e
	}
	defer f.Close()
	return xml.NewDecoder(io.LimitReader(f, 16<<20)).Decode(out)
}
func workbook(path string, used map[string]bool) ([]record, error) {
	z, e := zip.OpenReader(path)
	if e != nil {
		return nil, e
	}
	defer z.Close()
	var ss struct {
		Items []rich `xml:"si"`
	}
	for _, f := range z.File {
		if f.Name == "xl/sharedStrings.xml" {
			if e = part(z, "sharedStrings", &ss); e != nil {
				return nil, e
			}
			break
		}
	}
	var sheet struct {
		Rows []line `xml:"sheetData>row"`
	}
	if e = part(z, "worksheets/sheet1", &sheet); e != nil {
		return nil, e
	}
	var result []record
	header := false
	for _, row := range sheet.Rows {
		if row.N < 5 {
			continue
		}
		var item record
		for _, c := range row.Cells {
			col := strings.TrimRight(c.Ref, "0123456789")
			if len(col) != 1 || col[0] < 'A' || col[0] > 'J' {
				continue
			}
			v := c.V
			switch c.Type {
			case "s":
				n, err := strconv.Atoi(v)
				if err != nil || n < 0 || n >= len(ss.Items) {
					return nil, fmt.Errorf("单元格 %s 的文字无法读取", c.Ref)
				}
				v = ss.Items[n].value()
			case "inlineStr":
				v = c.Inline.value()
			case "e":
				return nil, fmt.Errorf("请检查 %s 的内容", c.Ref)
			}
			item[col[0]-'A'] = strings.TrimSpace(v)
		}
		if row.N == 5 {
			header = item[0] == "图鉴分类" && item[8] == "固定编号" && item[9] == "图鉴顺序"
			continue
		}
		if item == (record{}) {
			continue
		}
		for i, t := range item {
			if t == "" {
				return nil, fmt.Errorf("请补全 %c%d", 'A'+i, row.N)
			}
		}
		if !idForm.MatchString(item[8]) || used[item[8]] {
			return nil, fmt.Errorf("第 %d 行编号无效或重复，请检查 I 列", row.N)
		}
		used[item[8]] = true
		if n, err := strconv.Atoi(item[9]); err != nil || n < 1 {
			return nil, fmt.Errorf("第 %d 行的图鉴顺序须为正整数", row.N)
		}
		if strings.Contains(item[3], "星屿特产") {
			item[3] = "星屿特产"
		}
		switch item[2] {
		case "金色", "紫色", "白色", "灰色":
		default:
			return nil, fmt.Errorf("第 %d 行稀有度无效", row.N)
		}
		result = append(result, item)
	}
	if !header || len(result) == 0 {
		return nil, fmt.Errorf("请检查第 5 行表头及后续数据")
	}
	return result, nil
}
func books(root string) ([][]record, error) {
	var all [][]record
	used := map[string]bool{}
	for _, name := range []string{"鱼类", "昆虫", "赶海"} {
		rows, e := workbook(filepath.Join(root, "data", name+".xlsx"), used)
		if e != nil {
			return nil, fmt.Errorf("%s.xlsx 读取失败。%w", name, e)
		}
		all = append(all, rows)
	}
	return all, nil
}
