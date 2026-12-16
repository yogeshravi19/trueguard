async (page) => {
  const fs = await import('fs');
  const path = await import('path');

  const baseDir = 'E:\\trueguard\\TRUEGUARD_Citation_Verification';
  const shotsDir = path.join(baseDir, 'screenshots');
  const extracted = JSON.parse(fs.readFileSync(path.join(baseDir, 'extracted_citations.json'), 'utf8'));
  const resultsPath = path.join(baseDir, 'scholar_results.json');
  let results = fs.existsSync(resultsPath) ? JSON.parse(fs.readFileSync(resultsPath, 'utf8')) : [];
  const doneKeys = new Set(results.map(r => r.key));

  const BATCH_LIMIT = 8;
  let processed = 0;

  function norm(s) {
    return (s || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  }

  async function isBlocked() {
    const url = page.url();
    if (url.includes('/sorry/') || url.includes('captcha')) return true;
    const bodyText = await page.evaluate(() => (document.body ? document.body.innerText : '').toLowerCase());
    if (
      bodyText.includes('please show you\'re not a robot') ||
      bodyText.includes('unusual traffic') ||
      bodyText.includes('i\'m not a robot') ||
      bodyText.includes('systems have detected unusual')
    ) return true;
    const hasCaptcha = await page.locator('#gs_captcha_f, #recaptcha, iframe[src*="recaptcha"]').count();
    return hasCaptcha > 0;
  }

  for (const item of extracted) {
    if (doneKeys.has(item.key)) continue;
    if (processed >= BATCH_LIMIT) break;

    const idxStr = String(item.index).padStart(3, '0');
    const cleanTitle = item.title.replace(/---/g, ' ').replace(/--/g, ' ').trim();

    await page.goto('https://scholar.google.com/', { waitUntil: 'domcontentloaded', timeout: 30000 });
    await page.waitForTimeout(1500);
    if (await isBlocked()) {
      return { blocked: true, stage: 'home', index: item.index, key: item.key, title: cleanTitle, completed_total: results.length };
    }

    const searchBox = page.locator('input[name="q"]').first();
    await searchBox.fill(cleanTitle);
    await searchBox.press('Enter');
    await page.waitForLoadState('domcontentloaded', { timeout: 30000 });
    await page.waitForTimeout(2200);

    if (await isBlocked()) {
      return { blocked: true, stage: 'search', index: item.index, key: item.key, title: cleanTitle, completed_total: results.length };
    }

    const searchUrl = page.url();
    const s1 = `reference_${idxStr}_search.png`;
    await page.screenshot({ path: path.join(shotsDir, s1), scale: 'css', type: 'png' });

    // Find best matching result
    const candidates = await page.evaluate(() => {
      const nodes = Array.from(document.querySelectorAll('.gs_r.gs_or.gs_scl'));
      return nodes.map((n, i) => {
        const h3 = n.querySelector('h3.gs_rt');
        const link = h3 ? h3.querySelector('a') : null;
        const meta = n.querySelector('.gs_a');
        const citeBtn = n.querySelector('a.gs_or_cit');
        return {
          idx: i,
          title: h3 ? h3.innerText.replace(/^\[[A-Z]+\]\s*/g, '').trim() : '',
          url: link ? link.href : '',
          meta: meta ? meta.innerText.trim() : '',
          hasCite: !!citeBtn
        };
      });
    });

    const targetNorm = norm(cleanTitle);
    const targetWords = new Set(targetNorm.split(' ').filter(w => w.length > 2));
    let best = null;
    let bestScore = -1;
    for (const c of candidates) {
      const cn = norm(c.title);
      if (cn === targetNorm) { best = c; bestScore = 100; break; }
      const cw = new Set(cn.split(' ').filter(w => w.length > 2));
      let inter = 0;
      for (const w of targetWords) if (cw.has(w)) inter++;
      const score = targetWords.size > 0 ? inter / targetWords.size : 0;
      if (score > bestScore) { bestScore = score; best = c; }
    }

    if (!best || bestScore < 0.55) {
      results.push({
        index: item.index,
        key: item.key,
        original_title: cleanTitle,
        scholar_search_url: searchUrl,
        matched_title: best ? best.title : '',
        matched_meta: best ? best.meta : '',
        publisher_url: best ? best.url : '',
        bibtex_raw: '',
        screenshots: [s1, '', ''],
        status: 'UNVERIFIED_NO_EXACT_MATCH',
        match_score: bestScore
      });
      fs.writeFileSync(resultsPath, JSON.stringify(results, null, 2));
      processed++;
      await page.waitForTimeout(2000);
      continue;
    }

    if (!best.hasCite) {
      results.push({
        index: item.index,
        key: item.key,
        original_title: cleanTitle,
        scholar_search_url: searchUrl,
        matched_title: best.title,
        matched_meta: best.meta,
        publisher_url: best.url,
        bibtex_raw: '',
        screenshots: [s1, '', ''],
        status: 'BIBTEX_UNAVAILABLE_NO_CITE_BTN'
      });
      fs.writeFileSync(resultsPath, JSON.stringify(results, null, 2));
      processed++;
      await page.waitForTimeout(2000);
      continue;
    }

    // Click Cite on the matched result
    const resultLocator = page.locator('.gs_r.gs_or.gs_scl').nth(best.idx);
    await resultLocator.locator('a.gs_or_cit').click();
    await page.waitForSelector('#gs_cit', { state: 'visible', timeout: 15000 });
    await page.waitForTimeout(1200);

    if (await isBlocked()) {
      return { blocked: true, stage: 'cite_popup', index: item.index, key: item.key, title: cleanTitle, completed_total: results.length };
    }

    const s2 = `reference_${idxStr}_cite_popup.png`;
    await page.screenshot({ path: path.join(shotsDir, s2), scale: 'css', type: 'png' });

    const bibLink = page.locator('#gs_cit a.gs_citi', { hasText: 'BibTeX' }).first();
    if ((await bibLink.count()) === 0) {
      results.push({
        index: item.index,
        key: item.key,
        original_title: cleanTitle,
        scholar_search_url: searchUrl,
        matched_title: best.title,
        matched_meta: best.meta,
        publisher_url: best.url,
        bibtex_raw: '',
        screenshots: [s1, s2, ''],
        status: 'BIBTEX_UNAVAILABLE'
      });
      fs.writeFileSync(resultsPath, JSON.stringify(results, null, 2));
      processed++;
      await page.waitForTimeout(2000);
      continue;
    }

    await bibLink.click();
    await page.waitForLoadState('domcontentloaded', { timeout: 30000 });
    await page.waitForTimeout(1500);

    if (await isBlocked()) {
      return { blocked: true, stage: 'bibtex', index: item.index, key: item.key, title: cleanTitle, completed_total: results.length };
    }

    const bibtexRaw = await page.evaluate(() => (document.body ? document.body.innerText.trim() : ''));
    const s3 = `reference_${idxStr}_bibtex.png`;
    await page.screenshot({ path: path.join(shotsDir, s3), scale: 'css', type: 'png' });

    results.push({
      index: item.index,
      key: item.key,
      original_title: cleanTitle,
      scholar_search_url: searchUrl,
      matched_title: best.title,
      matched_meta: best.meta,
      publisher_url: best.url,
      bibtex_raw: bibtexRaw,
      screenshots: [s1, s2, s3],
      status: bibtexRaw.startsWith('@') ? 'FETCHED_FROM_SCHOLAR' : 'BIBTEX_UNAVAILABLE'
    });
    fs.writeFileSync(resultsPath, JSON.stringify(results, null, 2));
    processed++;
    await page.waitForTimeout(2500);
  }

  return { blocked: false, batch_processed: processed, completed_total: results.length, total_needed: extracted.length };
}
