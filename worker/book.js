// 15-minute intro calls at eprkit.com/book (called from worker/index.js).
//
// Slots are fixed weekly windows in New York time (SCHEDULE). A booked slot is one R2 object,
// bookings/<UTC slot>.json, written with a create-only condition, so two people can never take the same slot.
// The booker gets a confirmation with a calendar invite and a cancel link; support@ gets the same invite.
//
// GET  /api/book/slots                        → { ok, tz, slots: ["2026-12-01T13:00:00.000Z", …] }
// POST /api/book  (JSON: slot, name, email, company, medium, phone, note, website_url[honeypot])
// GET  /api/book/booking?id=…&t=…             → { ok, booking }   (for the cancel page)
// POST /api/book/cancel (JSON: id, t)         → { ok }
//
// GET  /api/book/feed.ics?k=…                  → all upcoming bookings as a calendar feed (subscribe once in Outlook)
//
// Uses the existing bindings: UPLOADS (R2), INTAKE_SECRET (HMAC for cancel and feed links), RESEND_API_KEY, NOTIFY_TO.
// Optional: DAILY_API_KEY (secret). When set, each video booking gets its own Daily.co room (no account needed to join);
// the room opens 15 minutes before the call and closes 2 hours after. Rooms are deleted by bookCron after the call.

const TZ = "America/New_York";
// Day of week (0 = Sunday) → start times, each a 15-minute call with 15 minutes of buffer after it.
const SCHEDULE = {
  1: ["08:00", "08:30", "12:00", "12:30", "17:30", "18:00", "18:30"],
  2: ["08:00", "08:30", "12:00", "12:30", "17:30", "18:00", "18:30"],
  3: ["08:00", "08:30", "12:00", "12:30", "17:30", "18:00", "18:30"],
  4: ["08:00", "08:30", "12:00", "12:30", "17:30", "18:00", "18:30"],
  5: ["08:00", "08:30", "12:00", "12:30", "17:30", "18:00", "18:30"],
  6: ["10:00", "10:30", "11:00", "11:30"],
};
const CLOSED = ["2026-12-24", "2026-12-25", "2026-12-31", "2027-01-01"]; // New York dates with no calls
const DAYS_AHEAD = 21;
const MIN_NOTICE_MS = 12 * 3600 * 1000;
const CALL_MIN = 15;
const FROM = "EPR Kit <bookings@updates.eprkit.com>";

function json(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status, headers: { "content-type": "application/json", "cache-control": "no-store", "x-robots-tag": "noindex" },
  });
}

// Offset of New York from UTC (minutes) at a given instant.
function nyOffset(ms) {
  const p = Object.fromEntries(new Intl.DateTimeFormat("en-US", { timeZone: TZ, hourCycle: "h23",
    year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit" })
    .formatToParts(new Date(ms)).map((x) => [x.type, x.value]));
  const asUtc = Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour, +p.minute);
  return Math.round((asUtc - Math.floor(ms / 60000) * 60000) / 60000);
}

// UTC ms for a New York wall-clock date and time.
function nyToUtc(y, m, d, hh, mm) {
  const guess = Date.UTC(y, m - 1, d, hh, mm);
  let t = guess - nyOffset(guess) * 60000;
  t = guess - nyOffset(t) * 60000; // second pass settles DST edges
  return t;
}

function nyDate(ms) {
  const p = Object.fromEntries(new Intl.DateTimeFormat("en-CA", { timeZone: TZ, year: "numeric", month: "2-digit",
    day: "2-digit", weekday: "short" }).formatToParts(new Date(ms)).map((x) => [x.type, x.value]));
  return { iso: `${p.year}-${p.month}-${p.day}`, y: +p.year, m: +p.month, d: +p.day };
}

export function allSlots(now = Date.now()) {
  const out = [];
  for (let i = 0; i <= DAYS_AHEAD; i++) {
    const day = nyDate(now + i * 86400000);
    if (CLOSED.includes(day.iso)) continue;
    const dow = new Date(Date.UTC(day.y, day.m - 1, day.d)).getUTCDay();
    for (const hm of SCHEDULE[dow] || []) {
      const [hh, mm] = hm.split(":").map(Number);
      const t = nyToUtc(day.y, day.m, day.d, hh, mm);
      if (t - now >= MIN_NOTICE_MS) out.push(new Date(t).toISOString());
    }
  }
  return [...new Set(out)].sort();
}

const keyFor = (slot) => `bookings/${slot}.json`;

async function token(env, id) {
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(String(env.INTAKE_SECRET).trim()),
    { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const mac = new Uint8Array(await crypto.subtle.sign("HMAC", key, new TextEncoder().encode("book:" + id)));
  return Array.from(mac.slice(0, 12), (b) => b.toString(16).padStart(2, "0")).join("");
}

function sameString(a, b) {
  if (typeof a !== "string" || a.length !== b.length) return false;
  let x = 0; for (let i = 0; i < a.length; i++) x |= a.charCodeAt(i) ^ b.charCodeAt(i); return x === 0;
}

function whenText(slot) {
  return new Intl.DateTimeFormat("en-US", { timeZone: TZ, weekday: "long", month: "long", day: "numeric",
    hour: "numeric", minute: "2-digit" }).format(new Date(slot)) + " ET";
}

function b64(s) { let bin = ""; for (const c of new TextEncoder().encode(s)) bin += String.fromCharCode(c); return btoa(bin); }
function icsStamp(ms) { return new Date(ms).toISOString().replace(/[-:]/g, "").replace(/\.\d+/, ""); }
function icsText(s) { return String(s).replace(/\\/g, "\\\\").replace(/;/g, "\\;").replace(/,/g, "\\,").replace(/\n/g, "\\n"); }

const DAILY = "https://api.daily.co/v1/rooms";

async function dailyRoom(env, slot) {
  if (!env.DAILY_API_KEY) return null;
  const start = Math.floor(Date.parse(slot) / 1000);
  const name = "eprkit-" + Array.from(crypto.getRandomValues(new Uint8Array(9)), (b) => b.toString(36).padStart(2, "0")).join("").slice(0, 14);
  try {
    const r = await fetch(DAILY, {
      method: "POST", headers: { authorization: `Bearer ${String(env.DAILY_API_KEY).trim()}`, "content-type": "application/json" },
      body: JSON.stringify({ name, privacy: "public", properties: {
        nbf: start - 15 * 60, exp: start + 2 * 3600, eject_at_room_exp: true, max_participants: 6,
        enable_prejoin_ui: true, enable_chat: true, enable_screenshare: true, enable_people_ui: true, lang: "en" } }),
    });
    if (!r.ok) { console.log("daily room failed", r.status, await r.text()); return null; }
    const d = await r.json();
    return { name: d.name, url: d.url };
  } catch (e) { console.log("daily room error", String(e)); return null; }
}

async function dailyDelete(env, name) {
  if (!env.DAILY_API_KEY || !name) return true;
  try {
    const r = await fetch(`${DAILY}/${encodeURIComponent(name)}`, { method: "DELETE",
      headers: { authorization: `Bearer ${String(env.DAILY_API_KEY).trim()}` } });
    return r.ok || r.status === 404;
  } catch { return false; }
}

function where(b) {
  if (b.medium === "phone") return { text: `We'll call you at ${b.phone}.`, loc: `Phone: ${b.phone}` };
  if (b.room) return { text: `Join here (no account or download needed): ${b.room.url}`, loc: b.room.url };
  return { text: "We'll email you a video link before the call.", loc: "Video call (link by email)" };
}

function vevent(b, cancelled, attendee) {
  const start = Date.parse(b.slot), w = where(b);
  const lines = ["BEGIN:VEVENT", `UID:${b.id}@eprkit.com`, `DTSTAMP:${icsStamp(Date.now())}`, `DTSTART:${icsStamp(start)}`,
    `DTEND:${icsStamp(start + CALL_MIN * 60000)}`, `SUMMARY:${icsText(`EPR Kit intro call: ${b.company}`)}`,
    `DESCRIPTION:${icsText(`15 minutes on ${b.company}'s 2027 packaging EPR reports.\n${w.text}\nQuestions: support@eprkit.com`)}`,
    `LOCATION:${icsText(w.loc)}`];
  if (b.room) lines.push(`URL:${b.room.url}`);
  if (attendee) lines.push("ORGANIZER;CN=EPR Kit:mailto:support@eprkit.com",
    `ATTENDEE;CN=${icsText(b.name)};ROLE=REQ-PARTICIPANT;PARTSTAT=NEEDS-ACTION;RSVP=FALSE:mailto:${b.email}`);
  lines.push(`STATUS:${cancelled ? "CANCELLED" : "CONFIRMED"}`, `SEQUENCE:${cancelled ? 1 : 0}`,
    "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:EPR Kit call", "TRIGGER:-PT10M", "END:VALARM", "END:VEVENT");
  return lines;
}

// method: REQUEST (booker's invite, shows "Add to calendar"), CANCEL, or PUBLISH (copies and the feed).
function ics(b, cancelled = false, forBooker = false) {
  const method = forBooker ? (cancelled ? "CANCEL" : "REQUEST") : "PUBLISH";
  return ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//EPR Kit//Bookings//EN", "CALSCALE:GREGORIAN", `METHOD:${method}`,
    ...vevent(b, cancelled, forBooker), "END:VCALENDAR", ""].join("\r\n");
}

async function send(env, { to, subject, text, replyTo, invite }) {
  if (!env.RESEND_API_KEY) return false;
  const body = { from: FROM, to: [to], subject, text, reply_to: replyTo || env.NOTIFY_TO || "support@eprkit.com" };
  if (invite) body.attachments = [{ filename: "invite.ics", content: b64(invite),
    content_type: `text/calendar; charset=utf-8; method=${(invite.match(/METHOD:(\w+)/) || [])[1] || "PUBLISH"}` }];
  try {
    const r = await fetch(env.RESEND_API_URL || "https://api.resend.com/emails", {
      method: "POST", headers: { authorization: `Bearer ${env.RESEND_API_KEY}`, "content-type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!r.ok) console.log("booking email failed", r.status, await r.text());
    return r.ok;
  } catch (e) { console.log("booking email error", String(e)); return false; }
}

export async function bookSlots({ env }) {
  if (!env.UPLOADS) return json({ ok: false, error: "Booking isn't switched on yet. Email support@eprkit.com." }, 503);
  const taken = new Set();
  let cursor;
  do {
    const page = await env.UPLOADS.list({ prefix: "bookings/", cursor, limit: 1000 });
    for (const o of page.objects) taken.add(o.key.slice(9, -5));
    cursor = page.truncated ? page.cursor : undefined;
  } while (cursor);
  return json({ ok: true, tz: TZ, minutes: CALL_MIN, slots: allSlots().filter((s) => !taken.has(s)) });
}

const clean = (v, max) => String(v ?? "").replace(/[\u0000-\u001f\u007f]/g, " ").trim().slice(0, max);

export async function bookCreate({ request, env, waitUntil }) {
  if (!env.UPLOADS || !env.INTAKE_SECRET) return json({ ok: false, error: "Booking isn't switched on yet. Email support@eprkit.com." }, 503);
  if (Number(request.headers.get("content-length") || 0) > 16 * 1024) return json({ ok: false, error: "That's too long." }, 413);
  let d;
  try { d = await request.json(); } catch { return json({ ok: false, error: "Your booking didn't come through. Please try again." }, 400); }
  if (d && d.website_url) return json({ ok: true, slot: d.slot }); // honeypot: pretend it worked
  const b = {
    slot: clean(d.slot, 40), name: clean(d.name, 120), email: clean(d.email, 160).toLowerCase(),
    company: clean(d.company, 120), medium: d.medium === "phone" ? "phone" : "video", phone: clean(d.phone, 40),
    note: String(d.note ?? "").replace(/\u0000/g, "").trim().slice(0, 1000),
  };
  if (!allSlots().includes(b.slot)) return json({ ok: false, error: "That time isn't available any more. Please pick another." }, 409);
  if (!b.name || !b.company) return json({ ok: false, error: "Please add your name and company." }, 400);
  if (!/^[^\s@<>]+@[^\s@<>]+\.[a-z]{2,}$/i.test(b.email)) return json({ ok: false, error: "Please check your email address." }, 400);
  if (b.medium === "phone" && !/^[+()\d\s.-]{7,}$/.test(b.phone)) return json({ ok: false, error: "Please add a phone number we can call." }, 400);
  b.id = b.slot.replace(/[-:.]/g, "");
  b.booked_at = new Date().toISOString();
  const put = await env.UPLOADS.put(keyFor(b.slot), JSON.stringify(b), {
    onlyIf: new Headers({ "If-None-Match": "*" }), httpMetadata: { contentType: "application/json" },
  });
  if (!put) return json({ ok: false, error: "Someone just took that time. Please pick another." }, 409);

  if (b.medium === "video") {
    b.room = await dailyRoom(env, b.slot);
    if (b.room) await env.UPLOADS.put(keyFor(b.slot), JSON.stringify(b), { httpMetadata: { contentType: "application/json" } });
  }
  const t = await token(env, b.id);
  const feedUrl = `https://eprkit.com/api/book/feed.ics?k=${await token(env, "feed")}`;
  const cancelUrl = `https://eprkit.com/book?cancel=${b.id}.${t}`;
  const when = whenText(b.slot);
  const how = where(b).text;
  const mails = Promise.all([
    send(env, { to: b.email, subject: `Confirmed: EPR Kit call, ${when}`, invite: ics(b, false, true),
      text: [`Hi ${b.name.split(" ")[0]},`, "", `Your 15-minute call is booked for ${when}.`, "", how, "",
        `We'll cover which states ${b.company} owes 2027 packaging EPR reports in, what they need, and what we'd deliver.`,
        "The calendar invite is attached.", "", `Need to cancel? ${cancelUrl}`, "", "The EPR Kit team", "support@eprkit.com · eprkit.com",
        "418 Broadway, Ste N, Albany, NY 12207"].join("\n") }),
    send(env, { to: env.NOTIFY_TO || "support@eprkit.com", replyTo: b.email, subject: `Call booked: ${b.company}, ${when}`, invite: ics(b),
      text: [`${b.name} (${b.email}) from ${b.company} booked ${when}.`, "",
        b.medium === "phone" ? `Call them at ${b.phone}.` : b.room ? `Video: ${b.room.url}` : "They want video, but no room was created (DAILY_API_KEY missing or Daily failed): email them a link.",
        b.note ? `\nNote: ${b.note}` : "", "", `Cancel link (theirs): ${cancelUrl}`, `R2: ${keyFor(b.slot)}`, "",
        `All bookings as a calendar (subscribe once in Outlook: Add calendar > Subscribe from web): ${feedUrl}`].join("\n") }),
  ]);
  if (typeof waitUntil === "function") waitUntil(mails); else await mails;
  return json({ ok: true, slot: b.slot, when, room: b.room ? b.room.url : null });
}

async function findBooking(env, id, t) {
  if (!/^\d{8}T\d{6}\d{3}Z$/.test(id || "") || !sameString(t, await token(env, id))) return null;
  const slot = `${id.slice(0, 4)}-${id.slice(4, 6)}-${id.slice(6, 8)}T${id.slice(9, 11)}:${id.slice(11, 13)}:${id.slice(13, 15)}.${id.slice(15, 18)}Z`;
  const o = await env.UPLOADS.get(keyFor(slot));
  return o ? JSON.parse(await o.text()) : null;
}

export async function bookGet({ request, env }) {
  const u = new URL(request.url);
  const b = await findBooking(env, u.searchParams.get("id"), u.searchParams.get("t"));
  if (!b) return json({ ok: false, error: "We couldn't find that booking. It may already be cancelled." }, 404);
  return json({ ok: true, booking: { when: whenText(b.slot), company: b.company, slot: b.slot, room: b.room ? b.room.url : null } });
}

export async function bookCancel({ request, env, waitUntil }) {
  let d; try { d = await request.json(); } catch { d = {}; }
  const b = await findBooking(env, d.id, d.t);
  if (!b) return json({ ok: false, error: "We couldn't find that booking. It may already be cancelled." }, 404);
  await env.UPLOADS.delete(keyFor(b.slot));
  if (b.room) await dailyDelete(env, b.room.name);
  const when = whenText(b.slot), invite = ics(b, true);
  const mails = Promise.all([
    send(env, { to: b.email, subject: `Cancelled: EPR Kit call, ${when}`, invite: ics(b, true, true),
      text: [`Hi ${b.name.split(" ")[0]},`, "", `Your call on ${when} is cancelled. Book another time any time: https://eprkit.com/book`,
        "", "The EPR Kit team", "support@eprkit.com"].join("\n") }),
    send(env, { to: env.NOTIFY_TO || "support@eprkit.com", replyTo: b.email, subject: `Call cancelled: ${b.company}, ${when}`, invite,
      text: `${b.name} (${b.email}) cancelled ${when}. The slot is open again.` }),
  ]);
  if (typeof waitUntil === "function") waitUntil(mails); else await mails;
  return json({ ok: true });
}

async function allBookings(env) {
  const out = []; let cursor;
  do {
    const page = await env.UPLOADS.list({ prefix: "bookings/", cursor, limit: 1000 });
    for (const o of page.objects) out.push(o.key);
    cursor = page.truncated ? page.cursor : undefined;
  } while (cursor);
  return out;
}

export async function bookFeed({ request, env }) {
  const k = new URL(request.url).searchParams.get("k");
  if (!env.UPLOADS || !env.INTAKE_SECRET || !sameString(k, await token(env, "feed"))) return new Response("Not found", { status: 404 });
  const since = Date.now() - 30 * 86400000, events = [];
  for (const key of await allBookings(env)) {
    if (Date.parse(key.slice(9, -5)) < since) continue;
    const o = await env.UPLOADS.get(key); if (!o) continue;
    const b = JSON.parse(await o.text());
    const ev = vevent(b, false, false);
    ev.splice(ev.indexOf("BEGIN:VALARM"), 0, `DESCRIPTION:${icsText(`${b.name} <${b.email}>, ${b.company}. ${where(b).text}${b.note ? "\nNote: " + b.note : ""}`)}`);
    events.push(...ev.filter((l, i, a) => !(l.startsWith("DESCRIPTION:15 minutes"))));
  }
  const body = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//EPR Kit//Bookings//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
    "X-WR-CALNAME:EPR Kit calls", "X-PUBLISHED-TTL:PT15M", "REFRESH-INTERVAL;VALUE=DURATION:PT15M", ...events, "END:VCALENDAR", ""].join("\r\n");
  return new Response(body, { headers: { "content-type": "text/calendar; charset=utf-8", "cache-control": "no-store", "x-robots-tag": "noindex" } });
}

// Runs with the existing 10-minute cron: deletes Daily rooms 3+ hours after their call,
// and deletes booking records 12 months after the call (privacy policy promise).
export async function bookCron(env) {
  if (!env.UPLOADS) return;
  const cutoff = Date.now() - 3 * 3600000;
  const expire = Date.now() - 365 * 86400000;
  for (const key of await allBookings(env)) {
    const t = Date.parse(key.slice(9, -5));
    if (t < expire) { await env.UPLOADS.delete(key); continue; }
    if (!env.DAILY_API_KEY || t > cutoff) continue;
    const o = await env.UPLOADS.get(key); if (!o) continue;
    const b = JSON.parse(await o.text());
    if (!b.room || b.room_deleted) continue;
    if (await dailyDelete(env, b.room.name)) { b.room_deleted = true; await env.UPLOADS.put(key, JSON.stringify(b)); }
  }
}
