// Calendar subscription feed (Borja, 3 Dec 2026: "the calendar subscription, how would that work?").
// A fan subscribes ONCE to https://ticketwhistle.com/feeds/<id>.ics (webcal:// on iPhone/Mac/Outlook, "From URL" in Google Calendar):
// every ticket sale we read for that club, national team or final then appears in their own calendar on its own, and the
// calendar app re-reads the feed by itself (we ask for every hour). Each event links back to the sale page and the official site.
// <id> is any club_id from /api/v1/clubs.json, a tournament or final id (e.g. ucl-final-2027), or several joined by commas.
// No database, no sign-up: the feed is built from the public /api/v1/windows.json that the engine refreshes every 30 minutes.
// Not the same as cal.mjs: that one serves a single sale as a one-off .ics download (/cal/<sale>.ics).

const LANGS = ["en", "es", "ar", "it", "fr", "de", "pt", "tr"];
const T = {
  en: { cal: "{n} ticket sales · TicketWhistle", ev: "🎟 {c}: {p}", more: "Official tickets", page: "Details" },
  es: { cal: "Ventas de entradas de {n} · TicketWhistle", ev: "🎟 {c}: {p}", more: "Entradas oficiales", page: "Detalles" },
  ar: { cal: "مواعيد بيع تذاكر {n} · TicketWhistle", ev: "🎟 {c}: {p}", more: "التذاكر الرسمية", page: "التفاصيل" },
  it: { cal: "Vendite biglietti {n} · TicketWhistle", ev: "🎟 {c}: {p}", more: "Biglietti ufficiali", page: "Dettagli" },
  fr: { cal: "Ventes de billets {n} · TicketWhistle", ev: "🎟 {c} : {p}", more: "Billets officiels", page: "Détails" },
  de: { cal: "Ticketverkäufe {n} · TicketWhistle", ev: "🎟 {c}: {p}", more: "Offizielle Tickets", page: "Details" },
  pt: { cal: "Vendas de ingressos {n} · TicketWhistle", ev: "🎟 {c}: {p}", more: "Ingressos oficiais", page: "Detalhes" },
  tr: { cal: "{n} bilet satışları · TicketWhistle", ev: "🎟 {c}: {p}", more: "Resmî biletler", page: "Ayrıntılar" },
};

// sale phase labels (same wording as the site: i18n.py PHASE; pt/tr added here)
const PH = {"general_sale": {"es": "Venta general", "en": "General sale", "ar": "البيع العام", "it": "Vendita libera", "fr": "Vente grand public", "de": "Freier Verkauf", "pt": "Venda geral", "tr": "Genel satış"},
  "member_sale": {"es": "Socios y abonados", "en": "Members' sale", "ar": "بيع الأعضاء", "it": "Abbonati e membri", "fr": "Abonnés et membres", "de": "Mitglieder & Dauerkarten", "pt": "Sócios", "tr": "Üye satışı"},
  "ballot": {"es": "Sorteo / solicitud", "en": "Ballot / application", "ar": "قرعة / طلب", "it": "Sorteggio / richiesta", "fr": "Tirage / demande", "de": "Verlosung / Antrag", "pt": "Sorteio / pedido", "tr": "Çekiliş / başvuru"},
  "registration": {"es": "Inscripción", "en": "Registration", "ar": "التسجيل", "it": "Pre-registrazione", "fr": "Inscription", "de": "Registrierung", "pt": "Inscrição", "tr": "Kayıt"},
  "on_sale": {"es": "A la venta", "en": "On sale", "ar": "متاحة للبيع", "it": "In vendita", "fr": "En vente", "de": "Im Verkauf", "pt": "À venda", "tr": "Satışta"},
  "resale": {"es": "Reventa oficial", "en": "Official resale", "ar": "إعادة البيع الرسمية", "it": "Rivendita ufficiale", "fr": "Revente officielle", "de": "Offizieller Zweitmarkt", "pt": "Revenda oficial", "tr": "Resmî ikinci el"},
  "accessibility": {"es": "Movilidad reducida", "en": "Accessible seats", "ar": "مقاعد ميسّرة", "it": "Posti per disabili", "fr": "Places PMR", "de": "Plätze für Menschen mit Behinderung", "pt": "Lugares acessíveis", "tr": "Engelli tribünü"},
  "sold_out": {"es": "Agotado", "en": "Sold out", "ar": "نفدت", "it": "Esaurito", "fr": "Complet", "de": "Ausverkauft", "pt": "Esgotado", "tr": "Tükendi"}};

// RFC 5545: escape text, fold lines at 75 octets
const esc = (s) => String(s ?? "").replace(/\\/g, "\\\\").replace(/;/g, "\\;").replace(/,/g, "\\,").replace(/\r?\n/g, "\\n");
const fold = (line) => {
  const out = [];
  let cur = "";
  for (const ch of line) {
    if (new TextEncoder().encode(cur + ch).length > 74) {
      out.push(cur);
      cur = " " + ch;
    } else cur += ch;
  }
  out.push(cur);
  return out.join("\r\n");
};
const stamp = (d) => d.toISOString().replace(/[-:]/g, "").replace(/\.\d{3}/, "");
const day = (d) => d.toISOString().slice(0, 10).replace(/-/g, "");

export default async (req) => {
  const url = new URL(req.url);
  const m = url.pathname.match(/^\/feeds\/([a-z0-9,@._-]+)\.ics$/i);
  if (!m) return new Response("Not found", { status: 404 });
  const ids = [...new Set(m[1].toLowerCase().split(",").filter(Boolean))].slice(0, 30);
  const lang = LANGS.includes(url.searchParams.get("l")) ? url.searchParams.get("l") : "en";
  const t = T[lang];

  let data;
  try {
    const r = await fetch(new URL("/api/v1/windows.json", url.origin));
    data = await r.json();
  } catch (e) {
    return new Response("Feed temporarily unavailable", { status: 503, headers: { "retry-after": "600" } });
  }
  const all = [...(data.upcoming || []), ...(data.recent || []), ...(data.all || [])];
  const seen = new Set();
  const wins = all.filter((w) => w && ids.includes(String(w.club_id).toLowerCase()) && w.opens_at && w.phase !== "sold_out" && !seen.has(w.id) && seen.add(w.id));

  const names = [...new Set(wins.map((w) => w.club))];
  const label = names.length ? names.slice(0, 3).join(", ") + (names.length > 3 ? "…" : "") : ids.join(", ");
  const now = new Date();
  const lines = [
    "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//TicketWhistle//Ticket sales//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
    `X-WR-CALNAME:${esc(t.cal.replace("{n}", label))}`,
    "X-WR-CALDESC:Football ticket sales read from official club and organiser websites. ticketwhistle.com",
    "REFRESH-INTERVAL;VALUE=DURATION:PT1H", "X-PUBLISHED-TTL:PT1H",
  ];
  for (const w of wins) {
    const opens = new Date(w.opens_at);
    if (isNaN(opens)) continue;
    const page = (w.pages && w.pages[lang]) || w.club_page || "https://ticketwhistle.com/";
    const phase = (PH[w.phase] && PH[w.phase][lang]) || w.phase_label_en || "tickets";
    const desc = `${w.title || ""}\n\n${t.page}: ${page}\n${t.more}: ${w.official_tickets || w.source_url || ""}`;
    lines.push("BEGIN:VEVENT", `UID:${esc(w.id)}@ticketwhistle.com`, `DTSTAMP:${stamp(now)}`);
    if (w.has_time) {
      lines.push(`DTSTART:${stamp(opens)}`, `DTEND:${stamp(new Date(opens.getTime() + 30 * 60000))}`);
      // a reminder 1 hour before the sale opens (apps that support alarms on subscribed calendars show it)
      lines.push("BEGIN:VALARM", "ACTION:DISPLAY", `DESCRIPTION:${esc(w.club)}`, "TRIGGER:-PT1H", "END:VALARM");
    } else {
      const next = new Date(opens.getTime() + 86400000);
      lines.push(`DTSTART;VALUE=DATE:${day(opens)}`, `DTEND;VALUE=DATE:${day(next)}`);
    }
    lines.push(`SUMMARY:${esc(t.ev.replace("{c}", w.club).replace("{p}", phase))}`, `DESCRIPTION:${esc(desc)}`, `URL:${esc(page)}`,
      "STATUS:CONFIRMED", "TRANSP:TRANSPARENT", "END:VEVENT");
  }
  lines.push("END:VCALENDAR");
  return new Response(lines.map(fold).join("\r\n") + "\r\n", {
    headers: {
      "content-type": "text/calendar; charset=utf-8",
      "content-disposition": `inline; filename="ticketwhistle-${ids[0]}.ics"`,
      "cache-control": "public, max-age=900",
    },
  });
};

export const config = { path: "/feeds/*" };
