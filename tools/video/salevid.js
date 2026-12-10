// node salevid.js <picks.json> <outdir> [nowISO]
// Turns each picked sale into a 21-second vertical clip (1080x1920): hook → our live sale page → countdown → CTA.
// Template: taquillazo/tools/video/sale.html. Music (optional): taquillazo/tools/video/music_sale.mp3
require('./_qa_ua');
const { chromium, devices } = require('playwright');
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const VID = '/home/claude/taquillazo/tools/video';
const [picksFile, outDir, nowArg] = process.argv.slice(2);
const now = new Date(nowArg || Date.now());
const picks = JSON.parse(fs.readFileSync(picksFile));
const clubs = JSON.parse(fs.readFileSync('/home/claude/taquillazo/site/api/v1/clubs.json')); const CL = clubs.clubs || clubs;
const ZONE = { 'America/New_York': 'US Eastern time', 'America/Chicago': 'US Central time', 'America/Denver': 'US Mountain time', 'America/Los_Angeles': 'US Pacific time', 'America/Toronto': 'Toronto time', 'America/Vancouver': 'Vancouver time', 'Europe/Madrid': 'Spain time', 'Atlantic/Canary': 'Canary Islands time', 'Europe/London': 'UK time', 'Europe/Rome': 'Italy time', 'Europe/Paris': 'France time',
  'Europe/Berlin': 'Germany time', 'Europe/Lisbon': 'Portugal time', 'America/Sao_Paulo': 'Brasília time', 'America/Argentina/Buenos_Aires': 'Argentina time', 'America/Buenos_Aires': 'Argentina time', 'America/Mexico_City': 'Mexico City time', 'America/Monterrey': 'Mexico time',
  'America/Bogota': 'Colombia time', 'America/Santiago': 'Chile time', 'America/Montevideo': 'Uruguay time', 'America/Asuncion': 'Paraguay time', 'America/Guayaquil': 'Ecuador time', 'America/Lima': 'Peru time', 'America/La_Paz': 'Bolivia time', 'America/Caracas': 'Venezuela time',
  'Europe/Amsterdam': 'Netherlands time', 'Europe/Istanbul': 'Turkey time', 'Europe/Belgrade': 'Serbia time',
  'Europe/Brussels': 'Belgium time', 'Europe/Athens': 'Greece time', 'Europe/Kyiv': 'Ukraine time', 'Europe/Zagreb': 'Croatia time', 'Europe/Copenhagen': 'Denmark time',
  'Europe/Stockholm': 'Sweden time', 'Europe/Oslo': 'Norway time' };
const HOOK = { general_sale: (m) => `${m} tickets go on general sale.`, member_sale: (m) => `The members' sale for ${m} opens.`, ballot: (m) => `The ticket ballot for ${m} opens.`,
  registration: (m) => `Registration for ${m} tickets opens.`, on_sale: (m) => `${m} tickets go on sale.` };
const PH = { general_sale: 'General sale', member_sale: "Members' sale", ballot: 'Ballot', registration: 'Registration', on_sale: 'On sale' };
const NEUTRAL = ['#f4eedb', '#17160f', '#f4eedb'];
const ymd = (d, tz) => new Intl.DateTimeFormat('en-CA', { timeZone: tz, year: 'numeric', month: '2-digit', day: '2-digit' }).format(d);
// (Borja 5 Dec) the calendar tile rolls day by day from the posting day to the sale day (at most the last 14 steps, plus the posting day)
const calDays = (from, to, tz) => { const f = (x, o) => new Intl.DateTimeFormat('en-GB', { timeZone: tz, ...o }).format(x).toUpperCase();
  const out = []; for (let x = new Date(from); ymd(x, tz) <= ymd(to, tz) && out.length < 400; x = new Date(x.getTime() + 864e5)) out.push({ m: f(x, { month: 'short' }), d: f(x, { day: 'numeric' }), w: f(x, { weekday: 'short' }) });
  if (!out.length || ymd(to, tz) !== ymd(new Date(from.getTime() + (out.length - 1) * 864e5), tz)) out.push({ m: f(to, { month: 'short' }), d: f(to, { day: 'numeric' }), w: f(to, { weekday: 'short' }) });
  return out.length > 15 ? [out[0], ...out.slice(-14)] : out; };
const colOf = (name, fallback) => { const n = name.toLowerCase(); const c = CL.find((c) => n.includes(c.name.toLowerCase()) || c.name.toLowerCase().includes(n)); return (c && c.colors) || fallback; };

(async () => {
  fs.mkdirSync(outDir, { recursive: true });
  const b = await chromium.launch();
  for (const [idx, w] of picks.entries()) {
    const tz = w.timezone, d = new Date(w.opens_at);
    const [A, B] = w.match_line.split(' v ');
    const tomorrow = ymd(d, tz) === ymd(new Date(now.getTime() + 864e5), tz);
    const day = new Intl.DateTimeFormat('en-GB', { timeZone: tz, weekday: 'long' }).format(d);
    const dm = new Intl.DateTimeFormat('en-GB', { timeZone: tz, day: 'numeric', month: 'short' }).format(d);
    const hm = new Intl.DateTimeFormat('en-GB', { timeZone: tz, hour: '2-digit', minute: '2-digit', hour12: false }).format(d);
    const site = (w.source_url || '').replace(/^https?:\/\/(www\.)?/, '').split('/')[0];
    const ours = CL.find((c) => c.id === w.club_id);
    // our own sale page, as a fan would see it on a phone
    const shot = path.join(outDir, `${w.id}-page.png`);
    const ctx = await b.newContext({ ...devices['iPhone 13'] }); const p = await ctx.newPage();
    const lr = await p.goto(w.pages.en.replace(/^https:\/\/ticketwhistle\.com/, 'http://localhost:8765'), { waitUntil: 'networkidle' }).catch(() => null); // credit rules 10 Dec: local build first (sale pages are served by a Netlify function, so the local server usually gives 404)
    if (!lr || lr.status() !== 200) await p.goto(w.pages.en, { waitUntil: 'networkidle' }); // ONE tagged (TicketWhistleQA/1.0) live page load per clip, the only live browser use of the clips job
    await p.evaluate(() => document.querySelectorAll('[class*=consent]').forEach((e) => e.remove()));
    await p.waitForTimeout(600); await p.screenshot({ path: shot, fullPage: true }); await ctx.close();
    // (29 Nov, Borja) match date under the match name, smaller than the sale date; only verified kick-offs reach here (verify.py)
    const md = w.match_at ? new Date(w.match_at) : null;
    // Borja 29 Nov: the match DAY matters, not the kick-off time (time zones confuse): "MATCH · WED 27 JAN"
    const matchday = md ? `Match day · ${new Intl.DateTimeFormat('en-GB', { timeZone: tz, weekday: 'short', day: 'numeric', month: 'short' }).format(md)}` : '';
    const S = { matchday, matchday2: matchday, colA: colOf(A, NEUTRAL), colB: colOf(B, NEUTRAL), when1: tomorrow ? 'Tomorrow' : day, hookline: HOOK[w.phase](w.match_line.replace(' v ', ' – ')),
      match: w.match_line.replace(' v ', ' – '), phase: PH[w.phase], opensat: `${PH[w.phase]} opens`,
      when2: `${day} ${dm} · ${hm}<br><span style='font-size:22px'>${ZONE[tz] || tz}</span>`,
      hm, days: calDays(new Date(now.getTime() + idx * 2 * 3600e3), d, tz), src: `Source: official ${ours ? ours.name : w.club} website (${site}). Always buy from the club.`, shot, scroll: 330 };
    const html = path.join(VID, `_sale_${w.id}.html`);
    fs.writeFileSync(html, fs.readFileSync(path.join(VID, 'sale.html'), 'utf8').replace('__SPEC__', JSON.stringify(S)));
    const fr = `/tmp/fr_${w.id}`; fs.rmSync(fr, { recursive: true, force: true }); fs.mkdirSync(fr);
    const pg = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
    await pg.goto('file://' + html); await pg.evaluate(() => document.fonts.ready); await pg.waitForTimeout(300);
    const n = Math.round((await pg.evaluate(() => window.DUR)) * 30);
    for (let i = 0; i < n; i++) { await pg.evaluate((t) => render(t), i / 30); await pg.screenshot({ path: `${fr}/f${String(i).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 92 }); }
    await pg.close(); fs.unlinkSync(html);
    const slug = w.match_line.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-');
    const out = path.join(outDir, `${slug}-${w.id}.mp4`), music = path.join(VID, 'music_sale.mp3');
    const args = ['-y', '-loglevel', 'error', '-framerate', '30', '-i', `${fr}/f%05d.jpg`];
    if (fs.existsSync(music)) args.push('-i', music, '-filter_complex', '[1:a]afade=t=out:st=19.5:d=1.5,volume=0.8[a]', '-map', '0:v', '-map', '[a]', '-shortest', '-c:a', 'aac', '-b:a', '160k');
    args.push('-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out);
    execFileSync('ffmpeg', args); fs.rmSync(fr, { recursive: true, force: true });
    console.log(out);
  }
  await b.close();
})();
