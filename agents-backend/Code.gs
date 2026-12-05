// ===== Maria Agents — ATSS =====
// Separate Apps Script for Maria's new meeting agents (YouTube agent v1).
// It does NOT change Maria's main script. Login uses the same Owner PIN as the Maria panel.
const MARIA_API = 'https://script.google.com/macros/s/AKfycbz2uLGhkYn6WsxFlZFhEAVUGU4q1gpICLaUiAl2aJ15z4XLdSiZYUS_YFEjY18F4WT6/exec';
const TZ = 'Asia/Karachi';
const NICHE = 'AI tools, AI hacks and productivity tips — YouTube Shorts for a global English-speaking audience';
const P = PropertiesService.getScriptProperties();
const COLS = ['id', 'date', 'status', 'title', 'hook', 'why', 'script', 'onscreen', 'description', 'tags'];

function doGet() { return ContentService.createTextOutput('Maria Agents: OK'); }

function doPost(e) {
  let b = {};
  try { b = JSON.parse(e.postData.contents); } catch (x) {}
  try {
    if (!auth(b.pin)) return out({ ok: false, msg: 'غلط PIN' });
    const A = { ping: () => ({ key: !!P.getProperty('GEMINI_KEY') }), set_key: setKey,
      yt_report: ytReport, yt_ideas: ytIdeas, yt_scripts: ytScripts, yt_list: ytList, yt_set: ytSet };
    if (!A[b.action]) return out({ ok: false, msg: 'Unknown action' });
    ensureTrigger();
    return out(Object.assign({ ok: true }, A[b.action](b)));
  } catch (err) { return out({ ok: false, msg: String((err && err.message) || err) }); }
}
function out(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }

// Same Owner PIN as Maria: checked once against Maria's server, then cached for 6 hours.
function auth(pin) {
  if (!pin) return false;
  const k = 'ok_' + Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, String(pin)));
  const c = CacheService.getScriptCache();
  if (c.get(k)) return true;
  const r = UrlFetchApp.fetch(MARIA_API, { method: 'post', contentType: 'text/plain', followRedirects: true,
    payload: JSON.stringify({ action: 'data', pin: String(pin) }), muteHttpExceptions: true });
  let j = {}; try { j = JSON.parse(r.getContentText()); } catch (x) {}
  if (j.ok) { c.put(k, '1', 21600); return true; }
  return false;
}

function setKey(b) {
  const key = String(b.key || '').trim();
  if (key.length < 20) throw new Error('یہ API key درست نہیں لگتی');
  P.setProperty('GEMINI_KEY', key);
  return { saved: true };
}

// ---------- storage ----------
function book() {
  const id = P.getProperty('SHEET');
  if (id) { try { return SpreadsheetApp.openById(id); } catch (x) {} }
  const s = SpreadsheetApp.create('Maria Agents Data');
  P.setProperty('SHEET', s.getId());
  return s;
}
function tab(name, head) {
  const s = book(); let t = s.getSheetByName(name);
  if (!t) { t = s.insertSheet(name); t.appendRow(head); t.setFrozenRows(1); }
  const d = s.getSheetByName('Sheet1'); if (d && s.getSheets().length > 1 && d.getLastRow() === 0) s.deleteSheet(d);
  return t;
}
function today() { return Utilities.formatDate(new Date(), TZ, 'yyyy-MM-dd'); }
function rows() {
  const t = tab('YT_Content', COLS), v = t.getDataRange().getValues(); v.shift();
  return v.map((r, i) => { const o = { _row: i + 2 }; COLS.forEach((c, j) => o[c] = String(r[j] === undefined ? '' : r[j])); return o; });
}

// ---------- YouTube ----------
function ytData() {
  const ch = (YouTube.Channels.list('snippet,statistics,contentDetails', { mine: true }).items || [])[0];
  if (!ch) throw new Error('اس گوگل اکاؤنٹ میں کوئی یوٹیوب چینل نہیں ملا');
  const up = ch.contentDetails.relatedPlaylists.uploads;
  let recent = [];
  try {
    const pl = YouTube.PlaylistItems.list('contentDetails', { playlistId: up, maxResults: 10 }).items || [];
    if (pl.length) recent = (YouTube.Videos.list('snippet,statistics', { id: pl.map(p => p.contentDetails.videoId).join(',') }).items || [])
      .map(v => ({ title: v.snippet.title, date: v.snippet.publishedAt.slice(0, 10), views: +v.statistics.viewCount || 0,
        likes: +v.statistics.likeCount || 0, comments: +v.statistics.commentCount || 0 }))
      .sort((a, b) => a.date < b.date ? 1 : -1);
  } catch (x) {}
  const s = ch.statistics;
  return { channel: ch.snippet.title, subs: +s.subscriberCount || 0, views: +s.viewCount || 0, videos: +s.videoCount || 0, recent: recent };
}

function ytReport() {
  const d = ytData();
  const t = tab('YT_Stats', ['date', 'subs', 'views', 'videos']), v = t.getDataRange().getValues();
  const last = v.length > 1 ? v[v.length - 1] : null;
  const lastDate = last ? (last[0] instanceof Date ? Utilities.formatDate(last[0], TZ, 'yyyy-MM-dd') : String(last[0])) : '';
  let prev = null;
  if (lastDate === today()) { prev = v.length > 2 ? v[v.length - 2] : null; t.getRange(v.length, 2, 1, 3).setValues([[d.subs, d.views, d.videos]]); }
  else { prev = last; t.appendRow([today(), d.subs, d.views, d.videos]); }
  const ds = prev ? d.subs - (+prev[1] || 0) : 0, dv = prev ? d.views - (+prev[2] || 0) : 0;
  const R = rows(), ideas = R.filter(r => r.status === 'idea').length, scripts = R.filter(r => r.status === 'script').length;
  const best = d.recent.slice().sort((a, b) => b.views - a.views)[0];
  let text = 'چینل: ' + d.channel + '\nسبسکرائبرز: ' + d.subs + (prev ? ' (پچھلی بار سے ' + (ds >= 0 ? '+' : '') + ds + ')' : '') +
    '\nکل ویوز: ' + d.views + (prev ? ' (' + (dv >= 0 ? '+' : '') + dv + ')' : '') + '\nکل ویڈیوز: ' + d.videos;
  if (d.recent.length) text += '\nحالیہ ویڈیوز:\n' + d.recent.slice(0, 5).map(r => '• ' + r.title + ' — ' + r.views + ' ویوز (' + r.date + ')').join('\n');
  if (best) text += '\nسب سے بہتر: ' + best.title + ' (' + best.views + ' ویوز)';
  text += '\nتیار آئیڈیاز: ' + ideas + ' · تیار اسکرپٹس: ' + scripts;
  return Object.assign(d, { delta_subs: ds, delta_views: dv, ideas: ideas, scripts: scripts, text: text });
}

function gem(prompt, search) {
  const key = P.getProperty('GEMINI_KEY');
  if (!key) throw new Error('NEED_KEY');
  const body = { contents: [{ role: 'user', parts: [{ text: prompt }] }] };
  if (search) body.tools = [{ google_search: {} }];
  const r = UrlFetchApp.fetch('https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent',
    { method: 'post', contentType: 'application/json', headers: { 'x-goog-api-key': key }, payload: JSON.stringify(body), muteHttpExceptions: true });
  const j = JSON.parse(r.getContentText());
  if (j.error) throw new Error('Gemini: ' + j.error.message);
  const c = (j.candidates || [])[0];
  const t = c && c.content && c.content.parts ? c.content.parts.map(p => p.text || '').join('') : '';
  const m = t.match(/[\[{][\s\S]*[\]}]/);
  if (!m) throw new Error('Gemini نے درست جواب نہیں دیا، دوبارہ کوشش کریں');
  return JSON.parse(m[0]);
}

function ytIdeas(b) {
  const n = Math.min(10, Math.max(1, +b.n || 5));
  let d = null; try { d = ytData(); } catch (x) {}
  const done = rows().map(r => r.title).slice(-40);
  const recent = d && d.recent.length ? d.recent.map(r => '- ' + r.title + ' (' + r.views + ' views)').join('\n') : '(no videos yet)';
  const list = gem('You are the content strategist of the YouTube Shorts channel "' + (d ? d.channel : 'Smart AI Hacks') + '". Niche: ' + NICHE +
    '.\nRecent videos and views:\n' + recent + '\nAlready planned (do not repeat):\n' + done.join('\n') +
    '\nUse Google Search to find AI tools, features and tricks trending this week. Suggest ' + n +
    ' new Shorts ideas most likely to get views. Reply with ONLY a JSON array: [{"title":"catchy title, max 60 chars","hook":"first spoken line, max 12 words","why":"why it will work, one short sentence in Urdu"}]', true);
  const t = tab('YT_Content', COLS), items = [];
  (Array.isArray(list) ? list : []).slice(0, n).forEach((x, i) => {
    const o = { id: 'Y' + Date.now() + i, date: today(), status: 'idea', title: x.title || '', hook: x.hook || '', why: x.why || '' };
    t.appendRow(COLS.map(c => o[c] || '')); items.push(o);
  });
  return { items: items, text: items.map((x, i) => (i + 1) + '. ' + x.title + '\n   ' + x.why).join('\n') };
}

function ytScripts(b) {
  const n = Math.min(5, Math.max(1, +b.n || 3));
  let pick = rows().filter(r => r.status === 'idea');
  if (b.ids && b.ids.length) pick = pick.filter(r => b.ids.indexOf(r.id) >= 0);
  pick = pick.slice(-n);
  if (!pick.length) throw new Error('کوئی نیا آئیڈیا موجود نہیں — پہلے "نئے آئیڈیاز" بنائیں');
  const res = gem('Write YouTube Shorts scripts (40-50 seconds each, English, simple words, fast pace) for these ideas:\n' +
    pick.map((r, i) => (i + 1) + '. ' + r.title + ' | hook: ' + r.hook).join('\n') +
    '\nReply with ONLY a JSON array in the same order: [{"script":"spoken script, short lines separated by \\n, starts with the hook, ends with a follow call","onscreen":"on-screen text cues, one per line","description":"2-line YouTube description","tags":"8 comma separated tags incl. #shorts"}]', false);
  const t = tab('YT_Content', COLS), items = [];
  pick.forEach((r, i) => {
    const s = (Array.isArray(res) ? res[i] : null) || {};
    if (!s.script) return;
    ['status', 'script', 'onscreen', 'description', 'tags'].forEach(c => t.getRange(r._row, COLS.indexOf(c) + 1).setValue(c === 'status' ? 'script' : String(s[c] || '')));
    items.push(Object.assign({}, r, s, { status: 'script' }));
  });
  return { items: items, text: items.length + ' اسکرپٹس تیار: ' + items.map(x => x.title).join('، ') };
}

function ytList() { return { items: rows().reverse().slice(0, 30).map(r => { delete r._row; return r; }) }; }

function ytSet(b) {
  const r = rows().filter(x => x.id === b.id)[0];
  if (!r) throw new Error('یہ آئٹم نہیں ملا');
  tab('YT_Content', COLS).getRange(r._row, 3).setValue(String(b.status || 'done'));
  return { set: true };
}

// ---------- daily automatic work (runs by itself every day ~11 AM) ----------
function ensureTrigger() {
  if (P.getProperty('TRIG')) return;
  if (!ScriptApp.getProjectTriggers().some(t => t.getHandlerFunction() === 'dailyAuto'))
    ScriptApp.newTrigger('dailyAuto').timeBased().everyDays(1).atHour(11).inTimezone(TZ).create();
  P.setProperty('TRIG', '1');
}
function dailyAuto() {
  try { ytReport(); } catch (x) {}
  if (!P.getProperty('GEMINI_KEY')) return;
  if (rows().some(r => r.date === today())) return;
  try { const i = ytIdeas({ n: 1 }); if (i.items.length) ytScripts({ ids: [i.items[0].id], n: 1 }); } catch (x) {}
}
