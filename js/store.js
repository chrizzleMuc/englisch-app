// Fortschritt speichern (nur auf diesem Gerät) sowie Sichern/Laden als Datei.

const KEY = "learnino-v2";
const OLD_KEY = "learnino-v1";

// Lernkartei: nach wie vielen Tagen ein Inhalt in Kasten 1 bis 5 wiederkommt
export const BOX_DAYS = [0, 1, 2, 4, 7, 14];

function blank() {
  return { version: 2, profiles: {}, savedAt: null, settings: {} };
}

let state = load();

function load() {
  try {
    const raw = localStorage.getItem(KEY);
    if (raw) return { ...blank(), ...JSON.parse(raw) };
    // Umzug von Version 1: Profilbild, Name und Tagesserie bleiben, Lernstand startet neu
    const old = localStorage.getItem(OLD_KEY);
    if (old) {
      const o = JSON.parse(old);
      const s = blank();
      for (const [id, p] of Object.entries(o.profiles || {})) {
        s.profiles[id] = { name: p.name || "", avatar: p.avatar ? { base: p.avatar.base, color: p.avatar.color } : null, streak: p.streak };
      }
      return s;
    }
  } catch (e) {
    /* leer starten */
  }
  return blank();
}

// Wird nach jedem Speichern aufgerufen (Online-Abgleich hängt sich hier ein)
let onSave = null;
export function setOnSave(fn) {
  onSave = fn;
}

function writeLocal() {
  try {
    localStorage.setItem(KEY, JSON.stringify(state));
  } catch (e) {
    /* Speicher voll oder blockiert */
  }
}

export function save() {
  state.savedAt = new Date().toISOString();
  writeLocal();
  if (onSave) onSave();
}

// Für den Online-Abgleich: kompletter Stand lesen und (zusammengeführt) zurückschreiben
export function getState() {
  return state;
}
export function replaceState(next) {
  state = { ...blank(), ...next };
  writeLocal();
}

// Einstellungen eines Kindes (Name, Vorlesen, Freischalten) geändert: Zeitstempel fürs Zusammenführen
export function touchPrefs(pid) {
  profile(pid).prefsAt = Date.now();
}

export function profile(id) {
  const p = (state.profiles[id] = state.profiles[id] || {});
  p.name = p.name || "";
  p.cards = p.cards || {};
  p.lessons = p.lessons || {};
  p.off = p.off || {};
  p.on = p.on || {};
  p.redo = p.redo || {};
  p.streak = p.streak || { count: 0, last: null, jokerWeek: null };
  p.best = p.best || {};
  p.bonus = p.bonus || {};
  p.rev = p.rev || {};
  p.log = p.log || [];
  p.rewards = p.rewards || [];
  p.rewardsGot = p.rewardsGot || {};
  p.zz = p.zz || {};
  p.zz.book = p.zz.book || [];
  p.zz.songs = p.zz.songs || [];
  return p;
}

export function today() {
  const d = new Date();
  return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
}

function addDays(dateStr, n) {
  const d = new Date(dateStr + "T12:00:00");
  d.setDate(d.getDate() + n);
  return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
}

function daysBetween(a, b) {
  return Math.round((new Date(b + "T12:00:00") - new Date(a + "T12:00:00")) / 86400000);
}

// ---------- Lernkartei ----------
export function card(pid, id) {
  return profile(pid).cards[id] || null;
}

// Neuer Inhalt kommt in Kasten 1, morgen wieder dran
export function introduce(pid, id) {
  const p = profile(pid);
  if (!p.cards[id]) p.cards[id] = { box: 1, due: addDays(today(), BOX_DAYS[1]), last: today() };
}

// Richtig: einen Kasten weiter (höchstens einmal pro Tag). Falsch: zurück in Kasten 1.
// Wer mindestens zweimal falsch war, gilt als "Sorgenkind": Es bleibt höchstens in Kasten 2
// (kommt also spätestens alle 2 Tage), bis es dreimal hintereinander richtig war.
export const REV_MAX = 10;
export function grade(pid, id, correct) {
  const p = profile(pid);
  const c = p.cards[id] || { box: 1, due: today(), last: null };
  const t = today();
  c.wrong = c.wrong || 0;
  c.run = c.run || 0;
  if (!correct) {
    c.box = 1;
    c.due = addDays(t, BOX_DAYS[1]);
    c.wrong++;
    c.run = 0;
  } else {
    c.run++;
    if (c.run >= 3) c.wrong = 0;
    if (c.due <= t && c.last !== t) {
      // Fällige Wiederholung richtig: Diamanten laut diaRules (Voreinstellung 1, höchstens 10 pro Tag)
      const r = diaRules(pid);
      const add = Math.min(r.rev, r.revMax - (Number(p.rev[t]) || 0));
      if (p.cards[id] && c.last && add > 0) {
        p.rev[t] = (Number(p.rev[t]) || 0) + add;
        logDia(p, add);
      }
      c.box = Math.min(isTrouble(c) ? 2 : 5, c.box + 1);
      c.due = addDays(t, BOX_DAYS[c.box]);
    }
  }
  c.last = t;
  c.at = Date.now();
  p.cards[id] = c;
}

export function isTrouble(c) {
  return !!c && (c.wrong || 0) >= 2;
}

export function troubleCards(pid) {
  return Object.entries(profile(pid).cards)
    .filter(([, c]) => isTrouble(c))
    .sort((a, b) => b[1].wrong - a[1].wrong)
    .map(([id, c]) => ({ id, ...c }));
}

export function dueCards(pid) {
  const t = today();
  return Object.entries(profile(pid).cards)
    .filter(([, c]) => c.due <= t)
    .sort((a, b) => a[1].box - b[1].box || a[1].due.localeCompare(b[1].due))
    .map(([id]) => id);
}

// ---------- Lektionen ----------
export function lessonDone(pid, unitId, n) {
  return !!(profile(pid).lessons[unitId] || [])[n];
}

export function setLessonDone(pid, unitId, n) {
  const p = profile(pid);
  p.lessons[unitId] = p.lessons[unitId] || [];
  p.lessons[unitId][n] = true;
}

// ---------- Bestehen, Diamanten, Auswertung ----------
export const PASS_DEFAULT = 90;
export function passMark(pid) {
  return Number(profile(pid).pass) || PASS_DEFAULT;
}
export function setPassMark(pid, v) {
  const p = profile(pid);
  p.pass = Number(v);
  p.prefsAt = Date.now();
}

// Diamanten: pro Lektion zählt das beste Ergebnis (höchstens einmal), dazu Tagesboni
// und fällige Wiederholungen aus der Lernkartei (1 pro richtiger Antwort, höchstens 10 am Tag).
// Gibt zurück, wie viele Diamanten neu dazukommen.
export function awardLesson(pid, unitId, n, diamonds) {
  const p = profile(pid);
  p.best[unitId] = p.best[unitId] || {};
  const before = Number(p.best[unitId][n]) || 0;
  if (diamonds > before) p.best[unitId][n] = diamonds;
  const gain = Math.max(0, diamonds - before);
  logDia(p, gain);
  return gain;
}
// Jeder neu verdiente Diamant wird mit Zeitpunkt notiert (Version 53). Das Zockzeit-Konto zählt
// nur Diamanten ab seinem Start. So stimmt es auf allen Geräten, auch wenn sie vorher nicht abgeglichen waren.
function logDia(p, n) {
  if (!(n > 0)) return;
  p.dlog = p.dlog || [];
  p.dlog.push({ id: Date.now().toString(36) + Math.random().toString(36).slice(2, 6), at: Date.now(), n });
}
export function awardDailyBonus(pid) {
  const p = profile(pid);
  if (today() in p.bonus) return 0;
  const n = diaRules(pid).bonus;
  p.bonus[today()] = n;
  logDia(p, n);
  return n;
}
export function diamonds(pid) {
  const p = profile(pid);
  let n = 0;
  for (const v of Object.values(p.bonus)) n += Number(v) || 0;
  for (const v of Object.values(p.rev)) n += Number(v) || 0;
  for (const u of Object.values(p.best)) for (const v of Object.values(u)) n += Number(v) || 0;
  return n;
}

// ---------- Belohnungen (von Eltern festgelegt) ----------
export function addReward(pid, at, text) {
  const p = profile(pid);
  p.rewards.push({ id: Date.now().toString(36), at: Number(at), text: String(text).trim().slice(0, 120) });
  p.rewards.sort((a, b) => a.at - b.at);
  p.prefsAt = Date.now();
}
export function removeReward(pid, id) {
  const p = profile(pid);
  p.rewards = p.rewards.filter((r) => r.id !== id);
  p.prefsAt = Date.now();
}
// Neu erreichte Belohnungen (werden als erreicht markiert)
export function newRewards(pid) {
  const p = profile(pid);
  const d = zzEarned(pid);
  const got = [];
  for (const r of p.rewards) {
    if (d >= r.at && !p.rewardsGot[r.id]) {
      p.rewardsGot[r.id] = Date.now();
      got.push(r);
    }
  }
  return got;
}

// ---------- Zockzeit-Konto (Version 49) ----------
// Jede Gutschrift und Abbuchung ist eine eigene Buchung mit Kennung. So lassen sich die
// Stände mehrerer Geräte zusammenführen, ohne dass Minuten doppelt zählen oder verloren gehen.
// Buchung: { id, at, min, kind, text, pending?, undone?, dias?, borrow?, zins?, rate?, played?, ran?, song?, media? }
// kind: klavier | lied | vorlesen | dia | gift | spiel | deal
export const ZZ_MAX_DEAL = 30;
export const ZZ_RATE_DEFAULT = { entdecker: { dia: 50, min: 15 }, pirat: { dia: 20, min: 15 } };
const zid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 6);

export function zz(pid) {
  return profile(pid).zz;
}
export function zzRate(pid) {
  return zz(pid).rate || ZZ_RATE_DEFAULT[pid] || { dia: 30, min: 15 };
}
export function zzAnton(pid) {
  const v = Number(zz(pid).anton);
  return v >= 1 ? Math.round(v) : 20; // Voreinstellung: 20 richtige Antworten bei Anton = 1 Minute Zockzeit
}
export function zzInterest(pid) {
  const v = zz(pid).interest;
  return v === undefined ? 50 : Number(v);
}
// Diamanten-Regeln je Kind (Version 60), im Elternbereich änderbar. Gelten nur für neu verdiente Diamanten.
export const DIA_DEFAULT = { top: 3, pass: 2, fail: 1, test: 2, en: 2, probe: [6, 4, 2, 1, 1, 1], rev: 1, revMax: 10, bonus: 1 };
export function diaRules(pid) {
  const d = (profile(pid).zz || {}).dr || {};
  const out = { ...DIA_DEFAULT };
  for (const k of Object.keys(DIA_DEFAULT)) {
    if (k === "probe") {
      if (Array.isArray(d.probe) && d.probe.length === 6) out.probe = d.probe.map((v) => Math.max(0, Math.round(Number(v) || 0)));
    } else if (d[k] !== undefined && Number(d[k]) >= 0) out[k] = Math.round(Number(d[k]));
  }
  return out;
}
export function zzSet(pid, key, val) {
  const z = zz(pid);
  z[key] = val;
  z.setAt = Date.now();
}
// Gültige Buchungen in zeitlicher Reihenfolge
export function zzEntries(pid) {
  return zz(pid).book.filter((b) => !b.undone).sort((a, b) => a.at - b.at);
}
export function zzPending(pid) {
  return zzEntries(pid).filter((b) => b.pending);
}
// Kontostand und offener Vorschuss, aus den Buchungen berechnet
export function zzStatus(pid) {
  let bal = 0;
  let deal = null;
  for (const b of zzEntries(pid)) {
    if (b.pending) continue;
    bal += Number(b.min) || 0;
    if (b.kind === "deal") deal = { ...b, used: false };
    else if (deal && b.kind === "spiel") deal.used = true;
    if (deal && deal.used && bal >= 0) deal = null;
  }
  return { balance: bal, deal };
}
// Wie weit darf abgebucht werden? Ohne Vorschuss bis 0, mit Vorschuss bis -(geliehen + Zinsen).
export function zzFloor(pid) {
  const { deal } = zzStatus(pid);
  return deal ? -(Number(deal.borrow) + Number(deal.zins)) : 0;
}
export function zzAdd(pid, entry) {
  const b = { id: zid(), at: Date.now(), ...entry };
  zz(pid).book.push(b);
  return b;
}
export function zzConfirm(pid, id, min) {
  const b = zz(pid).book.find((x) => x.id === id);
  if (!b) return;
  b.min = Math.max(0, Math.round(Number(min) || 0));
  delete b.pending;
  b.okAt = Date.now();
}
export function zzUndo(pid, id) {
  const b = zz(pid).book.find((x) => x.id === id);
  if (b) b.undone = Date.now();
}
// Diamanten zum Eintauschen: verdient minus schon eingetauscht. Beim ersten Mal (Start des Kontos)
// zählen die bisherigen Diamanten als eingetauscht, das Konto startet also bei 0.
export function zzInit(pid) {
  const z = zz(pid);
  if (!z.diaFrom) {
    z.diaFrom = Date.now();
    z.diaStart = diamonds(pid);
  }
}
// Eltern: Diamanten fürs Konto jetzt auf 0 setzen (bisher Verdientes gilt als eingetauscht)
export function zzDiaReset(pid) {
  const z = zz(pid);
  z.diaFrom = Date.now();
  z.diaStart = 0;
}
// Seit Kontostart verdiente Diamanten (alte vor dem Start zählen nicht)
export function zzEarned(pid) {
  const p = profile(pid);
  const z = zz(pid);
  if (!z.diaFrom) return 0;
  return (p.dlog || []).filter((d) => d.at >= z.diaFrom).reduce((n, d) => n + (Number(d.n) || 0), 0);
}
export function zzDiamonds(pid) {
  const z = zz(pid);
  if (!z.diaFrom) return 0;
  const earned = zzEarned(pid);
  const traded = zzEntries(pid).filter((b) => b.kind === "dia" && b.at >= z.diaFrom).reduce((n, b) => n + (Number(b.dias) || 0), 0);
  return Math.max(0, earned - traded);
}
// Wie oft der Kurs voll ist (z. B. 2 × 50 💎)
export function zzTradeable(pid) {
  const r = zzRate(pid);
  return r.dia > 0 ? Math.floor(zzDiamonds(pid) / r.dia) : 0;
}
export function zzTrade(pid) {
  const r = zzRate(pid);
  const n = zzTradeable(pid);
  if (!n) return null;
  return zzAdd(pid, { kind: "dia", dias: n * r.dia, min: n * r.min, text: `Learnino ${n * r.dia} 💎` });
}
export function zzSong(pid, name) {
  const z = zz(pid);
  const key = String(name).trim().slice(0, 40);
  let s = z.songs.find((x) => x.name.toLowerCase() === key.toLowerCase());
  if (!s) {
    s = { id: zid(), name: key, at: Date.now() };
    z.songs.push(s);
  }
  return s;
}

// ---------- Notenspiegel für Proben ----------
export const GRADE_DEFAULT = [95, 80, 65, 50, 25]; // ab so viel % gibt es Note 1, 2, 3, 4, 5; darunter 6
export function gradeScale() {
  const g = state.settings.grades;
  return Array.isArray(g) && g.length === 5 ? g.map(Number) : GRADE_DEFAULT;
}
export function setGradeScale(list) {
  state.settings.grades = list.map(Number);
  state.settings.at = Date.now();
}
export function gradeFor(pct) {
  const g = gradeScale();
  for (let i = 0; i < 5; i++) if (pct >= g[i]) return i + 1;
  return 6;
}

// Falsch angetippte Antwort merken (für die Auswertung im Elternbereich)
export function missPick(pid, id, picked) {
  const p = profile(pid);
  const c = p.cards[id] || (p.cards[id] = { box: 1, due: today(), last: null });
  c.miss = (c.miss || 0) + 1;
  if (picked !== undefined && picked !== null && String(picked).trim()) {
    const k = String(picked).trim().slice(0, 40);
    c.picks = c.picks || {};
    c.picks[k] = (c.picks[k] || 0) + 1;
  }
  c.at = Date.now();
}

// Ein Durchgang einer Lektion (Kind, Datum, Ergebnis, Fehlklicks, Dauer)
export function logAttempt(pid, entry) {
  const p = profile(pid);
  p.log.push({ id: Date.now().toString(36) + Math.random().toString(36).slice(2, 6), at: Date.now(), ...entry });
  if (p.log.length > 400) p.log = p.log.slice(-400);
}

export function totalStars(pid) {
  return Object.values(profile(pid).lessons).reduce((n, l) => n + l.filter(Boolean).length, 0);
}

// ---------- Freischalten (Standard: an, außer der Inhalt ist für das Kind nicht vorgesehen) ----------
export function isEnabled(pid, id, byDefault = true) {
  const p = profile(pid);
  if (p.off[id]) return false;
  if (p.on[id]) return true;
  return byDefault;
}

export function setEnabled(pid, id, on) {
  const p = profile(pid);
  p.prefsAt = Date.now();
  if (on) {
    delete p.off[id];
    p.on[id] = true;
  } else {
    p.off[id] = true;
    delete p.on[id];
  }
}

// ---------- Foto-Aufgaben, die Eltern mit "nochmal" zurückgegeben haben ----------
export function setRedo(pid, taskId, on) {
  const p = profile(pid);
  p.prefsAt = Date.now();
  if (on) p.redo[taskId] = today();
  else delete p.redo[taskId];
}

export function redoTasks(pid) {
  return Object.keys(profile(pid).redo);
}

// ---------- Tagesserie (ein Joker pro Woche) ----------
function weekId(dateStr) {
  const d = new Date(dateStr + "T12:00:00");
  const jan1 = new Date(d.getFullYear(), 0, 1);
  return d.getFullYear() + "-" + Math.ceil(((d - jan1) / 86400000 + jan1.getDay() + 1) / 7);
}

export function touchStreak(pid) {
  const s = profile(pid).streak;
  const t = today();
  if (s.last === t) return s;
  if (!s.last) s.count = 1;
  else {
    const gap = daysBetween(s.last, t);
    if (gap === 1) s.count++;
    else if (gap === 2 && s.jokerWeek !== weekId(t)) {
      s.count++;
      s.jokerWeek = weekId(t);
    } else s.count = 1;
  }
  s.last = t;
  return s;
}

export function streakCount(pid) {
  const s = profile(pid).streak;
  if (!s.last) return 0;
  const gap = daysBetween(s.last, today());
  if (gap <= 1) return s.count;
  if (gap === 2 && s.jokerWeek !== weekId(today())) return s.count;
  return 0;
}

// ---------- Sichern / Laden ----------
export function exportFile() {
  save();
  return new File([JSON.stringify(state, null, 1)], "learnino-fortschritt-" + today() + ".json", { type: "application/json" });
}

export function importData(text) {
  const parsed = JSON.parse(text);
  if (!parsed || typeof parsed !== "object" || !parsed.profiles) throw new Error("Keine Learnino-Datei");
  if ((parsed.version || 1) < 2) throw new Error("Alte Version");
  state = { ...blank(), ...parsed };
  save();
}

export function savedAt() {
  return state.savedAt;
}

// Das Zockzeit-Konto bleibt beim Zurücksetzen des Lernstands erhalten; Diamanten zählen ab 0 neu.
function keepZz(z) {
  if (!z) return undefined;
  return { ...z, diaFrom: z.diaFrom ? Date.now() : undefined, diaStart: 0 };
}

// Zurücksetzen merkt sich den Zeitpunkt, damit der Online-Abgleich den alten Stand nicht zurückholt
export function resetProfile(pid) {
  const keep = state.profiles[pid] || {};
  state.profiles[pid] = { name: keep.name, voice: keep.voice, pass: keep.pass, prefsAt: keep.prefsAt, resetAt: Date.now(), zz: keepZz(keep.zz) };
  save();
}

export function resetAll() {
  const ids = Object.keys(state.profiles);
  const old = state.profiles;
  state = blank();
  for (const id of ids) state.profiles[id] = { name: old[id].name, voice: old[id].voice, pass: old[id].pass, prefsAt: old[id].prefsAt, resetAt: Date.now(), zz: keepZz(old[id].zz) };
  save();
}
