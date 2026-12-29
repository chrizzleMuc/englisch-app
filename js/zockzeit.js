// Zockzeit-Konto "Belohnungen" (Version 49, Wunsch Christin):
// Kinder verdienen Zockzeit mit Klavier, Komponieren, Vorlesen und Learnino-Diamanten.
// Jede Gutschrift aus Klavier/Vorlesen bestätigt ein Elternteil mit dem Eltern-Code.
// Gezockte Minuten bucht ein Elternteil von Hand ab. Es gibt KEINEN Countdown fürs Zocken.

import * as store from "./store.js";
import * as media from "./zzmedia.js";

let ctx = null; // { render, esc, $, on, pic, chime, pname, profiles, showProfiles, checkPin, showParents }
export function init(c) {
  ctx = c;
}

const KIND = {
  klavier: { icon: "🎹", title: "Klavier üben", short: "Klavier" },
  lied: { icon: "🎼", title: "Ich komponiere", short: "Komponiert" },
  vorlesen: { icon: "📖", title: "Vorlesen", short: "Vorgelesen" },
  dia: { icon: "💎", title: "Learnino", short: "Learnino" },
  gift: { icon: "🎁", title: "Geschenkt", short: "Geschenkt" },
  anton: { icon: "📚", title: "Anton", short: "Anton" },
  spiel: { icon: "🎮", title: "Gezockt", short: "Gezockt" },
  deal: { icon: "🤝", title: "Vorschuss-Deal", short: "Deal" }
};
const canCompose = (pid) => pid === "pirat";
const RUN_KEY = "learnino-zz-lauf";
const SAMPLE_FIRST = 60; // erste Hörprobe nach 1 Minute Spielen
const SAMPLE_EVERY = 600; // danach alle 10 Minuten
const SAMPLE_LEN = 10000; // 10 Sekunden
// Vorlesen: Mikrofon nur für kurze Proben an, zu zufälligen Zeitpunkten (Version 63)
const READ_LEN = 15000; // 15 Sekunden
const readFirst = () => 45 + Math.random() * 45; // erste Probe nach 45–90 s
const readNext = () => 180 + Math.random() * 120; // danach alle 3–5 Minuten

const mins = (sec) => Math.round(sec / 60);
const clock = (sec) => `${Math.floor(sec / 60)}:${String(Math.floor(sec % 60)).padStart(2, "0")}`;
const signed = (n) => (n > 0 ? "+" + n : n < 0 ? "−" + Math.abs(n) : "0");
const kidName = (pid) => {
  const p = ctx.profiles.find((x) => x.id === pid);
  return p ? ctx.pname(p) : pid;
};
function dayLabel(at) {
  const d = new Date(at);
  const t = new Date();
  const y = new Date(Date.now() - 86400000);
  if (d.toDateString() === t.toDateString()) return "Heute";
  if (d.toDateString() === y.toDateString()) return "Gestern";
  return d.toLocaleDateString("de-DE", { day: "numeric", month: "numeric" });
}

// Eigene Farbwelt für den Belohnungsbereich
function page(html) {
  const s = ctx.render(html);
  document.body.classList.add("zz-theme");
  return s;
}

// Eltern-Code-Feld mit Prüfung. Gibt eine Funktion zurück, die true liefert, wenn der Code stimmt.
function pinField(id = "zzpin") {
  return `<input id="${id}" class="input pin-input zz-pin" type="password" inputmode="numeric" pattern="[0-9]*" autocomplete="off" maxlength="8" placeholder="Eltern-Code">
    <p class="small pin-msg" id="${id}msg"></p>`;
}
async function pinOk(id = "zzpin") {
  const r = await ctx.checkPin(ctx.$(id).value.trim());
  const msg = ctx.$(id + "msg");
  if (r === "ok") return true;
  ctx.$(id).value = "";
  msg.textContent = r === "nopin" ? "Es gibt noch keinen Eltern-Code. Bitte zuerst im Elternbereich festlegen." : r === "locked" ? "Zu oft falsch. Eine Minute warten." : "Falscher Code.";
  return false;
}

// ---------- Einstieg: Kind wählen ----------
export function showChoose() {
  recoverRun();
  page(`
    <div class="screen zz">
      <header class="bar"><button class="icon-btn back-btn" id="back" aria-label="Zurück"><span class="back-arrow">←</span></button><span class="who">${ctx.pic("🎮")} Belohnungen</span></header>
      <p class="sub">Wessen Zockzeit-Konto?</p>
      <div class="profiles">
        ${ctx.profiles.map((p) => `<button class="profile-card" data-id="${p.id}"><span class="pname">${ctx.esc(ctx.pname(p))}</span>${ctx.pname(p) !== p.title ? `<span class="pclass">${ctx.esc(p.title)}</span>` : ""}</button>`).join("")}
      </div>
    </div>`);
  ctx.$("back").onclick = ctx.showProfiles;
  ctx.on(".profile-card", "click", (e) => {
    ctx.chime("pop");
    showAccount(e.currentTarget.dataset.id);
  });
}

// ---------- Konto eines Kindes ----------
// Welche Übersicht gerade offen ist: Nur diese wird bei neuem Stand von anderen Geräten neu gezeichnet
let shownAccount = null;
export function refresh() {
  if (shownAccount && document.body.classList.contains("zz-theme") && document.getElementById("zzacc")) showAccount(shownAccount);
}

export function showAccount(pid) {
  shownAccount = pid;
  store.zzInit(pid);
  const { balance, deal } = store.zzStatus(pid);
  const pend = store.zzPending(pid);
  const rate = store.zzRate(pid);
  const dias = store.zzDiamonds(pid);
  const tradeN = store.zzTradeable(pid);
  const hist = store.zzEntries(pid).filter((b) => !b.pending).reverse().slice(0, 12);
  const acts = ["klavier", ...(canCompose(pid) ? ["lied"] : []), "vorlesen"];
  page(`
    <div class="screen zz">
      <header class="bar"><button class="icon-btn back-btn" id="back" aria-label="Zurück"><span class="back-arrow">←</span></button><span class="who">Zockzeit · ${ctx.esc(kidName(pid))}</span></header>
      <section class="zz-card zz-balance" id="zzacc">
        <p class="small">Auf deinem Konto</p>
        <p class="zz-big ${balance < 0 ? "neg" : ""}">${signed(balance)} <small>Min.</small></p>
        <p class="small">${deal ? `🤝 Vorschuss offen: Bei 0 ist er abbezahlt.` : "kein Vorschuss offen"}</p>
      </section>
      <div class="row zz-row zz-quick">
        <button class="wide-btn" id="bookgift" aria-label="Zeit schenken">🔒 ${ctx.pic("🎁")}</button>
        <button class="wide-btn" id="bookplay" aria-label="Abbuchen">🔒 ${ctx.pic("🎮")}</button>
      </div>
      ${pend.map((b) => `<button class="zz-card zz-pending" data-id="${b.id}">${ctx.pic(KIND[b.kind].icon)}<span><b>${ctx.esc(KIND[b.kind].short)}: ${mins(b.played ?? b.ran)} Min.</b><small>wartet auf Mama · antippen zum Bestätigen</small></span></button>`).join("")}
      <section class="zz-card zz-dia">
        <span class="zz-gem"><img class="emo" src="img/emoji/1f48e.webp" alt=""></span>
        <span><b>${dias} 💎 gesammelt</b><small>${rate.dia} 💎 = ${rate.min} Min. Zockzeit${tradeN ? "" : ` · noch ${rate.dia - (dias % rate.dia)} 💎`}</small></span>
        ${tradeN ? `<button class="go-btn zz-trade" id="trade">+${tradeN * rate.min} Min.</button>` : ""}
      </section>
      <p class="zz-label">Womit willst du Zeit verdienen?</p>
      ${acts.map((k) => `<button class="zz-act" data-k="${k}">${ctx.pic(KIND[k].icon)}<span>${KIND[k].title}</span><em>1 : 1</em></button>`).join("")}
      <div class="row zz-row">
        <button class="wide-btn" id="deal">${ctx.pic("🤝")} Vorschuss-Deal</button>
        ${canCompose(pid) ? `<button class="wide-btn" id="songs">${ctx.pic("🎼")} Meine Lieder</button>` : ""}
      </div>
      <section class="zz-card zz-hist">
        <h3>Verlauf</h3>
        ${hist.length ? hist.map((b) => `<div><span>${dayLabel(b.at)} · ${ctx.esc(histText(b))}</span><b class="${b.min > 0 ? "plus" : b.min < 0 ? "minus" : ""}">${signed(b.min)}</b></div>`).join("") : `<p class="small">Noch nichts gebucht.</p>`}
      </section>
    </div>`);
  ctx.$("back").onclick = showChoose;
  ctx.on(".zz-act", "click", (e) => {
    const k = e.currentTarget.dataset.k;
    if (k === "lied") showSongPick(pid);
    else showTimer(pid, k);
  });
  ctx.on(".zz-pending", "click", (e) => showConfirm(pid, e.currentTarget.dataset.id));
  if (ctx.$("trade")) ctx.$("trade").onclick = () => {
    const b = store.zzTrade(pid);
    store.save();
    if (b) {
      ctx.chime("win");
      showAccount(pid);
    }
  };
  ctx.$("deal").onclick = () => showDeal(pid);
  if (ctx.$("songs")) ctx.$("songs").onclick = () => showSongs(pid);
  ctx.$("bookgift").onclick = () => showBookGate(pid, "gift");
  ctx.$("bookplay").onclick = () => showBookGate(pid, "spiel");
}

function histText(b) {
  const k = KIND[b.kind] || { short: b.kind };
  if (b.kind === "klavier") return b.played === undefined ? `Klavier (${mins(b.ran || 0)} Min., ohne Mikrofon)` : `Klavier (${mins(b.played)} von ${mins(b.ran || 0)} Min. gespielt)`;
  if (b.kind === "lied") return `Komponiert: ${b.song || "Lied"}`;
  if (b.kind === "vorlesen") return `Vorgelesen${b.text ? ": " + b.text : ""}`;
  if (b.kind === "gift") return `${b.text || "Geschenkt"}`;
  if (b.kind === "anton") return `Anton: ${b.n} ✓ richtig${b.text ? " · " + b.text : ""}`;
  if (b.kind === "spiel") return `Gezockt${b.text ? " · " + b.text : ""}`;
  return b.text || k.short;
}

// ---------- Komponieren: Lied wählen oder neu benennen ----------
function showSongPick(pid) {
  const songs = store.zz(pid).songs.slice().sort((a, b) => b.at - a.at);
  page(`
    <div class="screen zz">
      <header class="bar"><button class="icon-btn back-btn" id="back" aria-label="Zurück"><span class="back-arrow">←</span></button><span class="who">${ctx.pic("🎼")} Ich komponiere</span></header>
      <section class="zz-card">
        <h3>Wie heißt dein Lied?</h3>
        <input class="input" id="song" maxlength="40" placeholder="z. B. Der wilde Drache" autocomplete="off">
        ${songs.length ? `<p class="small">Oder weiter an:</p><div class="zz-chips">${songs.slice(0, 8).map((s) => `<button class="zz-chip song-old" data-n="${ctx.esc(s.name)}">${ctx.esc(s.name)}</button>`).join("")}</div>` : ""}
      </section>
      <button class="go-btn" id="go">Los geht's</button>
      <p class="small" id="msg"></p>
    </div>`);
  ctx.$("back").onclick = () => showAccount(pid);
  ctx.on(".song-old", "click", (e) => (ctx.$("song").value = e.currentTarget.dataset.n));
  ctx.$("go").onclick = () => {
    const name = ctx.$("song").value.trim();
    if (!name) return (ctx.$("msg").textContent = "Gib deinem Lied zuerst einen Namen.");
    const s = store.zzSong(pid, name);
    store.save();
    showTimer(pid, "lied", { song: s.name, songId: s.id });
  };
}

// ---------- Timer: Kreis füllt sich (kein Countdown) ----------
let run = null;

function saveRun() {
  if (!run) return;
  try {
    localStorage.setItem(RUN_KEY, JSON.stringify({ id: run.id, pid: run.pid, kind: run.kind, ran: elapsed(), played: Math.round(run.played), song: run.song, songId: run.songId, text: run.text, media: run.media }));
  } catch (e) {
    /* egal */
  }
}
function clearRun() {
  try {
    localStorage.removeItem(RUN_KEY);
  } catch (e) {
    /* egal */
  }
}
// App wurde während eines laufenden Timers geschlossen: als "wartet auf Mama" ablegen
export function recoverRun() {
  if (run) return;
  let r = null;
  try {
    r = JSON.parse(localStorage.getItem(RUN_KEY) || "null");
  } catch (e) {
    r = null;
  }
  if (!r || !r.pid) return;
  clearRun();
  if (store.zz(r.pid).book.some((b) => b.id === r.id)) return;
  addPending(r, true);
}
function addPending(r, broken = false) {
  const b = store.zzAdd(r.pid, {
    id: r.id, kind: r.kind, pending: true, min: 0,
    ran: Math.round(r.ran), played: r.kind === "klavier" && r.played !== undefined && r.played !== null ? Math.round(r.played) : undefined,
    song: r.song, songId: r.songId, text: (r.text || "").slice(0, 60) || undefined, media: r.media && r.media.length ? r.media : undefined, broken: broken || undefined
  });
  store.save();
  return b;
}
const elapsed = () => (run ? run.acc + (run.paused ? 0 : (Date.now() - run.since) / 1000) : 0);

async function wake(on) {
  try {
    if (on && "wakeLock" in navigator) run.lock = await navigator.wakeLock.request("screen");
    else if (!on && run && run.lock) {
      run.lock.release();
      run.lock = null;
    }
  } catch (e) {
    /* nicht unterstützt */
  }
}
document.addEventListener("visibilitychange", () => {
  if (run && !run.paused && document.visibilityState === "visible") wake(true);
});

function ring(sec) {
  const R = 115;
  const C = 2 * Math.PI * R;
  const lap = 30 * 60; // ein voller Kreis = 30 Minuten
  const frac = (sec % lap) / lap;
  return `<svg class="zz-ring" viewBox="0 0 270 270" aria-hidden="true">
    <circle cx="135" cy="135" r="${R}" class="track"/>
    <circle cx="135" cy="135" r="${R}" class="fill" stroke-dasharray="${C}" stroke-dashoffset="${C * (1 - frac)}" transform="rotate(-90 135 135)"/>
  </svg>`;
}
function ringUpdate(sec) {
  const f = document.querySelector(".zz-ring .fill");
  if (!f) return;
  const lap = 30 * 60;
  const C = 2 * Math.PI * 115;
  f.setAttribute("stroke-dashoffset", C * (1 - (sec % lap) / lap));
  const laps = Math.floor(sec / lap);
  const l = document.getElementById("laps");
  if (l) l.textContent = laps ? `${"●".repeat(Math.min(laps, 6))} ${laps} × 30 Min. voll` : "";
}

function showTimer(pid, kind, extra = {}) {
  const isPiano = kind === "klavier";
  const screen = page(`
    <div class="screen zz zz-timer">
      <header class="bar"><button class="icon-btn back-btn" id="back" aria-label="Abbrechen"><span class="back-arrow">←</span></button><span class="who">${ctx.pic(KIND[kind].icon)} ${kind === "lied" ? ctx.esc(extra.song) : KIND[kind].title}</span></header>
      ${kind === "vorlesen" ? `<input class="input" id="book" maxlength="60" placeholder="Was liest du? (freiwillig)" autocomplete="off">` : ""}
      <div class="zz-ringbox" id="ringbox">${ring(0)}<div class="zz-time"><b id="time">0:00</b><span>${isPiano ? "Minuten am Klavier" : kind === "lied" ? "Minuten komponiert" : "Minuten vorgelesen"}</span></div></div>
      <p class="zz-laps" id="laps"></p>
      ${kind === "vorlesen" ? `<p class="small zz-hint" id="readmic">🎙 Mikrofon wird vorbereitet …</p>` : ""}
      ${isPiano ? `<section class="zz-card zz-mic"><span id="micicon">${ctx.pic("🎹")}</span><span><b id="micstate">Mikrofon startet …</b><small id="played">wirklich gespielt: 0 Min.</small></span><span class="zz-meter"><i id="meter"></i></span></section>` : ""}
      <div class="row zz-row">
        <button class="wide-btn" id="pause">⏸ Pause</button>
        <button class="go-btn" id="done">Fertig</button>
      </div>
      <p class="small zz-hint">${isPiano ? "Ab der ersten Minute und dann alle 10 Minuten wird eine kurze Hörprobe (10 Sekunden) für Mama gespeichert. Der Bildschirm bleibt an." : kind === "vorlesen" ? "Vorlesen zählt, Hausaufgaben (Leseblätter) zählen nicht. Ab und zu nimmt die App 15 Sekunden auf, damit Mama reinhören kann. Mama bestätigt am Ende." : "Hier hört die App nicht mit. Am Ende zeigst du Mama dein Notenblatt oder spielst es kurz vor."}</p>
    </div>`);
  run = { id: Date.now().toString(36) + "r", pid, kind, acc: 0, since: Date.now(), paused: false, played: 0, lastSound: 0, nextSample: SAMPLE_FIRST, media: [], song: extra.song, songId: extra.songId, text: "", screen };
  const r = run;
  wake(true);
  saveRun();
  let mic = null;
  if (kind === "vorlesen") {
    r.nextClip = readFirst();
    media.askMic().then((ok) => {
      if (run !== r) return;
      r.noClip = !ok;
      const el = ctx.$("readmic");
      if (el) el.textContent = ok ? "🎙 Ab und zu werden 15 Sekunden für Mama aufgenommen." : "Kein Mikrofon: Es werden keine Hörproben aufgenommen.";
    });
  }
  if (isPiano) {
    media.listen(store.zz(pid).mic ?? 50).then((m) => {
      if (run !== r) return m && m.stop();
      mic = m;
      r.mic = m;
      if (!m) {
        r.noMic = true;
        ctx.$("micstate").textContent = "Kein Mikrofon: Uhr läuft ohne Prüfung";
      }
    });
  }
  let last = Date.now();
  const tick = () => {
    if (run !== r) return clearInterval(iv);
    const now = Date.now();
    const dt = (now - last) / 1000;
    last = now;
    const sec = elapsed();
    if (mic && !r.paused) {
      const lv = mic.level();
      if (lv.on) r.lastSound = now;
      const hearing = now - r.lastSound < 2500; // kurze Pausen zwischen Tönen zählen mit
      if (hearing) r.played += dt;
      ctx.$("meter").style.height = Math.round(Math.min(1, lv.v) * 100) + "%";
      ctx.$("micstate").textContent = hearing ? "Ich höre Klavier 🎵" : "Ich höre nichts …";
      ctx.$("played").textContent = `wirklich gespielt: ${mins(r.played)} Min.`;
      if (r.played >= r.nextSample && !r.sampling) {
        r.sampling = true;
        r.nextSample += SAMPLE_EVERY;
        mic.sample(SAMPLE_LEN).then(async (blob) => {
          r.sampling = false;
          if (!blob) return;
          const id = await media.add({ pid, run: r.id, type: "audio", blob });
          if (id) {
            r.media.push(id);
            saveRun();
          }
        });
      }
    }
    if (kind === "vorlesen" && r.noClip === false && !r.paused && !r.clip && sec >= r.nextClip) {
      r.nextClip = sec + readNext();
      const el = ctx.$("readmic");
      if (el) el.textContent = "🔴 Nimmt gerade 15 Sekunden auf …";
      media.recordUntil(READ_LEN).then(async (h) => {
        if (!h) return;
        r.clip = h;
        const blob = await h.result;
        r.clip = null;
        const e2 = ctx.$("readmic");
        if (e2) e2.textContent = "🎙 Ab und zu werden 15 Sekunden für Mama aufgenommen.";
        if (!blob) return;
        const id = await media.add({ pid, run: r.id, type: "audio", blob });
        if (id) {
          r.media.push(id);
          if (run === r) saveRun();
        }
      });
    }
    if (ctx.$("time")) ctx.$("time").textContent = clock(sec);
    ringUpdate(sec);
    if (Math.floor(sec) % 5 === 0) saveRun();
  };
  const iv = setInterval(tick, 250);
  const stop = () => {
    clearInterval(iv);
    if (mic) mic.stop();
    if (r.clip) r.clip.stop();
    wake(false);
    run = null;
  };
  ctx.$("pause").onclick = () => {
    if (r.paused) {
      r.paused = false;
      r.since = Date.now();
      ctx.$("pause").textContent = "⏸ Pause";
      wake(true);
    } else {
      r.acc = elapsed();
      r.paused = true;
      ctx.$("pause").textContent = "▶ Weiter";
      if (mic) ctx.$("micstate").textContent = "Pause";
      wake(false);
    }
    saveRun();
  };
  ctx.$("back").onclick = () => {
    if (elapsed() > 30 && !confirm("Abbrechen? Die Zeit wird dann nicht gutgeschrieben.")) return;
    stop();
    clearRun();
    media.removeRun(r.id);
    showAccount(pid);
  };
  ctx.$("done").onclick = () => {
    const rec = { id: r.id, pid, kind, ran: elapsed(), played: r.noMic ? undefined : r.played, song: r.song, songId: r.songId, text: ctx.$("book")?.value.trim(), media: r.media };
    stop();
    clearRun();
    if (rec.ran < 30) return showAccount(pid);
    const b = addPending(rec);
    showConfirm(pid, b.id);
  };
}

// ---------- Fertig: Mama bestätigt ----------
async function showConfirm(pid, id) {
  const b = store.zz(pid).book.find((x) => x.id === id);
  if (!b || !b.pending) return showAccount(pid);
  const suggest = mins(b.kind === "klavier" && b.played !== undefined ? b.played : b.ran);
  const isSong = b.kind === "lied";
  page(`
    <div class="screen zz">
      <header class="bar"><button class="icon-btn back-btn" id="back" aria-label="Zurück"><span class="back-arrow">←</span></button><span class="who">Super gemacht!</span></header>
      <section class="zz-card zz-balance">
        <span class="zz-bigicon">${ctx.pic(KIND[b.kind].icon)}</span>
        <p class="zz-big">${suggest} <small>Min.</small></p>
        <p class="small">${b.kind === "klavier" ? (b.played === undefined ? "Uhr lief ohne Mikrofon" : `wirklich gespielt · Uhr lief ${mins(b.ran)} Min.`) : isSong ? `an „${ctx.esc(b.song)}“ komponiert` : b.text ? `vorgelesen: ${ctx.esc(b.text)}` : "vorgelesen"}${b.broken ? " · App wurde zwischendurch geschlossen" : ""}</p>
      </section>
      ${isSong ? `<section class="zz-card"><h3>Zeig Mama, was entstanden ist</h3>
        <div class="row zz-row">
          <label class="wide-btn file-btn">${ctx.pic("📷")} Notenblatt<input type="file" id="photo" accept="image/*" capture="environment" hidden></label>
          <button class="wide-btn" id="rec">🎙 Vorspielen</button>
        </div><div id="songmedia" class="zz-media"></div></section>` : ""}
      <section class="zz-card" id="samplebox" ${b.kind === "klavier" || b.kind === "vorlesen" ? "" : "hidden"}><h3>Hörproben</h3><div id="samples" class="zz-chips"><p class="small">Lade …</p></div></section>
      <section class="zz-card">
        <h3>🔒 Mama bestätigt</h3>
        <div class="zz-line"><span>Gutschreiben:</span><input class="input zz-num" id="min" inputmode="numeric" maxlength="3" value="${suggest}"><span>Min.</span></div>
        ${pinField()}
      </section>
      <button class="go-btn" id="ok">Aufs Konto</button>
      <div class="row zz-row"><button class="wide-btn" id="later">Später bestätigen</button><button class="wide-btn danger" id="drop">Verwerfen</button></div>
    </div>`);
  ctx.$("back").onclick = ctx.$("later").onclick = () => showAccount(pid);
  const fillMedia = async () => {
    const list = await media.forRun(b.id);
    const aud = list.filter((m) => m.type === "audio");
    const box = ctx.$("samples");
    if (box) box.innerHTML = aud.length ? aud.map((m, i) => `<button class="zz-chip zz-play" data-id="${m.id}">▶ ${i + 1}</button>`).join("") : `<p class="small">Keine Hörprobe (zu kurz oder kein Mikrofon).</p>`;
    if (isSong) {
      ctx.$("songmedia").innerHTML = list.map((m) => (m.type === "photo" ? `<img src="${URL.createObjectURL(m.blob)}" alt="Notenblatt">` : `<button class="zz-chip zz-play" data-id="${m.id}">▶ Vorgespielt</button>`)).join("");
    }
    ctx.on(".zz-play", "click", (e) => media.play(Number(e.currentTarget.dataset.id)));
  };
  fillMedia();
  if (isSong) {
    ctx.$("photo").onchange = async (e) => {
      const f = e.target.files[0];
      if (!f) return;
      const mid = await media.add({ pid, run: b.id, song: b.songId, type: "photo", blob: await media.shrink(f) });
      if (mid) b.media = [...(b.media || []), mid];
      store.save();
      fillMedia();
    };
    ctx.$("rec").onclick = async () => {
      const btn = ctx.$("rec");
      if (btn.dataset.on) return btn._stop && btn._stop();
      const r = await media.recordUntil(60000, () => {
        btn.dataset.on = "";
        btn.textContent = "🎙 Vorspielen";
      });
      if (!r) return alert("Das Mikrofon geht hier leider nicht.");
      btn.dataset.on = "1";
      btn.textContent = "⏹ Stopp";
      btn._stop = r.stop;
      const blob = await r.result;
      delete btn.dataset.on;
      btn.textContent = "🎙 Nochmal vorspielen";
      if (!blob) return;
      const mid = await media.add({ pid, run: b.id, song: b.songId, type: "audio", blob });
      if (mid) b.media = [...(b.media || []), mid];
      store.save();
      fillMedia();
    };
  }
  ctx.$("ok").onclick = async () => {
    const m = parseInt(ctx.$("min").value, 10);
    if (!(m >= 0 && m <= 300)) return (ctx.$("zzpinmsg").textContent = "Bitte die Minuten als Zahl eingeben.");
    if (!(await pinOk())) return;
    store.zzConfirm(pid, id, m);
    store.save();
    ctx.chime("win");
    showAccount(pid);
  };
  ctx.$("drop").onclick = async () => {
    if (!(await pinOk())) return;
    if (!confirm("Diese Zeit wirklich verwerfen?")) return;
    store.zzUndo(pid, id);
    store.save();
    showAccount(pid);
  };
}

// ---------- Vorschuss-Deal ----------
function showDeal(pid) {
  const { balance, deal } = store.zzStatus(pid);
  if (deal) {
    page(`
      <div class="screen zz">
        <header class="bar"><button class="icon-btn back-btn" id="back" aria-label="Zurück"><span class="back-arrow">←</span></button><span class="who">${ctx.pic("🤝")} Vorschuss-Deal</span></header>
        <section class="zz-card"><h3>Du hast schon einen Deal</h3>
          <p>${ctx.esc(deal.text || "")}</p>
          <p>Neuer Deal erst, wenn dein Konto wieder bei 0 oder darüber ist. ${balance < 0 ? `Dir fehlen noch <b>${-balance} Min.</b>` : ""}</p>
        </section>
      </div>`);
    ctx.$("back").onclick = () => showAccount(pid);
    return;
  }
  let borrow = 30;
  let rate = store.zzInterest(pid);
  page(`
    <div class="screen zz">
      <header class="bar"><button class="icon-btn back-btn" id="back" aria-label="Zurück"><span class="back-arrow">←</span></button><span class="who">${ctx.pic("🤝")} Vorschuss-Deal</span></header>
      <section class="zz-card"><h3>Wie viel brauchst du?</h3>
        <div class="zz-chips" id="amt">${[10, 15, 20, 30].map((v) => `<button class="zz-chip" data-v="${v}">${v}</button>`).join("")}</div>
        <p class="small">höchstens ${store.ZZ_MAX_DEAL} Min. · nur ein Deal auf einmal</p>
      </section>
      <section class="zz-card zz-sum" id="sum"></section>
      <section class="zz-card"><h3>🔒 Mama</h3>
        <div class="zz-line"><span>Zinsen</span><div class="zz-chips" id="rate">${[0, 25, 50, 100].map((v) => `<button class="zz-chip" data-v="${v}">${v}&nbsp;%</button>`).join("")}</div></div>
        <input class="input" id="why" maxlength="60" placeholder="Grund (freiwillig), z. B. Ben ist zu Besuch" autocomplete="off">
        ${pinField()}
      </section>
      <button class="go-btn" id="ok">${ctx.pic("🤝")} Deal! Beide einverstanden</button>
    </div>`);
  const draw = () => {
    const zins = Math.round((borrow * rate) / 100);
    ctx.$("sum").innerHTML = `
      <div><span>Du darfst jetzt zocken</span><b>${borrow} Min.</b></div>
      <div><span>Zinsen (${rate} %)</span><b>+${zins} Min.</b></div>
      <div class="tot"><span>Du zahlst zurück</span><b class="minus">${borrow + zins} Min.</b></div>
      <p class="small">Die Zinsen stehen sofort fest. Danach zählt jede verdiente Minute wieder 1 : 1. Konto nach dem Zocken: ${signed(balance - borrow - zins)} Min.</p>`;
    app.querySelectorAll("#amt .zz-chip").forEach((c) => c.classList.toggle("on", Number(c.dataset.v) === borrow));
    app.querySelectorAll("#rate .zz-chip").forEach((c) => c.classList.toggle("on", Number(c.dataset.v) === rate));
  };
  const app = document.getElementById("app");
  draw();
  ctx.on("#amt .zz-chip", "click", (e) => {
    borrow = Number(e.currentTarget.dataset.v);
    draw();
  });
  ctx.on("#rate .zz-chip", "click", (e) => {
    rate = Number(e.currentTarget.dataset.v);
    draw();
  });
  ctx.$("back").onclick = () => showAccount(pid);
  ctx.$("ok").onclick = async () => {
    if (!(await pinOk())) return;
    const zins = Math.round((borrow * rate) / 100);
    const why = ctx.$("why").value.trim();
    store.zzAdd(pid, { kind: "deal", min: -zins, borrow, zins, rate, text: `Vorschuss ${borrow} Min., Zinsen ${zins} Min. (${rate} %)${why ? " · " + why : ""}` });
    store.save();
    ctx.chime("win");
    showAccount(pid);
  };
}

// ---------- Nathans Lieder ----------
async function showSongs(pid) {
  const songs = store.zz(pid).songs.slice().sort((a, b) => b.at - a.at);
  const book = store.zzEntries(pid).filter((b) => b.kind === "lied");
  page(`
    <div class="screen zz">
      <header class="bar"><button class="icon-btn back-btn" id="back" aria-label="Zurück"><span class="back-arrow">←</span></button><span class="who">${ctx.pic("🎼")} Meine Lieder</span></header>
      ${songs.length ? songs.map((s) => {
        const runs = book.filter((b) => b.songId === s.id);
        const total = runs.reduce((n, b) => n + mins(b.ran || 0), 0);
        return `<section class="zz-card zz-song"><h3>🎼 ${ctx.esc(s.name)}</h3><p class="small">${runs.length} × komponiert · ${total} Min.</p><div class="zz-media" data-song="${s.id}"></div></section>`;
      }).join("") : `<section class="zz-card"><p>Noch keine Lieder. Tippe auf „Ich komponiere“ und gib deinem Lied einen Namen.</p></section>`}
    </div>`);
  ctx.$("back").onclick = () => showAccount(pid);
  for (const s of songs) {
    const list = await media.forSong(s.id);
    const box = document.querySelector(`.zz-media[data-song="${s.id}"]`);
    if (!box) return;
    box.innerHTML = list.map((m) => (m.type === "photo" ? `<img src="${URL.createObjectURL(m.blob)}" alt="Notenblatt">` : `<button class="zz-chip zz-play" data-id="${m.id}">▶ ${new Date(m.date).toLocaleDateString("de-DE")}</button>`)).join("");
  }
  ctx.on(".zz-play", "click", (e) => media.play(Number(e.currentTarget.dataset.id)));
}

// ---------- Buchen (Eltern): verzockt abbuchen oder Zeit schenken ----------
function showBookGate(pid, mode = "spiel") {
  page(`
    <div class="screen zz center">
      <h2>🔒 ${mode === "gift" ? "Zeit schenken" : "Gezockte Zeit abbuchen"}</h2>
      <p class="sub">Für ${ctx.esc(kidName(pid))}</p>
      ${pinField()}
      <button class="go-btn" id="ok">Öffnen</button>
      <button class="link-btn" id="back">Zurück</button>
    </div>`);
  ctx.$("back").onclick = () => showAccount(pid);
  const go = async () => (await pinOk()) && showBook([pid], () => showAccount(pid), "", mode);
  ctx.$("ok").onclick = go;
  ctx.$("zzpin").addEventListener("keydown", (e) => e.key === "Enter" && go());
  ctx.$("zzpin").focus();
}

const antonMin = (pid, n) => Math.round(n / store.zzAnton(pid));
const antonToday = (pid) => store.zzEntries(pid).filter((b) => b.kind === "anton" && new Date(b.at).toDateString() === new Date().toDateString()).reduce((x, b) => x + (Number(b.n) || 0), 0);

// Wird erst nach dem Eltern-Code aufgerufen (Konto oder Elternbereich)
export function showBook(pre = [], back = () => ctx.showParents(), msg = "", startMode = "spiel") {
  let who = new Set(pre.length ? pre : ctx.profiles.map((p) => p.id));
  let mode = startMode;
  let amount = 30;
  let minEdited = false;
  const last = ctx.profiles.flatMap((p) => store.zz(p.id).book.filter((b) => !b.undone && !b.pending && (b.kind === "spiel" || b.kind === "gift" || b.kind === "anton")).map((b) => ({ ...b, pid: p.id }))).sort((a, b) => b.at - a.at)[0];
  page(`
    <div class="screen zz">
      <header class="bar"><button class="icon-btn back-btn" id="back" aria-label="Zurück"><span class="back-arrow">←</span></button><span class="who">🔒 Zockzeit buchen</span></header>
      ${msg ? `<p class="notice">${msg}</p>` : ""}
      <div class="zz-chips zz-tabs"><button class="zz-chip" data-m="spiel">− Gezockt</button><button class="zz-chip" data-m="gift">+ Schenken</button><button class="zz-chip" data-m="anton">+ Anton</button></div>
      <section class="zz-card">
        <h3>Wer?</h3>
        <div class="zz-chips" id="who">${ctx.profiles.map((p) => `<button class="zz-chip" data-p="${p.id}">${ctx.esc(ctx.pname(p))} <small>${signed(store.zzStatus(p.id).balance)}</small></button>`).join("")}</div>
        <h3 id="amth">Wie viele Minuten?</h3>
        <p class="small" id="antoninfo" hidden></p>
        <div class="zz-chips" id="amt">${[5, 10, 15, 30, 45, 60].map((v) => `<button class="zz-chip" data-v="${v}">${v}</button>`).join("")}</div>
        <input class="input" id="own" inputmode="numeric" maxlength="4" placeholder="oder eigene Zahl">
        <div class="zz-line" id="antonmin" hidden><span>Gutschreiben:</span><input class="input zz-num" id="amin" inputmode="numeric" maxlength="3"><span class="small">Min. (zum Auf- oder Abrunden änderbar)</span></div>
        <input class="input" id="why" maxlength="60" autocomplete="off">
        <p class="small pin-msg" id="msg"></p>
      </section>
      <button class="go-btn" id="ok"></button>
      ${last ? `<section class="zz-card zz-hist"><div><span>Zuletzt: ${ctx.esc(ctx.profiles.filter((p) => store.zz(p.id).book.some((b) => !b.undone && b.kind === last.kind && b.min === last.min && Math.abs(b.at - last.at) < 1500)).map((p) => ctx.pname(p)).join(" und "))} ${signed(last.min)} Min. · ${ctx.esc(histText(last))} · ${new Date(last.at).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" })}</span><button class="link-btn zz-undo" id="undo">↶ rückgängig</button></div></section>` : ""}
    </div>`);
  const app = document.getElementById("app");
  const draw = () => {
    app.querySelectorAll(".zz-tabs .zz-chip").forEach((c) => c.classList.toggle("on", c.dataset.m === mode));
    app.querySelectorAll("#who .zz-chip").forEach((c) => c.classList.toggle("on", who.has(c.dataset.p)));
    app.querySelectorAll("#amt .zz-chip").forEach((c) => c.classList.toggle("on", !ctx.$("own").value && Number(c.dataset.v) === amount));
    ctx.$("why").placeholder = mode === "gift" ? "Wofür? (Pflicht) z. B. Zeugnis, Deal, besondere Hilfe" : mode === "anton" ? "Notiz (freiwillig) z. B. Mathe Uhrzeit" : "Notiz (freiwillig) z. B. Switch mit Ben";
    const n = who.size === ctx.profiles.length && who.size > 1 ? "beide" : [...who].map(kidName).join(", ") || "…";
    const isA = mode === "anton";
    ctx.$("amth").textContent = isA ? "Wie viele richtige Antworten (✓) bei Anton? (grüne Zahlen im Anton-Verlauf zusammenzählen)" : "Wie viele Minuten?";
    const info = ctx.$("antoninfo");
    info.hidden = !isA;
    ctx.$("amt").hidden = isA;
    ctx.$("antonmin").hidden = !isA;
    if (isA && who.size > 1) who = new Set([[...who][0]]);
    if (isA && !minEdited) ctx.$("amin").value = who.size ? antonMin([...who][0], amount) : "";
    app.querySelectorAll("#who .zz-chip").forEach((c) => c.classList.toggle("on", who.has(c.dataset.p)));
    if (isA) info.textContent = [...who].map((p) => `${kidName(p)}: ${store.zzAnton(p)} ✓ = 1 Min. Zockzeit · heute schon ${antonToday(p)} ✓ eingetragen`).join(" · ");
    ctx.$("ok").textContent = isA
      ? `Anton ${amount} ✓ → +${parseInt(ctx.$("amin").value, 10) || 0} Min. für ${kidName([...who][0] || "")} buchen`
      : `${mode === "gift" ? "+" : "−"}${amount} Min. für ${n} buchen`;
  };
  draw();
  ctx.on(".zz-tabs .zz-chip", "click", (e) => {
    mode = e.currentTarget.dataset.m;
    minEdited = false;
    draw();
  });
  ctx.on("#who .zz-chip", "click", (e) => {
    const p = e.currentTarget.dataset.p;
    if (mode === "anton") {
      who = new Set([p]);
      minEdited = false;
    } else who.has(p) ? who.delete(p) : who.add(p);
    draw();
  });
  ctx.on("#amt .zz-chip", "click", (e) => {
    amount = Number(e.currentTarget.dataset.v);
    ctx.$("own").value = "";
    draw();
  });
  ctx.$("own").addEventListener("input", () => {
    const v = parseInt(ctx.$("own").value, 10);
    if (v > 0) amount = v;
    minEdited = false;
    draw();
  });
  ctx.$("amin").addEventListener("input", () => {
    minEdited = true;
    draw();
  });
  ctx.$("back").onclick = back;
  ctx.$("ok").onclick = () => {
    const why = ctx.$("why").value.trim();
    if (!who.size) return (ctx.$("msg").textContent = "Bitte ein Kind wählen.");
    if (!(amount > 0 && amount <= (mode === "anton" ? 5000 : 600))) return (ctx.$("msg").textContent = "Bitte eine Zahl eingeben.");
    if (mode === "gift" && !why) return (ctx.$("msg").textContent = "Bitte eintragen, wofür die Minuten sind.");
    if (mode === "spiel") {
      const short = [...who].filter((p) => store.zzStatus(p).balance - amount < store.zzFloor(p));
      if (short.length) return (ctx.$("msg").textContent = short.map((p) => {
        const st = store.zzStatus(p);
        const max = Math.max(0, st.balance - store.zzFloor(p));
        return `${kidName(p)} hat ${signed(st.balance)} Min. ` + (st.deal ? `Mit dem offenen Deal gehen höchstens noch ${max} Min.` : max ? `Ohne Vorschuss gehen höchstens ${max} Min.` : "Erst einen Vorschuss-Deal machen.");
      }).join(" "));
    }
    const am = parseInt(ctx.$("amin").value, 10);
    if (mode === "anton" && !(am >= 0 && am <= 300)) return (ctx.$("msg").textContent = "Bitte die Minuten als Zahl eingeben.");
    for (const p of who) store.zzAdd(p, mode === "anton" ? { kind: "anton", n: amount, min: am, text: why || undefined } : { kind: mode, min: mode === "gift" ? amount : -amount, text: why || undefined });
    store.save();
    ctx.chime("pop");
    showBook([...who], back, mode === "anton" ? `✅ Gebucht: Anton ${amount} ✓ = +${am} Min. für ${[...who].map(kidName).join(" und ")}.` : `✅ Gebucht: ${mode === "gift" ? "+" : "−"}${amount} Min. für ${[...who].map(kidName).join(" und ")}.`, mode);
  };
  if (ctx.$("undo")) ctx.$("undo").onclick = () => {
    if (!confirm("Letzte Buchung rückgängig machen?")) return;
    // Eine Buchung "für beide" sind zwei Buchungen in derselben Sekunde: beide zurücknehmen
    for (const p of ctx.profiles) for (const b of store.zz(p.id).book) if (!b.undone && (b.kind === last.kind) && Math.abs(b.at - last.at) < 1500 && b.min === last.min) store.zzUndo(p.id, b.id);
    store.save();
    showBook(pre, back, "↶ Letzte Buchung zurückgenommen.");
  };
}

// ---------- Pop-up nach einer Lektion: Diamanten eintauschen ----------
export function tradePopup(pid, then) {
  if (!ctx.profiles.some((p) => p.id === pid)) return then && then();
  store.zzInit(pid);
  const n = store.zzTradeable(pid);
  if (!n) return then && then();
  const r = store.zzRate(pid);
  const box = document.createElement("div");
  box.className = "reward-overlay";
  box.innerHTML = `<div class="reward-card">
      <div class="reward-gem">${ctx.pic("🎁")}</div>
      <h2>Belohnung erreicht!</h2>
      <p class="small">Du hast ${n * r.dia} 💎 gesammelt.</p>
      <p class="reward-text">${n * r.min} Minuten Zockzeit</p>
      <button class="go-btn" id="zztrade">${ctx.pic("🎮")} Aufs Zockzeit-Konto</button>
      <button class="link-btn" id="zzlater">später übertragen</button>
    </div>`;
  document.body.appendChild(box);
  ctx.chime("win");
  box.querySelector("#zztrade").onclick = () => {
    store.zzTrade(pid);
    store.save();
    box.querySelector(".reward-card").innerHTML = `<div class="reward-gem">${ctx.pic("🎮")}</div><h2>+${n * r.min} Min.</h2><p class="small">sind auf deinem Zockzeit-Konto. Die ${n * r.dia} 💎 sind dafür eingetauscht.</p><button class="go-btn" id="zzok">Juhu! 🎉</button>`;
    box.querySelector("#zzok").onclick = () => {
      box.remove();
      then && then();
    };
  };
  box.querySelector("#zzlater").onclick = () => {
    box.remove();
    then && then();
  };
}

// ---------- Elternbereich: Einstellungen und Mikrofon-Test ----------
const DR_ROWS = [
  ["top", "Lektion alles richtig"],
  ["pass", "Lektion bestanden"],
  ["fail", "Lektion nicht bestanden"],
  ["test", "Test-Lektion: mal (×)"],
  ["en", "Englisch-Wortlektion"],
  ["p0", "Probe Note 1"],
  ["p1", "Probe Note 2"],
  ["p2", "Probe Note 3"],
  ["p3", "Probe Note 4–6"],
  ["rev", "Wiederholung je richtiges Kärtchen"],
  ["revMax", "Wiederholung höchstens pro Tag"],
  ["bonus", "Tagesbonus"],
];
const drVal = (r, k) => (k[0] === "p" && k.length === 2 ? r.probe[Number(k[1])] : r[k]);

export function parentsHtml() {
  return `<details class="psec" data-key="sec-zz"><summary><h3>${ctx.pic("🎮")} Zockzeit-Konto</h3></summary>
    <p class="small">${ctx.profiles.map((p) => `${ctx.esc(ctx.pname(p))}: <b>${signed(store.zzStatus(p.id).balance)} Min.</b>${store.zzPending(p.id).length ? ` (${store.zzPending(p.id).length} wartet auf dich)` : ""}`).join(" · ")}</p>
    <button class="go-btn" id="zzbook">Zeit schenken oder abbuchen</button>
    <h4>Diamanten-Kurs</h4>
    ${ctx.profiles.map((p) => {
      const r = store.zzRate(p.id);
      return `<div class="voice-row"><span>${ctx.esc(ctx.pname(p))}</span><input class="input zz-num zz-rd" data-p="${p.id}" inputmode="numeric" maxlength="4" value="${r.dia}"> <span class="small">💎 =</span> <input class="input zz-num zz-rm" data-p="${p.id}" inputmode="numeric" maxlength="3" value="${r.min}"> <span class="small">Min.</span></div>`;
    }).join("")}
    <p class="small">Jetzt eintauschbar: ${ctx.profiles.map((p) => `${ctx.esc(ctx.pname(p))} ${store.zzDiamonds(p.id)} 💎`).join(" · ")}</p>
    <button class="wide-btn" id="zzdia0">💎 Eintauschbare Diamanten auf 0 setzen</button>
    <p class="small">Am besten erst, wenn alle Geräte abgeglichen sind (Online-Speicherung ✅). Die Diamanten der Lektionen bleiben gespeichert, nur fürs Zockzeit-Konto zählt ab jetzt neu.</p>
    <h4>Anton: richtige Antworten</h4>
    <p class="small">Im Anton-Verlauf steht bei jeder Übung die Zahl der richtigen Antworten (grün ✓). Zusammenzählen und im Buchen unter „+ Anton“ eintragen. Die Zeit taugt nicht, weil sie auch läuft, wenn das Tablet nur herumliegt. Sehr leichte, oft wiederholte Übungen kannst du weglassen.</p>
    ${ctx.profiles.map((p) => `<div class="voice-row"><span>${ctx.esc(ctx.pname(p))}</span><input class="input zz-num zz-an" data-p="${p.id}" inputmode="numeric" maxlength="4" value="${store.zzAnton(p.id)}"> <span class="small">✓ = 1 Min.</span></div>`).join("")}
    <h4>Zinsen beim Vorschuss (Voreinstellung)</h4>
    ${ctx.profiles.map((p) => `<div class="voice-row"><span>${ctx.esc(ctx.pname(p))}</span><select class="input zz-int" data-p="${p.id}">${[0, 25, 50, 100].map((v) => `<option value="${v}" ${store.zzInterest(p.id) === v ? "selected" : ""}>${v} %</option>`).join("")}</select></div>`).join("")}
    <button class="wide-btn" id="zzsave">Kurse und Zinsen speichern</button>
    <h4>💎 Diamanten-Regeln</h4>
    <p class="small">So viele Diamanten gibt es wofür. Änderungen gelten nur für neu verdiente Diamanten, schon gesammelte bleiben. Pro Lektion zählt das beste Ergebnis: Wer sie wiederholt, bekommt nur die Differenz zum bisher Besten. Setzt du einen Wert höher, kann eine alte Lektion also noch die Differenz bringen. 0 heißt: dafür keine Diamanten.</p>
    <table class="words eval zz-dr"><tr><th></th>${ctx.profiles.map((p) => `<th>${ctx.esc(ctx.pname(p))}</th>`).join("")}</tr>
      ${DR_ROWS.map(([k, label]) => `<tr><td>${label}</td>${ctx.profiles.map((p) => `<td><input class="input zz-num zz-drv" data-p="${p.id}" data-k="${k}" inputmode="numeric" maxlength="2" value="${drVal(store.diaRules(p.id), k)}"></td>`).join("")}</tr>`).join("")}
    </table>
    <button class="wide-btn" id="zzdrsave">Diamanten-Regeln speichern</button>
    <button class="link-btn" id="zzdrdef">Voreinstellung wiederherstellen</button>
    <h4>Mikrofon am Klavier</h4>
    <p class="small">Die App zählt Klavierzeit nur, solange sie Töne hört. Hier testen: Klavier spielen, dann still sein. Der Balken soll beim Spielen über die Linie gehen und bei Stille darunter bleiben. Sonst Empfindlichkeit ändern. Reden kann die App leider nicht sicher von Klavier unterscheiden.</p>
    <div class="voice-row"><span>Empfindlichkeit</span><input type="range" id="zzsens" min="0" max="100" value="${store.zz("pirat").mic ?? 50}"></div>
    <div class="zz-testbar"><i id="zztestlvl"></i><b id="zztestline"></b></div>
    <p class="small" id="zztestmsg"></p>
    <button class="wide-btn" id="zztest">🎙 Test starten</button>
  </details>`;
}
export function wireParents() {
  const b = document.getElementById("zzbook");
  if (!b) return;
  b.onclick = () => showBook([], () => ctx.showParents());
  ctx.$("zzdia0").onclick = () => {
    if (!confirm("Eintauschbare Diamanten für beide Kinder auf 0 setzen?")) return;
    for (const p of ctx.profiles) store.zzDiaReset(p.id);
    store.save();
    ctx.showParents("✅ Eintauschbare Diamanten stehen jetzt bei 0.");
  };
  ctx.$("zzdrsave").onclick = () => {
    for (const p of ctx.profiles) {
      const dr = { probe: store.diaRules(p.id).probe.slice() };
      for (const [k] of DR_ROWS) {
        const v = parseInt(document.querySelector(`.zz-drv[data-p="${p.id}"][data-k="${k}"]`).value, 10);
        if (!(v >= 0 && v <= 99)) return alert("Bitte bei den Diamanten-Regeln Zahlen von 0 bis 99 eintragen.");
        if (k[0] === "p" && k.length === 2) {
          const i = Number(k[1]);
          if (i === 3) dr.probe[3] = dr.probe[4] = dr.probe[5] = v;
          else dr.probe[i] = v;
        } else dr[k] = v;
      }
      store.zzSet(p.id, "dr", dr);
    }
    store.save();
    ctx.showParents("✅ Diamanten-Regeln gespeichert.");
  };
  ctx.$("zzdrdef").onclick = () => {
    if (!confirm("Diamanten-Regeln für beide Kinder auf die Voreinstellung zurücksetzen?")) return;
    for (const p of ctx.profiles) store.zzSet(p.id, "dr", { ...store.DIA_DEFAULT, probe: store.DIA_DEFAULT.probe.slice() });
    store.save();
    ctx.showParents("✅ Voreinstellung wiederhergestellt.");
  };
  ctx.$("zzsave").onclick = () => {
    for (const p of ctx.profiles) {
      const d = parseInt(document.querySelector(`.zz-rd[data-p="${p.id}"]`).value, 10);
      const m = parseInt(document.querySelector(`.zz-rm[data-p="${p.id}"]`).value, 10);
      if (!(d > 0 && m > 0)) return alert("Bitte bei Diamanten und Minuten Zahlen über 0 eintragen.");
      store.zzSet(p.id, "rate", { dia: d, min: m });
      const an = parseInt(document.querySelector(`.zz-an[data-p="${p.id}"]`).value, 10);
      if (!(an > 0)) return alert("Bitte bei Anton eine Zahl über 0 eintragen.");
      store.zzSet(p.id, "anton", an);
      store.zzSet(p.id, "interest", Number(document.querySelector(`.zz-int[data-p="${p.id}"]`).value));
    }
    store.save();
    ctx.showParents("✅ Kurs und Zinsen gespeichert.");
  };
  let test = null;
  const sens = ctx.$("zzsens");
  sens.oninput = () => test && test.setSens(Number(sens.value));
  sens.onchange = () => {
    for (const p of ctx.profiles) store.zzSet(p.id, "mic", Number(sens.value));
    store.save();
  };
  ctx.$("zztest").onclick = async () => {
    if (test) {
      test.stop();
      test = null;
      ctx.$("zztest").textContent = "🎙 Test starten";
      return;
    }
    test = await media.listen(Number(sens.value));
    if (!test) return (ctx.$("zztestmsg").textContent = "Kein Mikrofon erlaubt.");
    ctx.$("zztest").textContent = "⏹ Test beenden";
    const t = test;
    const iv = setInterval(() => {
      if (test !== t || !document.getElementById("zztestlvl")) {
        clearInterval(iv);
        if (test === t) t.stop();
        return;
      }
      const lv = t.level();
      ctx.$("zztestlvl").style.width = Math.round(Math.min(1, lv.v) * 100) + "%";
      ctx.$("zztestline").style.left = Math.round(t.line() * 100) + "%";
      ctx.$("zztestmsg").textContent = lv.on ? "🎵 Höre Klavier" : "… still";
    }, 150);
  };
}
