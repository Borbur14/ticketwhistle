# Finals & big games + calendar subscription — ready to apply (3 Dec 2026)

Built and tested from the published site-builder bundle (`/assets/x/e-d0487cb3fd29404deafab1f9.tgz`), because the master
project on Borja's Mac was offline. Nothing is live yet: apply on the Mac, then redeploy the usual way (Netlify deploy +
republish the engine bundle so the 30-minute engine picks up the new `nations.py`/`finals.py`).

## What it adds

1. **Finals & big games** (Borja: "make it the default for all big games and tournaments")
   - New hub `/en/finals-tickets.html` (`/es/entradas-finales.html`, all 8 languages) and one page per final:
     Champions League final 2027 (Madrid), Europa League final 2027 (Frankfurt), Conference League final 2027 (Istanbul),
     Copa del Rey final 2027 (La Cartuja) and Supercopa de España 2027 (Istanbul, on sale now on tickets.rfef.es).
   - Each final is followable like a club (its id goes in the signup "club" field), appears first in the signup picker,
     in `/api/v1/clubs.json` → `tournaments` (league "Finals"), in `llms.txt`, and in the footer.
   - When an organiser announces a date, set that final's `status` to `("opens", utc_iso, has_time, tz)` and add a `window`
     in `finals.py`: the alerts job then emails followers 24 h / 1 h / 5 min before, exactly like a club sale.
   - Adding the next big game = one entry in `finals.py` (FT, FINALS, FN, FHOSTS, FFLAGS, FDT). That is now the default.
2. **Calendar subscription** — new function `netlify/functions/calfeed.mjs` at `/feeds/<id>.ics?l=<lang>` (any club id,
   tournament or final id, or several joined by commas). Built live from `/api/v1/windows.json`, refreshed hourly by the
   calendar apps. Club pages and final pages get "Add every sale to my calendar" buttons (Apple/Outlook via `webcal://`,
   Google Calendar via `?cid=`). Separate from `cal.mjs` (one-off .ics per sale), so no clash with `/cal/*`.
3. The embeddable widget already exists (`/embed/index.html`, iframe per club) — no change needed.

## How to apply (from the folder that contains `site-builder/`)

```
patch -p1 < big-games.patch        # touches site-builder/{build.py,nations.py,assets/site.css}, adds finals.py and netlify/functions/calfeed.mjs
python3 site-builder/build.py ...  # usual full build, then the usual Netlify deploy
```
Dry-run checked: the patch applies cleanly to the published bundle. Then republish the engine bundle so the GitHub engine
(`.github/workflows/engine.yml`) writes the finals into `windows.json`/`clubs.json`/`llms.txt` every 30 minutes.

## Facts used (all from the organisers' own pages, read 3 Dec 2026)
- UCL final: Estadio Metropolitano, Madrid, Sat 5 June 2027 — uefa.com. Ballot date not announced ("spring", no date claimed).
- UEL final: Stadion Frankfurt, Wed 26 May 2027; semis 29 Apr & 6 May — uefa.com/uefaeuropaleague/final
- UECL final: Beşiktaş Stadium, Istanbul, Wed 2 June 2027; semis 29 Apr & 6 May — uefa.com/uefaconferenceleague/final
- Supercopa 2027: Istanbul; SF1 Barça–Atlético 2 Feb (Fenerbahçe), SF2 Real Sociedad–Real Madrid 3 Feb (Beşiktaş),
  final 6 Feb (RAMS Park), all 20:00 Spanish time; tickets on sale since 1 Nov on tickets.rfef.es — rfef.es (17 Sep 2026)
- Copa del Rey final: La Cartuja hosts 2026–2028 — rfef.es. Shown as "April 2027" (exact day not yet on rfef.es).

## QA done
- Full local build: every page renders in 8 languages; no build errors in the changed code (the local run stops later only
  at files that are not in the published bundle: favicon.ico, __forms.html, tools/example-alerts.mjs).
- Screenshots (desktop + phone) in this folder. Calendar feed tested against the live windows.json: valid iCalendar,
  localized phases, 43 Liverpool events, 404 for unknown paths.

## Open decision for Borja
- Free plan currently = 1 club + 1 national team. Making **final/ballot alerts free for everyone** (suggested growth hook)
  needs a small change in the signup/alerts functions (not in this bundle). Not changed here.
