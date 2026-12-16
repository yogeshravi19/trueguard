import json
import sys

start_idx = int(sys.argv[1])  # 1-based inclusive
end_idx = int(sys.argv[2])    # 1-based inclusive

ext = json.load(open(r"E:\trueguard\TRUEGUARD_Citation_Verification\extracted_citations.json", encoding="utf-8"))
batch = [
    {
        "index": r["index"],
        "key": r["key"],
        "title": r["title"].replace("---", " ").replace("--", " ").strip(),
    }
    for r in ext
    if start_idx <= r["index"] <= end_idx
]

JS_TEMPLATE = r"""async (page) => {
  const items = __ITEMS__;
  const out = [];
  function norm(s) { return (s || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim(); }
  async function isBlocked() {
    const url = page.url();
    if (url.includes('/sorry/') || url.includes('captcha')) return true;
    const txt = await page.evaluate(() => (document.body ? document.body.innerText : '').toLowerCase());
    if (
      txt.includes("not a robot") ||
      txt.includes("unusual traffic") ||
      txt.includes("systems have detected unusual")
    ) return true;
    return (await page.locator('#gs_captcha_f, #recaptcha, iframe[src*="recaptcha"]').count()) > 0;
  }
  for (const item of items) {
    const idxStr = String(item.index).padStart(3, '0');
    await page.goto('https://scholar.google.com/', { waitUntil: 'domcontentloaded', timeout: 30000 });
    await page.waitForTimeout(1800);
    if (await isBlocked()) return { blocked: true, stage: 'home', blocked_at: item, results: out };

    const sb = page.locator('input[name="q"]').first();
    await sb.fill(item.title);
    await sb.press('Enter');
    await page.waitForLoadState('domcontentloaded', { timeout: 30000 });
    await page.waitForTimeout(2400);
    if (await isBlocked()) return { blocked: true, stage: 'search', blocked_at: item, results: out };

    const searchUrl = page.url();
    const s1 = 'reference_' + idxStr + '_search.png';
    await page.screenshot({ path: 'TRUEGUARD_Citation_Verification/screenshots/' + s1, scale: 'css', type: 'png' });

    const cands = await page.evaluate(() => Array.from(document.querySelectorAll('.gs_r.gs_or.gs_scl')).map((n, i) => {
      const h3 = n.querySelector('h3.gs_rt');
      const a = h3 ? h3.querySelector('a') : null;
      const meta = n.querySelector('.gs_a');
      const cit = n.querySelector('a.gs_or_cit');
      return {
        idx: i,
        title: h3 ? h3.innerText.replace(/^\[[A-Z]+\]\s*/g, '').trim() : '',
        url: a ? a.href : '',
        meta: meta ? meta.innerText.trim() : '',
        hasCite: !!cit
      };
    }));

    const tn = norm(item.title);
    const tw = new Set(tn.split(' ').filter(w => w.length > 2));
    let best = null, bs = -1;
    for (const c of cands) {
      const cn = norm(c.title);
      if (cn === tn) { best = c; bs = 100; break; }
      const cw = new Set(cn.split(' ').filter(w => w.length > 2));
      let inter = 0;
      for (const w of tw) if (cw.has(w)) inter++;
      const sc = tw.size > 0 ? inter / tw.size : 0;
      if (sc > bs) { bs = sc; best = c; }
    }

    if (!best || bs < 0.55) {
      out.push({ index: item.index, key: item.key, original_title: item.title, scholar_search_url: searchUrl, matched_title: best ? best.title : '', matched_meta: best ? best.meta : '', publisher_url: best ? best.url : '', bibtex_raw: '', screenshots: [s1, '', ''], status: 'UNVERIFIED_NO_EXACT_MATCH', match_score: bs });
      await page.waitForTimeout(2000);
      continue;
    }
    if (!best.hasCite) {
      out.push({ index: item.index, key: item.key, original_title: item.title, scholar_search_url: searchUrl, matched_title: best.title, matched_meta: best.meta, publisher_url: best.url, bibtex_raw: '', screenshots: [s1, '', ''], status: 'BIBTEX_UNAVAILABLE' });
      await page.waitForTimeout(2000);
      continue;
    }

    await page.locator('.gs_r.gs_or.gs_scl').nth(best.idx).locator('a.gs_or_cit').click();
    await page.waitForSelector('#gs_cit', { state: 'visible', timeout: 15000 });
    await page.waitForTimeout(1200);
    if (await isBlocked()) return { blocked: true, stage: 'cite_popup', blocked_at: item, results: out };

    const s2 = 'reference_' + idxStr + '_cite_popup.png';
    await page.screenshot({ path: 'TRUEGUARD_Citation_Verification/screenshots/' + s2, scale: 'css', type: 'png' });

    const bibLink = page.locator('#gs_cit a.gs_citi', { hasText: 'BibTeX' }).first();
    if ((await bibLink.count()) === 0) {
      out.push({ index: item.index, key: item.key, original_title: item.title, scholar_search_url: searchUrl, matched_title: best.title, matched_meta: best.meta, publisher_url: best.url, bibtex_raw: '', screenshots: [s1, s2, ''], status: 'BIBTEX_UNAVAILABLE' });
      await page.waitForTimeout(2000);
      continue;
    }

    await bibLink.click();
    await page.waitForLoadState('domcontentloaded', { timeout: 30000 });
    await page.waitForTimeout(1500);
    if (await isBlocked()) return { blocked: true, stage: 'bibtex', blocked_at: item, results: out };

    const bibtexRaw = await page.evaluate(() => (document.body ? document.body.innerText.trim() : ''));
    const s3 = 'reference_' + idxStr + '_bibtex.png';
    await page.screenshot({ path: 'TRUEGUARD_Citation_Verification/screenshots/' + s3, scale: 'css', type: 'png' });

    out.push({
      index: item.index,
      key: item.key,
      original_title: item.title,
      scholar_search_url: searchUrl,
      matched_title: best.title,
      matched_meta: best.meta,
      publisher_url: best.url,
      bibtex_raw: bibtexRaw,
      screenshots: [s1, s2, s3],
      status: bibtexRaw.startsWith('@') ? 'FETCHED_FROM_SCHOLAR' : 'BIBTEX_UNAVAILABLE'
    });
    await page.waitForTimeout(2800);
  }
  return { blocked: false, results: out };
}"""

open(r"E:\trueguard\TRUEGUARD_Citation_Verification\run_batch.js", "w", encoding="utf-8").write(
    JS_TEMPLATE.replace("__ITEMS__", json.dumps(batch, ensure_ascii=False))
)
print(f"Prepared run_batch.js for references {start_idx}..{end_idx} ({len(batch)} items)")
