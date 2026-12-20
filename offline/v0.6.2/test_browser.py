"""Offline Chromium regression tests. Uses synthetic progress only."""
import json
import os
from pathlib import Path
import sys
import tempfile
from playwright.sync_api import sync_playwright, expect

root=Path(sys.argv[1] if len(sys.argv)>1 else 'dist-v0.6.2').resolve()
variants=['原图','标准','轻量']
paths=[root/f'PetitPlanetAtlas-v0.6.2-{n}.html' for n in variants]
def cards(page,n):
    expect(page.locator('#grid .card')).to_have_count(n)
def select(page,i):
    page.locator(f'nav [data-tab="{i}"]').click()
def filter_group(page,k):
    page.locator(f'.filterTabs [data-key="{k}"]').click()
def choose(page,value):
    page.locator(f'#options input[value="{value}"]').check(force=True)
def import_file(page,filename,payload):
    page.locator('#snapshot-file').set_input_files({'name':filename,'mimeType':'application/json','buffer':json.dumps(payload).encode()})
def check_progress(page,n):
    expect(page.locator('#overall')).to_contain_text(f'{n} / 317')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE_PATH'),args=['--no-sandbox'])
    exported=None
    for variant,path in zip(variants,paths):
        context=browser.new_context(viewport={'width':1440,'height':900},accept_downloads=True,offline=True)
        page=context.new_page()
        errors=[];requests=[]
        page.on('pageerror',lambda error: errors.append(str(error)))
        page.on('request',lambda request: requests.append(request.url) if request.url.startswith(('http:','https:')) else None)
        page.goto(path.as_uri(),wait_until='load',timeout=120000)
        cards(page,317);expect(page.locator('.group-heading')).to_have_count(3)
        check_progress(page,0)
        assert page.locator('#grid img').evaluate_all('(imgs)=>imgs.every(i=>i.complete && i.naturalWidth===256 && i.naturalHeight===256)')
        assert page.locator('#grid img').first.get_attribute('src').startswith('data:image/'+('png' if variant=='原图' else 'webp')+';')
        select(page,0);cards(page,139);expect(page.locator('.group-heading')).to_have_count(0)
        select(page,1);cards(page,96);select(page,2);cards(page,82)
        page.locator('#bio-all').click();cards(page,317)
        # Multi mode subset; independent group headings; no empty selection.
        page.locator('#multi-select').click()
        select(page,2);cards(page,235);expect(page.locator('.group-heading')).to_have_count(2)
        select(page,1);cards(page,139);select(page,0);cards(page,139)
        page.locator('#multi-select').click();select(page,0)
        # Persist global state and exact region across category switches.
        filter_group(page,3);choose(page,'仅塔法')
        page.locator('#states [data-mode="2"]').click()
        assert page.evaluate('selectedRows().filter(r=>r[3]==="塔法").length')==page.locator('#grid .card').count()
        select(page,1);expect(page.locator('#states [data-mode="2"]')).to_have_attribute('aria-pressed','true')
        expect(page.locator('#options input[value="仅塔法"]')).to_be_checked()
        assert page.evaluate('selectedRows().filter(r=>r[3]==="塔法").length')==page.locator('#grid .card').count()
        page.locator('#clear').click();cards(page,96)
        # Category-specific filters do not leak to the next single category.
        select(page,0);filter_group(page,4);choose(page,'近海')
        fish_count=page.locator('#grid .card').count()
        assert 0<fish_count<139
        select(page,1);cards(page,96)
        select(page,0);cards(page,fish_count);expect(page.locator('#options input[value="近海"]')).to_be_checked()
        page.locator('#clear').click();cards(page,139)
        page.locator('#search').fill('NOT A REAL CREATURE');cards(page,0)
        select(page,2);cards(page,0);expect(page.locator('#empty')).to_be_visible()
        page.locator('#clear').click();cards(page,82)
        page.locator('#overall-nav').click();cards(page,317)
        # Presets drive the same old column count and persist.
        page.locator('#settings').click()
        page.locator('[data-density="6"]').click()
        expect(page.locator('input[name="columns"][value="6"]')).to_be_checked()
        page.locator('input[name="columns"][value="4"]').check(force=True)
        assert page.evaluate('localStorage.getItem("StarAtlas.columns")')=='4'
        page.locator('#close').click()
        # Import invalid, cancelled, then valid old list.
        import_file(page,'invalid.json',{'unknown':'data'})
        expect(page.locator('#heading')).to_have_text('未能导入进度');page.locator('#close').click()
        ids=page.evaluate('rows.map(group=>String(group[0][8]))')
        import_file(page,'renamed.txt',ids)
        expect(page.locator('#heading')).to_have_text('导入收集进度')
        expect(page.locator('.snapshot-counts tbody tr')).to_have_count(3)
        assert '未知' in page.locator('.snapshot-counts').inner_text()
        page.locator('#snapshot-cancel').click();check_progress(page,0)
        import_file(page,'renamed.json',ids);page.locator('#snapshot-apply').click();check_progress(page,3)
        page.reload(wait_until='load');check_progress(page,3);cards(page,317)
        assert page.evaluate('columns')==4
        # Existing export format, exact timestamp, four progress bars, roundtrip.
        page.locator('#atlas-export-current').click();expect(page.locator('.atlas-export-meter')).to_have_count(4)
        for fmt in ('json','txt'):
            page.locator('#atlas-current-format').select_option(fmt)
            with page.expect_download() as event: page.locator('#atlas-current-save').click()
            download=event.value
            data=json.loads(Path(download.path()).read_text())
            assert len(data['collected'])==3 and len(data['uncollected'])==314 and data['capturedAt']
            assert download.suggested_filename.startswith('PetitPlanetAtlas-creature-owned-') and download.suggested_filename.endswith('.'+fmt)
            assert page.locator('#atlas-export-time').inner_text().endswith('（北京时间）')
            if fmt=='json':
                if exported is None: exported=data
                else: assert exported['collected']==data['collected']
        page.locator('#atlas-current-close').click()
        page.locator('#clear-collection').click();page.locator('#keep-collection').click();check_progress(page,3)
        page.locator('#clear-collection').click();page.locator('#confirm-clear-collection').click();check_progress(page,0)
        page.reload(wait_until='load');check_progress(page,0)
        import_file(page,'exported-variant.json',exported);page.locator('#snapshot-apply').click();check_progress(page,3)
        # Detail and marks from a mixed overview identify stable IDs.
        first=page.locator('#grid .card').first
        first.locator('.detail').click();expect(page.locator('#panel dl')).to_be_visible();page.locator('#close').click()
        page.set_viewport_size({'width':800,'height':600});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not errors, errors
        assert not requests, requests
        page.set_viewport_size({'width':1440,'height':900})
        if variant=='标准':page.screenshot(path=str(root/'preview-standard.png'))
        context.close()
        print(f'{variant}: catalog 317, pixel decode, filter/navigation, density, import/export, clear/reload, offline, responsive PASS',flush=True)
    browser.close()
