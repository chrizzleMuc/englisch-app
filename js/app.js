import { PROFILES, TEST_PROFILE, PRAISE, PRAISE_EN, LESSONS, SPEAKERS } from "./data.js";
import { sayParts, sayEn, sayDe, chime, voiceInfo, setGerman } from "./speech.js";
import { play, promptAnd, stopAudio } from "./audio.js";
import { canRecord, record, playUrl } from "./recorder.js";
import { content, loadContent, puzzleItem, BRAILLE } from "./content.js";
import * as store from "./store.js";
import * as photos from "./photos.js";
import { pic, zeichImg } from "./pics.js";
import { vis, visText, geheimSvg } from "./mathpics.js";
import * as cloud from "./cloud.js";
import * as zz from "./zockzeit.js";
import * as zzmedia from "./zzmedia.js";

const APP_VERSION = 63;
const app = document.getElementById("app");
const current = { profile: null, subject: null, screen: null };

// ---------- Hilfsfunktionen ----------
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const shuffle = (a) => {
  a = a.slice();
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
};
const pick = (a) => a[Math.floor(Math.random() * a.length)];
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const prof = () => [...PROFILES, TEST_PROFILE].find((p) => p.id === current.profile);
const isTestUser = () => current.profile === TEST_PROFILE.id;
const item = (id) => content.items.get(id) || puzzleItem(id);
const unitById = (id) => content.units.get(id);

// Vorlesen der Aufgaben (Deutsch): "auto" = wird vorgelesen, "selbst" = erst selbst lesen,
// 🔊 wird nach ein paar Sekunden freigegeben, "aus" = keine deutsche Stimme.
const VOICE_DEFAULT = { entdecker: "auto" };
const VOICE_WAIT_MS = 6000;
function voiceMode(pid = current.profile) {
  if (!pid) return "aus";
  return store.profile(pid).voice || VOICE_DEFAULT[pid] || "aus";
}

function render(html) {
  current.view = null;
  stopAudio();
  document.body.classList.remove("zz-theme");
  setGerman(voiceMode() !== "aus");
  current.screen = {};
  app.innerHTML = html;
  window.scrollTo(0, 0);
  return current.screen;
}
const alive = (token) => current.screen === token;

function on(sel, ev, fn) {
  app.querySelectorAll(sel).forEach((el) => el.addEventListener(ev, fn));
}
const $ = (id) => document.getElementById(id);

// Anzeigename: im Elternbereich eingetragener Name (nur auf dem Gerät und in der Sicherungsdatei),
// sonst die Klasse. Echte Namen stehen absichtlich nicht im öffentlichen Programmcode.
const pname = (p) => (p.test ? p.title : store.profile(p.id).name || p.title);

// ---------- Profilauswahl ----------
function showProfiles() {
  // Ein Update kam während einer Lektion: jetzt neu laden
  if (updateWaiting) {
    updateWaiting = false;
    location.reload();
    return;
  }
  current.profile = null;
  current.subject = null;
  render(`
    <div class="screen center">
      <h1 class="logo">Learnino</h1>
      <p class="sub">Wer lernt heute?</p>
      <div class="profiles">
        ${PROFILES.map((p) => `<button class="profile-card" data-id="${p.id}">
            <span class="pname">${esc(pname(p))}</span>
            ${pname(p) !== p.title ? `<span class="pclass">${esc(p.title)}</span>` : ""}
          </button>`).join("")}
      </div>
      <button class="go-btn zz-start" id="zzopen">${pic("🎮")} Belohnungen</button>
      <button class="link-btn" id="parents">🔒 Elternbereich</button>
    </div>`);
  current.view = "profiles";
  $("zzopen").onclick = () => {
    chime("pop");
    zz.showChoose();
  };
  on(".profile-card", "click", (e) => {
    current.profile = e.currentTarget.dataset.id;
    chime("pop");
    showHome();
  });
  $("parents").onclick = showParentGate;
}

// ---------- Freigeschaltete Inhalte ----------
const stageDefault = (pid, st) => pid === TEST_PROFILE.id || !st.kinder || st.kinder.includes(pid);

function stagesFor(pid, sub) {
  return sub.stages
    .filter((st) => store.isEnabled(pid, st.id, stageDefault(pid, st)))
    .map((st) => ({ ...st, units: st.units.filter((u) => store.isEnabled(pid, u.id)) }))
    .filter((st) => st.units.length);
}

function subjectsFor(pid) {
  return content.subjects.filter((s) => store.isEnabled(pid, s.id) && stagesFor(pid, s).length);
}

const isSchool = (u) => u.type === "schule";
const unitIds = (u) => (isSchool(u) ? u.coreIds || u.singles.map((q) => q.id) : u.words.map((w) => w.id));
// Extra-Lektionen ("extra": Nummer der Ausgangslektion) stehen in der Datei hinten (damit alte
// Lektionsnummern und der Fortschritt bleiben), im Pfad und auf der Kachel aber direkt hinter ihrer Lektion.
const isExtra = (l) => l && l.extra !== undefined;
function pathOrder(u) {
  const ls = lessonsOf(u);
  const out = [];
  ls.forEach((l, i) => {
    if (isExtra(l)) return;
    out.push(i);
    ls.forEach((x, j) => { if (isExtra(x) && x.extra === i) out.push(j); });
  });
  return out;
}
function lessonOpen(pid, u, i) {
  if (isTestUser() || i === 0) return true;
  const l = lessonsOf(u)[i];
  if (isExtra(l)) return store.lessonDone(pid, u.id, l.extra);
  return store.lessonDone(pid, u.id, i - 1);
}
const hasNewExtras = (pid, u) => {
  const ls = lessonsOf(u);
  return ls.some(isExtra) && !ls.some((l, n) => isExtra(l) && store.lessonDone(pid, u.id, n));
};
const lessonsOf = (u) => (isSchool(u) ? u.lessons : LESSONS);

function unitMastered(pid, unit) {
  const ids = unitIds(unit);
  return ids.length > 0 && ids.every((id) => (store.card(pid, id)?.box || 0) >= 3);
}

function homeHeader(p) {
  return `<header class="bar">
        <button class="icon-btn back-btn" id="back" aria-label="Zurück"><span class="back-arrow">←</span> Zurück</button>
        <span class="who">${p.test ? `<span class="test-badge">🧪 Test</span>` : esc(pname(p))}</span>
        <span class="stat">🔥 ${store.streakCount(p.id)}</span>
        <span class="stat">⭐ ${store.totalStars(p.id)}</span>
        <span class="stat">💎 ${p.test ? store.diamonds(p.id) : (store.zzInit(p.id), store.zzDiamonds(p.id))}</span>
      </header>`;
}

function showHome(subjectId = current.subject) {
  const p = prof();
  const subs = subjectsFor(p.id);
  let sub = subs.find((x) => x.id === subjectId) || (subs.length === 1 ? subs[0] : null);
  if (!sub) return showSubjects(subs);
  current.subject = sub.id;
  const many = subs.length > 1;
  render(`
    <div class="screen">
      ${homeHeader(p)}
      ${many ? `<h2 class="subject-title">${esc(sub.title)}</h2>` : ""}
      ${stagesFor(p.id, sub).map((st) => `
        <h3 class="stage-title">${esc(st.title)}</h3>
        <div class="topics">
          ${st.units.map((u) => {
            const order = isSchool(u) ? pathOrder(u) : lessonsOf(u).map((_, n) => n);
            return `<button class="topic" data-id="${u.id}" style="--c:${u.color}">
              ${unitMastered(p.id, u) ? `<span class="badge">🏆</span>` : ""}
              ${isSchool(u) && hasNewExtras(p.id, u) ? `<span class="new-badge">Neu</span>` : ""}
              <span class="tname">${esc(u.title_de)}</span>
              <span class="dots small-dots">${order.map((n) => `<span class="dot ${store.lessonDone(p.id, u.id, n) ? "on" : ""}"></span>`).join("")}</span>
            </button>`;
          }).join("")}
        </div>
        ${st.units.some(isSchool) ? (probeReady(p.id, st)
          ? `<button class="wide-btn probe-btn" data-st="${st.id}">📝 Probe schreiben</button>`
          : `<p class="probe-hint">📝 Probe: Schaffe erst ${Math.min(PROBE_MIN_UNITS, st.units.filter(isSchool).length)} Themen ganz (alle Lektionen), dann kannst du eine Probe schreiben.</p>`) : ""}`).join("")}
      ${rulesFor(stagesFor(p.id, sub).map((st) => st.id)).length ? `<button class="wide-btn rulebook-btn" id="rulebook">📘 ${sub.id === "hsu" ? "Mein Wissensheft" : "Mein Regelheft"}</button>` : ""}
      ${stagesFor(p.id, sub).some((st) => st.units.some((u) => u.words.length)) ? `<button class="wide-btn album-btn" id="album">📒 Mein Sticker-Album</button>` : ""}
    </div>`);
  current.view = "home";
  $("back").onclick = () => (many ? showSubjects(subs) : showProfiles());
  if ($("album")) $("album").onclick = showAlbum;
  if ($("rulebook")) $("rulebook").onclick = () => showRuleBook(sub.id, stagesFor(p.id, sub).map((st) => st.id));
  on(".probe-btn", "click", (e) => startProbe(e.currentTarget.dataset.st));
  on(".topic[data-id]", "click", (e) => {
    chime("pop");
    showUnit(e.currentTarget.dataset.id);
  });
  if (voiceMode() === "auto") sayDe("Such dir ein Thema aus!");
}

function showSubjects(subs) {
  const p = prof();
  current.subject = null;
  readAloud = false;
  render(`
    <div class="screen">
      ${homeHeader(p)}
      ${subs.length ? `<div class="topics">
        ${subs.map((x) => `<button class="topic subject" data-id="${x.id}" style="--c:${x.color}">
<span class="tname">${esc(x.title)}</span></button>`).join("")}
      </div>` : `<p class="sub center-text">Hier ist noch nichts freigeschaltet. Frag Mama oder Papa!</p>`}
    </div>`);
  current.view = "subjects";
  $("back").onclick = showProfiles;
  on(".subject", "click", (e) => showHome(e.currentTarget.dataset.id));
  if (voiceMode() === "auto") sayDe(subs.length ? "Was willst du heute lernen?" : "Hier ist noch nichts freigeschaltet.");
}

// ---------- Einheit mit 5 Lektionen ----------
function showUnit(unitId) {
  const u = unitById(unitId);
  const pid = current.profile;
  const sub = content.subjects.find((x) => x.id === u.subject);
  const lessons = lessonsOf(u);
  // Nächste Lektion erst, wenn die vorherige geschafft ist (Schulfächer: mit Bestehensgrenze)
  const isOpen = (i) => (isSchool(u) ? lessonOpen(pid, u, i) : isTestUser() || i === 0 || store.lessonDone(pid, u.id, i - 1));
  const order = isSchool(u) ? pathOrder(u) : lessons.map((_, i) => i);
  const cur = order.find((i) => isOpen(i) && !store.lessonDone(pid, u.id, i)) ?? -1;
  const lastCore = Math.max(...order.filter((i) => !isExtra(lessons[i])));
  // Pfad schlängelt sich wie eine Treppe nach links und rechts
  const sway = [0, -70, -105, -70, 0, 70, 105, 70];
  render(`
    <div class="screen unit-screen">
      <header class="bar">
        <button class="icon-btn back-btn" id="back" aria-label="Zurück"><span class="back-arrow">←</span> Zurück</button>
        <span class="who"></span>
        ${unitMastered(pid, u) ? `<span class="stat">🏆</span>` : ""}
      </header>
      <div class="unit-card">
        <small>${esc(sub ? sub.title : "")}</small>
        <b>${esc(u.title_de)}</b>
      </div>
      <div class="path">
        ${order.map((i, k) => {
          const l = lessons[i];
          const open = isOpen(i);
          const done = store.lessonDone(pid, u.id, i);
          const last = i === lastCore;
          const state = !open ? "locked" : i === cur ? "cur" : done ? "done" : "open";
          const sym = !open ? "🔒" : done ? "✓" : last ? "🏆" : "★";
          return `<div class="step${isExtra(l) ? " extra-step" : ""}" style="--x:${sway[k % sway.length]}px">
            ${state === "cur" ? `<span class="go-bubble">${done ? "NOCHMAL" : i === 0 ? "LOS GEHT'S" : "WEITER"}</span>` : ""}
            <button class="node ${state}" data-i="${i}" ${open ? "" : "disabled"} aria-label="${esc(l.title)}">
              <span class="node-pics">${isExtra(l) && open && !done ? "💪" : sym}</span>
            </button>
            <span class="node-label">${esc(l.title)}</span>
          </div>`;
        }).join("")}
      </div>
    </div>`);
  $("back").onclick = () => showHome();
  on(".node:not(.locked)", "click", (e) => startLesson(u.id, +e.currentTarget.dataset.i));
}

// ---------- Lektionen zusammenstellen ----------
function reviewSteps(pid, subject) {
  // Jede Sitzung beginnt mit höchstens 5 fälligen Inhalten aus der Lernkartei (nur aus demselben Fach)
  const inSubject = (unitId) => unitById(unitId) && unitById(unitId).subject === subject && store.isEnabled(pid, unitId);
  const steps = store
    .dueCards(pid)
    .filter((id) => item(id) && inSubject(item(id).unit))
    .slice(0, 5)
    .map((id) => {
      const it = item(id);
      if (it.kind === "task") return { ...singleStep(it.q), review: true, unit: it.unit };
      return { kind: it.kind === "word" ? "listen" : "phrasePic", id, review: true, unit: it.unit };
    });
  // Foto-Aufgaben, bei denen die Eltern "nochmal" gesagt haben
  for (const tid of store.redoTasks(pid)) {
    const t = content.photoTasks.get(tid);
    if (t && inSubject(t.unit)) steps.push({ kind: "photo", t, review: true, unit: t.unit });
  }
  return steps;
}

function buildLesson(u, n) {
  if (isSchool(u)) return buildSchoolLesson(u, n);
  const words = u.words.map((w) => w.id);
  const phrases = u.phrases.map((p) => p.id);
  const steps = [];
  if (n === 0) {
    steps.push({ kind: "explore", ids: words, introduce: true });
    shuffle(words).forEach((id) => steps.push({ kind: "listen", id }));
  } else if (n === 1) {
    steps.push({ kind: "memory", ids: shuffle(words).slice(0, 4) });
    shuffle(words).slice(0, 4).forEach((id) => steps.push({ kind: "listen", id }));
    steps.push({ kind: "missing" }, { kind: "missing" });
  } else if (n === 2) {
    steps.push({ kind: "explore", ids: phrases, introduce: true, phrases: true });
    shuffle(phrases).forEach((id) => steps.push({ kind: "phrasePic", id }));
    phrases.forEach((id) => steps.push({ kind: item(id).action ? "action" : "repeat", id }));
  } else if (n === 3) {
    if (u.story.length) steps.push({ kind: "story" });
    u.questions.forEach((q) => steps.push({ kind: "question", q }));
  } else {
    if (u.rhyme?.lines?.length) steps.push({ kind: "rhyme" });
    const quiz = [
      ...shuffle(words).slice(0, 4).map((id) => ({ kind: "listen", id })),
      ...shuffle(phrases).slice(0, 2).map((id) => ({ kind: "phrasePic", id }))
    ];
    const act = u.phrases.find((p) => p.action);
    if (act) quiz.push({ kind: "action", id: act.id });
    steps.push(...shuffle(quiz));
  }
  return steps.map((s) => ({ unit: u.id, ...s }));
}

function startLesson(unitId, n, focus = []) {
  resetSpoken();
  const u = unitById(unitId);
  readAloud = u.subject === "hsu";
  const school = isSchool(u);
  const isTest = school && !!u.lessons[n].test;
  const review = isTest ? [] : reviewSteps(current.profile, u.subject);
  let own = buildLesson(u, n);
  // Nach "Nochmal üben": was vorher falsch war, kommt zuerst
  if (focus.length) own = [...own.filter((st) => focus.includes(st.q?.id)), ...own.filter((st) => !focus.includes(st.q?.id))];
  // Regelkarte vor der Lektion, solange die Lektion noch nicht geschafft ist (sonst über den Regel-Knopf)
  // Regelkarte nur bei der ersten Lektion mit dieser Regel (nicht vor jeder Lektion einer Einheit)
  const regel = school && !isTest && u.lessons[n].regel !== u.lessons[n - 1]?.regel && u.lessons[n].regel;
  if (regel && content.rules.has(regel) && (!store.lessonDone(current.profile, u.id, n) || isTestUser())) own.unshift({ kind: "rule", id: regel, unit: u.id });
  // Ab und zu (jede zweite Lektion) eine Aufgabe aus "Wiederholung 2. Klasse" einstreuen (Wunsch Christin)
  if (school && !isTest && !u.einstreuen && Math.random() < 0.5) {
    const sub = content.subjects.find((x) => x.id === u.subject);
    const pool = stagesFor(current.profile, sub).flatMap((st) => st.units).filter((x) => x.einstreuen)
      .flatMap((x) => x.singles.map((q) => ({ q, unit: x.id }))).filter(({ q }) => !review.some((r) => r.q?.id === q.id));
    if (pool.length) {
      const { q, unit } = pick(pool);
      review.push({ ...singleStep(q), review: true, unit, mixin: true });
    }
  }
  const steps = [...review, ...own];
  const lesson = { u, n, steps, pos: 0, reviewCount: review.length, d0: store.diamonds(current.profile), school, isTest, right: 0, total: 0, missed: [], wrongClicks: 0, started: Date.now() };
  nextStep(lesson);
}

function lessonFrame(lesson, inner) {
  const pct = Math.round((lesson.pos / lesson.steps.length) * 100);
  const step = lesson.steps[lesson.pos];
  return `
    <div class="screen lesson" style="--c:${unitById(step?.unit || lesson.u.id).color}">
      <header class="bar">
        <button class="icon-btn" id="quit" aria-label="Beenden">✖</button>
        <div class="progress"><span style="width:${pct}%"></span></div>
      </header>
      ${lesson.exam ? `<p class="review-tag">📝 Probe · Aufgabe ${lesson.pos + 1} von ${lesson.steps.length}</p>` : step?.mixin ? `<p class="review-tag">🔁 Weißt du das noch? (2. Klasse)</p>` : step?.review ? `<p class="review-tag">🔁 Wiederholung</p>` : step?.retry ? `<p class="review-tag">🔁 Nochmal, weil es vorhin nicht geklappt hat</p>` : ""}
      ${textPanel(lesson, step)}
      ${inner}
    </div>`;
}

// Lesetext mit Zeilennummern (alle 5 Zeilen), bleibt bei den Fragen sichtbar und lässt sich zuklappen.
// Einheit: texts: { id: { title, lines: [...] } }, Aufgabe: text: "id"
function textPanel(lesson, step) {
  const tid = step?.q?.text || step?.t?.text;
  const tx = tid && unitById(step.unit || lesson.u.id)?.texts?.[tid];
  if (!tx) return "";
  const open = (lesson.textOpen ?? true) ? "open" : "";
  const say = readAloud ? `<button class="say-btn say-lt" type="button" data-text="${esc(tx.lines.join(" "))}" aria-label="Text vorlesen">🔊</button>` : "";
  return `<details class="lesetext" ${open} ontoggle="window.__ltOpen && window.__ltOpen(this.open)"><summary>📖 ${esc(tx.title)} ${say}</summary>
    <ol class="lt-lines">${tx.lines.map((l, i) => `<li><span class="ln">${(i + 1) % 5 === 0 ? i + 1 : ""}</span><span>${esc(l)}</span></li>`).join("")}</ol></details>`;
}

function lessonRender(lesson, inner) {
  window.__ltOpen = (o) => (lesson.textOpen = o);
  const token = render(lessonFrame(lesson, inner));
  $("quit").onclick = () => {
    if (lesson.exam && !confirm("Probe wirklich abbrechen? Sie wird nicht gewertet.")) return;
    lesson.exam ? showHome(lesson.subject.id) : showUnit(lesson.u.id);
  };
  return token;
}

const STEPS = {};
function nextStep(lesson) {
  if (lesson.pos >= lesson.steps.length) return finishLesson(lesson);
  const step = lesson.steps[lesson.pos];
  STEPS[step.kind](lesson, step);
}
function advance(lesson) {
  if (lesson.school && voiceMode() === "selbst" && current.screen && !current.screen.heard) lesson.selfRead = (lesson.selfRead || 0) + 1;
  lesson.pos++;
  nextStep(lesson);
}

function nextBtn(label = "Weiter ➜", disabled = false) {
  return `<button class="go-btn" id="next" ${disabled ? "disabled" : ""}>${label}</button>`;
}

// ---------- Übung: Entdecken (Bilder antippen und hören) ----------
STEPS.explore = (lesson, step) => {
  const pid = current.profile;
  const heard = new Set();
  lessonRender(lesson, `
    <p class="task">Tipp auf jedes Bild und hör gut zu!</p>
    <div class="explore">
      ${step.ids.map((id) => `<button class="choice exp" data-id="${id}"><span class="${step.phrases ? "mid-pic" : "huge-pic"}">${pic(item(id).image)}</span><span class="check">✓</span></button>`).join("")}
    </div>
    ${nextBtn("Weiter ➜", true)}`);
  on(".exp", "click", async (e) => {
    const el = e.currentTarget;
    const id = el.dataset.id;
    app.querySelectorAll(".exp").forEach((b) => b.classList.remove("sel"));
    el.classList.add("sel", "heard");
    heard.add(id);
    if (heard.size === step.ids.length) $("next").disabled = false;
    await play(item(id));
  });
  $("next").onclick = () => {
    if (step.introduce) step.ids.forEach((id) => store.introduce(pid, id));
    store.save();
    advance(lesson);
  };
  sayDe("Tipp auf jedes Bild und hör gut zu!");
};

// ---------- Gemeinsame Auswahl-Logik ----------
// Falsche Antwort: freundlicher Hinweis, Audio nochmal, neuer Versuch. Bewertet wird nur der erste Versuch.
function choose(lesson, step, { task, prompt = "", options, correctId, speak, grade = true, big = true }) {
  const token = lessonRender(lesson, `
    <p class="task">${task}</p>
    ${prompt}
    <div class="choices n${options.length}">
      ${options.map((o) => `<button class="choice" data-id="${o.id}"><span class="${big ? "huge-pic" : "mid-pic"}">${pic(o.image)}</span></button>`).join("")}
    </div>
    <div class="feedback" id="fb"></div>`);
  on(".again", "click", () => speak());
  let first = true;
  let locked = false;
  on(".choice", "click", async (e) => {
    if (locked) return;
    const el = e.currentTarget;
    if (el.dataset.id === correctId) {
      locked = true;
      el.classList.add("right");
      chime("good");
      $("fb").innerHTML = `<span class="ok">${pick(PRAISE)}</span>`;
      if (grade) store.grade(current.profile, correctId, first);
      store.save();
      await play(item(correctId) || { en: "" });
      await wait(350);
      if (alive(token)) advance(lesson);
    } else {
      first = false;
      el.classList.add("wrong");
      el.disabled = true;
      chime("bad");
      $("fb").innerHTML = `<span class="try">Fast! Hör nochmal genau hin.</span>`;
      await wait(400);
      if (alive(token)) speak();
    }
  });
  setTimeout(() => alive(token) && speak(), 250);
}

function wordDistractors(unitId, id, n) {
  const u = unitById(unitId);
  return shuffle(u.words.filter((w) => w.id !== id)).slice(0, n);
}

function phraseDistractors(unitId, id, n) {
  const own = unitById(unitId).phrases.filter((p) => p.id !== id && p.image !== item(id).image);
  const others = [...content.items.values()].filter((x) => x.kind === "phrase" && x.unit !== unitId && x.image !== item(id).image);
  const pool = [...shuffle(own), ...shuffle(others)];
  const out = [];
  for (const p of pool) if (out.length < n && !out.some((o) => o.image === p.image)) out.push(p);
  return out;
}

// ---------- Übung: Hören → Bild antippen ----------
STEPS.listen = (lesson, step) => {
  const it = item(step.id);
  const options = shuffle([it, ...wordDistractors(step.unit, step.id, 3)]);
  choose(lesson, step, {
    task: "Hör zu und tipp das richtige Bild!",
    prompt: `<div class="row"><button class="speaker big again" aria-label="Nochmal hören">🔊</button></div>`,
    options,
    correctId: it.id,
    speak: () => promptAnd("Wo ist", it)
  });
};

// ---------- Übung: Satz hören → Bild wählen ----------
STEPS.phrasePic = (lesson, step) => {
  const it = item(step.id);
  const options = shuffle([it, ...phraseDistractors(step.unit, step.id, 2)]);
  choose(lesson, step, {
    task: "Welches Bild passt zum Satz?",
    prompt: `<div class="row"><button class="speaker big again" aria-label="Nochmal hören">🔊</button></div>`,
    options,
    correctId: it.id,
    speak: () => play(it),
    big: false
  });
};

// ---------- Übung: Memory (Bild + Ton) ----------
STEPS.memory = (lesson, step) => {
  const pairs = step.ids.map(item);
  const cards = shuffle(pairs.flatMap((it) => [{ it, face: "pic" }, { it, face: "sound" }]));
  let open = [];
  let found = 0;
  const token = lessonRender(lesson, `
    <p class="task">Memory: Finde Bild und Ton, die zusammengehören!</p>
    <div class="memory">
      ${cards.map((c, i) => `<button class="mcard" data-i="${i}"><span class="back">?</span><span class="front">${c.face === "pic" ? pic(c.it.image) : "🔊"}</span></button>`).join("")}
    </div>
    <div class="feedback" id="fb"></div>`);
  sayDe("Finde Bild und Ton, die zusammengehören!");
  on(".mcard", "click", async (e) => {
    const el = e.currentTarget;
    const c = cards[+el.dataset.i];
    if (el.classList.contains("flip") || open.length === 2) return;
    el.classList.add("flip");
    play(c.it);
    open.push({ el, c });
    if (open.length < 2) return;
    const [a, b] = open;
    if (a.c.it.id === b.c.it.id) {
      await wait(600);
      chime("good");
      a.el.classList.add("done");
      b.el.classList.add("done");
      open = [];
      if (++found === pairs.length) {
        $("fb").innerHTML = `<span class="ok">${pick(PRAISE)}</span>`;
        chime("win");
        await wait(1200);
        if (alive(token)) advance(lesson);
      }
    } else {
      await wait(1400);
      a.el.classList.remove("flip");
      b.el.classList.remove("flip");
      open = [];
    }
  });
};

// ---------- Übung: Was fehlt? ----------
STEPS.missing = async (lesson, step) => {
  const u = unitById(step.unit);
  const set = shuffle(u.words).slice(0, 4);
  const gone = pick(set);
  const rest = set.filter((x) => x !== gone);
  const others = shuffle(u.words.filter((w) => !set.includes(w))).slice(0, 2);
  const token = lessonRender(lesson, `
    <p class="task">Was fehlt? Schau dir die Bilder gut an!</p>
    <div class="missing-row" id="row">${set.map((w) => `<span class="mpic">${pic(w.image)}</span>`).join("")}</div>
    <div id="area"></div>`);
  await sayDe("Schau dir die Bilder gut an!");
  for (const w of set) {
    if (!alive(token)) return;
    await play(w);
    await wait(250);
  }
  await wait(600);
  if (!alive(token)) return;
  $("row").classList.add("closed");
  await sayDe("Augen zu!");
  await wait(900);
  if (!alive(token)) return;
  $("row").classList.remove("closed");
  $("row").innerHTML = rest.map((w) => `<span class="mpic">${pic(w.image)}</span>`).join("") + `<span class="mpic gap">❓</span>`;
  const options = shuffle([gone, ...others]);
  $("area").innerHTML = `<p class="task">Was fehlt?</p><div class="choices n${options.length}">${options.map((o) => `<button class="choice" data-id="${o.id}"><span class="huge-pic">${pic(o.image)}</span></button>`).join("")}</div><div class="feedback" id="fb"></div>`;
  sayDe("Was fehlt?");
  let first = true;
  on(".choice", "click", async (e) => {
    const el = e.currentTarget;
    if (el.dataset.id === gone.id) {
      el.classList.add("right");
      chime("good");
      $("fb").innerHTML = `<span class="ok">${pick(PRAISE)}</span>`;
      store.grade(current.profile, gone.id, first);
      app.querySelector(".gap").innerHTML = pic(gone.image);
      await play(gone);
      await wait(400);
      if (alive(token)) advance(lesson);
    } else {
      first = false;
      el.classList.add("wrong");
      el.disabled = true;
      chime("bad");
      $("fb").innerHTML = `<span class="try">Fast! Versuch es nochmal.</span>`;
    }
  });
};

// ---------- Übung: Nachsprechen mit Selbstvergleich ----------
STEPS.repeat = (lesson, step) => {
  const it = item(step.id);
  const mic = canRecord();
  let myUrl = null;
  let busy = false;
  const token = lessonRender(lesson, `
    <p class="task">Hör zu und sprich nach!</p>
    <div class="learn-card"><span class="huge-pic">${pic(it.image)}</span></div>
    <div class="row compare">
      <div class="cmp"><button class="speaker big" id="orig" aria-label="Original">🔊</button><span class="small">Original</span></div>
      ${mic ? `<div class="cmp"><button class="rec" id="rec" aria-label="Aufnehmen">🎙️<span class="rec-ring"></span></button><span class="small" id="reclabel">Aufnehmen</span></div>
      <div class="cmp"><button class="speaker big me" id="mine" aria-label="Meine Aufnahme" disabled>👂</button><span class="small">Ich</span></div>` : ""}
    </div>
    <div class="feedback" id="fb"></div>
    ${nextBtn("Weiter ➜", mic)}`);
  $("orig").onclick = () => play(it);
  $("next").onclick = () => {
    if (myUrl) URL.revokeObjectURL(myUrl);
    advance(lesson);
  };
  if (mic) {
    let active = null;
    $("rec").onclick = async () => {
      if (active) return active.stop();
      stopAudio();
      const btn = $("rec");
      btn.classList.add("on");
      $("reclabel").textContent = "Sprich jetzt!";
      try {
        active = await record(3500, (f) => btn.style.setProperty("--p", f));
        const url = await active.result;
        active = null;
        if (!alive(token)) return URL.revokeObjectURL(url);
        if (myUrl) URL.revokeObjectURL(myUrl);
        myUrl = url;
        btn.classList.remove("on");
        $("reclabel").textContent = "Nochmal";
        $("mine").disabled = false;
        $("next").disabled = false;
        $("next").classList.add("pulse");
        // Original und eigene Aufnahme direkt nacheinander zum Vergleichen
        await play(it);
        await wait(300);
        if (alive(token)) await playUrl(myUrl);
        if (alive(token)) $("fb").innerHTML = `<span class="ok">Hörst du den Unterschied? Du kannst es nochmal versuchen.</span>`;
      } catch (e) {
        active = null;
        if (!alive(token)) return;
        btn.classList.remove("on");
        $("reclabel").textContent = "Aufnehmen";
        $("fb").innerHTML = `<span class="try">Das Mikrofon ist aus. Sprich einfach laut nach!</span>`;
        $("next").disabled = false;
      }
    };
    $("mine").onclick = () => myUrl && playUrl(myUrl);
  }
  (async () => {
    await sayDe("Hör zu und sprich nach!");
    if (alive(token)) await play(it);
    if (alive(token) && mic) await sayDe("Tipp auf das Mikrofon und sprich!");
  })();
};

// ---------- Übung: Bewegungsaufgabe ----------
STEPS.action = (lesson, step) => {
  const it = item(step.id);
  const token = lessonRender(lesson, `
    <p class="task">Hör zu und mach mit!</p>
    <div class="learn-card action-card"><span class="huge-pic">${pic(it.image)}</span></div>
    <div class="row"><button class="speaker big again" aria-label="Nochmal hören">🔊</button></div>
    ${nextBtn("Geschafft! 💪")}`);
  on(".again", "click", () => play(it));
  $("next").onclick = () => {
    chime("good");
    store.grade(current.profile, it.id, true);
    store.save();
    advance(lesson);
  };
  (async () => {
    await sayDe("Hör zu und mach mit!");
    if (alive(token)) await play(it);
  })();
};

// ---------- Mini-Geschichte ----------
STEPS.story = (lesson, step) => {
  const u = unitById(step.unit);
  let i = 0;
  const token = lessonRender(lesson, `
    <p class="task">Hör dir die Geschichte an!</p>
    <div class="story-card">
      <span class="speaker-pic" id="who"></span>
      <span class="huge-pic" id="scene"></span>
    </div>
    <div class="story-dots">${u.story.map((_, k) => `<span class="dot" data-k="${k}"></span>`).join("")}</div>
    <div class="row">
      <button class="speaker big" id="again" aria-label="Nochmal">🔁</button>
      <button class="go-btn" id="next" disabled>Weiter ➜</button>
    </div>`);
  const show = async () => {
    const line = u.story[i];
    const sp = SPEAKERS[line.speaker] || { pitch: 1.05, pic: "🗣️" };
    $("who").innerHTML = pic(sp.pic);
    $("who").hidden = line.image === sp.pic;
    $("scene").innerHTML = pic(line.image);
    app.querySelectorAll(".story-dots .dot").forEach((d) => d.classList.toggle("on", +d.dataset.k <= i));
    $("next").disabled = true;
    await play(line, { pitch: sp.pitch });
    if (alive(token)) $("next").disabled = false;
  };
  $("again").onclick = show;
  $("next").onclick = () => {
    if (++i >= u.story.length) return advance(lesson);
    show();
  };
  show();
};

// ---------- Verständnisfrage zur Geschichte ----------
STEPS.question = (lesson, step) => {
  const q = step.q;
  const options = shuffle(q.choices.map(item));
  choose(lesson, step, {
    task: "Was war in der Geschichte?",
    prompt: `<div class="row"><button class="speaker big again" aria-label="Frage nochmal">🔊</button></div>`,
    options,
    correctId: q.answer,
    speak: () => play(q),
    grade: false
  });
};

// ---------- Reim zum Mitmachen ----------
STEPS.rhyme = (lesson, step) => {
  const r = unitById(step.unit).rhyme;
  let running = false;
  const token = lessonRender(lesson, `
    <p class="task">Ein Reim! Hör zu, klatsch und sprich mit!</p>
    <div class="learn-card"><span class="huge-pic" id="rpic">${pic(r.lines[0].image)}</span></div>
    <div class="row"><button class="speaker big" id="again" aria-label="Nochmal">🔁</button><button class="speaker big" id="clap" aria-label="Klatschen">👏</button></div>
    ${nextBtn("Weiter ➜", true)}`);
  const run = async () => {
    if (running) return;
    running = true;
    for (const line of r.lines) {
      if (!alive(token)) return;
      $("rpic").innerHTML = pic(line.image);
      $("rpic").classList.remove("bounce");
      void $("rpic").offsetWidth;
      $("rpic").classList.add("bounce");
      await play(line, { pitch: 1.15 });
      await wait(250);
    }
    running = false;
    if (alive(token)) $("next").disabled = false;
  };
  $("again").onclick = run;
  $("clap").onclick = () => chime("pop");
  $("next").onclick = () => advance(lesson);
  (async () => {
    await sayDe("Hör zu und sprich mit!");
    if (alive(token)) run();
  })();
};

// ---------- Ende der Lektion ----------
function finishLesson(lesson) {
  if (lesson.exam) return finishProbe(lesson);
  if (lesson.school) return finishSchoolLesson(lesson);
  const pid = current.profile;
  const first = !store.lessonDone(pid, lesson.u.id, lesson.n);
  store.setLessonDone(pid, lesson.u.id, lesson.n);
  const gained = Math.max(store.awardLesson(pid, lesson.u.id, lesson.n, store.diaRules(pid).en), store.diamonds(pid) - (lesson.d0 ?? store.diamonds(pid)));
  const streak = store.touchStreak(pid);
  store.save();
  const isLast = lesson.n === 4;
  render(`
    <div class="screen center result" style="--c:${lesson.u.color}">
      <h2>${pick(PRAISE)}</h2>
      ${gained ? `<div class="gems">${"💎".repeat(gained)}</div><p class="gem-text">+${gained} Diamanten</p>` : `<div class="result-stars"><span class="star on">★</span></div>`}
      <p class="sub">🔥 ${streak.count} ${streak.count === 1 ? "Tag" : "Tage"} in Folge</p>
      ${isLast && first ? `<p class="sub">Neuer Sticker für dein Album:</p><div class="stickers"><span class="sticker big-sticker">${pic(lesson.u.image)}</span></div>` : ""}
      ${lesson.n === 0 && first ? `<p class="sub">Neue Wörter im Album:</p><div class="stickers">${lesson.u.words.map((w) => `<span class="sticker">${pic(w.image)}</span>`).join("")}</div>` : ""}
      <button class="go-btn" id="next">Weiter ➜</button>
    </div>`);
  chime("win");
  showRewards(pid);
  setTimeout(() => sayEn(pick(PRAISE_EN)), 600);
  $("next").onclick = () => showUnit(lesson.u.id);
}

// ================= Schulfächer (Deutsch, Mathe, HSU …) =================
// Aufgabenarten: pairs (Paare finden), type (eintippen, optional vorher hat/ist wählen),
// choice (auswählen, z. B. "Stimmt das?"), sort (in Gruppen sortieren),
// syllables (Silben trennen), photo (im Heft schreiben + Foto als Nachweis),
// build (Satz aus Bausteinen bauen), flash (Blitzlesen), order (Reihenfolge, auch mit Bildern).

const norm = (s) => String(s || "").normalize("NFC").replace(/\s+/g, " ").trim();
const singleStep = (q) => ({ kind: q.kind, q });

// Frage und richtige Antwort als Text (für Elternbereich und Ergebnis)
function describe(q) {
  if (q.kind === "type") return [q.prompt || visText(q.vis), [q.before, q.choose?.answer, q.answer].filter(Boolean).join(" ")];
  if (q.kind === "syllables") return [q.word, q.answer];
  return [q.prompt || q.say || visText(q.vis), q.visOptions ? visText(q.answer) : q.answer];
}

function buildSchoolLesson(u, n) {
  const l = u.lessons[n];
  if (l.test) return shuffle(u.singles.filter((q) => !PUZZLE_KINDS.includes(q.kind))).slice(0, l.count || 12).map((q) => ({ ...singleStep(q), unit: u.id }));
  if (l.pick) return shuffle(u.singles.filter((q) => q.id.startsWith(l.pick))).slice(0, l.count || 10).map((q) => ({ ...singleStep(q), unit: u.id }));
  // draw: Lektion mit größerem Aufgabenvorrat, jedes Mal eine andere Auswahl (Reihenfolge bleibt)
  let tasks = l.tasks;
  if (l.draw && tasks.length > l.draw) {
    const keep = new Set(shuffle(tasks.map((_, i) => i)).slice(0, l.draw));
    tasks = tasks.filter((_, i) => keep.has(i));
  }
  let steps = tasks.map((t) => (["pairs", "sort", "photo", "paint", "lesen"].includes(t.kind) ? { kind: t.kind, t } : singleStep(t)));
  if (l.mix) steps = shuffle(steps);
  return steps.map((s) => ({ unit: u.id, ...s }));
}

// Ergebnis einer Einzelfrage: Lernkartei, Punkte, und bei Fehler am Ende der Lektion nochmal
function score(lesson, step, id, correct) {
  const pid = current.profile;
  if (step.retry) return;
  store.grade(pid, id, correct);
  store.save();
  if (!step.review) {
    lesson.total++;
    if (correct) lesson.right++;
  }
  if (!correct) {
    if (!lesson.missed.includes(id)) lesson.missed.push(id);
    if (!lesson.isTest) lesson.steps.push({ ...singleStep(item(id).q), unit: item(id).unit, retry: true });
  }
}

// Falsch getippt: zählt für die Auswertung (Fehlklicks pro Durchgang, häufige falsche Antworten)
function miss(lesson, step, id, picked) {
  chime("bad");
  lesson.wrongClicks++;
  if (id && !step.review) {
    store.missPick(current.profile, id, picked);
    store.save();
  }
}

// Probe: Antwort wird nur gemerkt, keine Rückmeldung, gleich weiter
async function examAnswer(lesson, step, id, correct, picked, token) {
  score(lesson, step, id, correct);
  if (!correct) {
    lesson.wrongClicks++;
    store.missPick(current.profile, id, picked);
    store.save();
  }
  chime("pop");
  await wait(350);
  if (alive(token)) advance(lesson);
}

// Aufgabenzeile mit Vorlese-Knopf (je nach Einstellung des Profils)
function taskHead(text) {
  const m = voiceMode();
  if (m === "aus") return `<p class="task">${esc(text)}</p>`;
  return `${m === "selbst" ? `<p class="read-self">📖 Lies die Aufgabe selbst!</p>` : ""}
    <div class="task-row"><p class="task">${esc(text)}</p><button class="speaker again ${m === "selbst" ? "waiting" : ""}" aria-label="Vorlesen" ${m === "selbst" ? "disabled" : ""}>🔊</button></div>`;
}
// Gleiche Aufgabenstellung wird pro Lektion nur einmal von selbst vorgelesen,
// danach nur noch auf Tipp aufs 🔊 (Wunsch Christin: sonst nervt es ringsherum)
let spokenTasks = new Set();
const resetSpoken = () => (spokenTasks = new Set());
// Wort vorne im Vorlesetext ("Affe. Wie viele Silben hat Affe?") → "Affe"
function sayWord(text) {
  const m = /^([^.?!]{1,30})\. (.+)$/.exec(String(text || ""));
  return m && m[2].includes(m[1]) ? m[1] : "";
}
function wireVoice(token, say, key, word) {
  const m = voiceMode();
  if (m === "aus") return;
  const k = String(key || "").trim().toLowerCase();
  const fresh = !k || !spokenTasks.has(k);
  if (k) spokenTasks.add(k);
  // Aufgabe schon bekannt: der Lautsprecher sagt nur noch das Wort
  on(".again", "click", () => {
    token.heard = true;
    if (!fresh && word) sayDe(word);
    else say();
  });
  if (m === "auto" && fresh) setTimeout(() => alive(token) && say(), 250);
  else
    setTimeout(() => {
      if (alive(token)) app.querySelectorAll(".again").forEach((b) => {
        b.disabled = false;
        b.classList.remove("waiting");
      });
    }, VOICE_WAIT_MS);
}


// ---------- Vorlesen in HSU (Wunsch Christin, Version 36) ----------
// Jeder längere Text (Merkkarte, Frage, Erklärung) bekommt einen eigenen Lautsprecher-Knopf.
let readAloud = false;
const SAY_SEL = ".rule-list li, .rule-ex p, .rule-trick, .prompt-text, .explain, .task";
function addSpeakers() {
  if (!readAloud) return;
  app.querySelectorAll(SAY_SEL).forEach((el) => {
    if (el.dataset.say || el.closest(".say-wrap")) return;
    const text = el.textContent.replace(/\s+/g, " ").trim();
    if (text.length < 20) return;
    if (el.classList.contains("task") && el.parentElement?.querySelector(".again")) return;
    el.dataset.say = "1";
    const b = document.createElement("button");
    b.className = "say-btn";
    b.type = "button";
    b.setAttribute("aria-label", "Vorlesen");
    b.textContent = "🔊";
    b.dataset.text = text;
    el.prepend(b);
  });
}
new MutationObserver(() => addSpeakers()).observe(app, { childList: true, subtree: true });
document.addEventListener("click", (e) => {
  const b = e.target.closest && e.target.closest(".say-btn");
  if (!b) return;
  e.stopPropagation();
  e.preventDefault();
  sayDe(b.dataset.text);
}, true);

function promptCard(text, letter = false) {
  const long = !letter && String(text).length > 70 ? " long-card" : "";
  return `<div class="prompt-card${letter ? " letter-card" : ""}${long}"><span class="prompt-text">${esc(text)}</span></div>`;
}

// ================= Regeln =================
// Regeltext: **so** wird gelb markiert
const ruleFmt = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, "<mark>$1</mark>");
const rulePlain = (s) => String(s).replace(/\*\*/g, "");
function ruleCardHtml(r) {
  return `<div class="rule-card">
    <div class="rule-head"><span class="rule-icon">${pic(r.icon || "💡")}</span><div><small>Merke!</small><b>${esc(r.title)}</b></div></div>
    <ul class="rule-list">${r.merke.map((m) => `<li>${ruleFmt(m)}</li>`).join("")}</ul>
    ${(r.bilder || []).length ? `<div class="rule-pics">${r.bilder.map(([n, t]) => `<figure>${zeichImg(n)}<figcaption>${esc(t)}</figcaption></figure>`).join("")}</div>` : ""}
    ${(r.beispiele || []).length ? `<div class="rule-ex"><small>Beispiele</small>${r.beispiele.map((b) => `<p>${ruleFmt(b)}</p>`).join("")}</div>` : ""}
    ${r.trick ? `<p class="rule-trick">🔍 <b>Trick:</b> ${ruleFmt(r.trick)}</p>` : ""}
  </div>`;
}
const ruleSay = (r) => r.say || [r.title, ...r.merke].map(rulePlain).join(". ");
// Knopf "Regel ansehen" nach einem Fehler
const ruleLink = (q) => (q && q.regel && content.rules.has(q.regel) ? `<button class="rule-link" data-r="${esc(q.regel)}">💡 Regel ansehen</button>` : "");
function showRuleOverlay(id) {
  const r = content.rules.get(id);
  if (!r) return;
  const box = document.createElement("div");
  box.className = "rule-overlay";
  box.innerHTML = `<div class="rule-pop">${ruleCardHtml(r)}<button class="go-btn rule-close">Alles klar ➜</button></div>`;
  document.body.appendChild(box);
  box.querySelector(".rule-close").onclick = () => box.remove();
  box.onclick = (e) => e.target === box && box.remove();
  if (voiceMode() === "auto") sayDe(ruleSay(r));
}
document.addEventListener("click", (e) => {
  const b = e.target.closest && e.target.closest(".rule-link");
  if (b) showRuleOverlay(b.dataset.r);
});

STEPS.rule = (lesson, step) => {
  const r = content.rules.get(step.id);
  const token = lessonRender(lesson, `
    ${taskHead("Lies dir die Regel durch!")}
    ${ruleCardHtml(r)}
    <button class="go-btn" id="next">Verstanden ➜</button>`);
  wireVoice(token, () => sayDe(ruleSay(r)), "regel-" + r.id);
  $("next").onclick = () => advance(lesson);
};

// Regelheft: alle Regeln der Stufen dieses Fachs
function rulesFor(stageIds) {
  return [...content.rules.values()].filter((r) => stageIds.includes(r.stage));
}
function showRuleBook(subjectId, stageIds) {
  readAloud = subjectId === "hsu";
  const rules = rulesFor(stageIds);
  render(`
    <div class="screen rulebook">
      <header class="bar">
        <button class="icon-btn back-btn" id="back" aria-label="Zurück"><span class="back-arrow">←</span> Zurück</button>
      </header>
      <h2 class="subject-title">📘 ${subjectId === "hsu" ? "Mein Wissensheft" : "Mein Regelheft"}</h2>
      ${stageIds.map((sid) => {
        const list = rules.filter((r) => r.stage === sid);
        const st = content.subjects.flatMap((x) => x.stages).find((x) => x.id === sid);
        return list.length ? `<h3 class="stage-title">${esc(st ? st.title : "")}</h3>
          <div class="rule-index">${list.map((r) => `<button class="rule-item" data-r="${esc(r.id)}"><span class="rule-icon">${pic(r.icon || "💡")}</span><span>${esc(r.title)}</span></button>`).join("")}</div>` : "";
      }).join("")}
    </div>`);
  $("back").onclick = () => showHome(subjectId);
  on(".rule-item", "click", (e) => showRuleOverlay(e.currentTarget.dataset.r));
}

// ---------- Übung: Textmarker (Wörter nach Wortart anmalen) ----------
STEPS.mark = (lesson, step) => {
  const q = step.q;
  const byKey = Object.fromEntries(q.colors.map((c) => [c.key, c]));
  const need = q.tokens.filter((x) => x.k).length;
  let cur = q.colors.length === 1 ? q.colors[0].key : null;
  let found = 0;
  let first = true;
  const token = lessonRender(lesson, `
    ${taskHead(q.task || "Tipp eine Farbe an, dann die passenden Wörter.")}
    <div class="paint-pal">${q.colors.map((c) => `<button class="pcolor ${cur === c.key ? "sel" : ""}" data-k="${c.key}" style="--pc:${c.color}"><span>${esc(c.label)}</span></button>`).join("")}</div>
    <div class="mark-text ${q.cloud ? "mark-cloud" : ""}">${q.tokens.map((x, i) => `<button class="mword" data-i="${i}">${esc(x.w)}</button>`).join(" ")}</div>
    <p class="hint" id="left">${q.hideLeft ? "Gefunden: 0" : `Noch ${need} ${need === 1 ? "Wort" : "Wörter"} zu finden`}</p>
    <div class="feedback" id="fb"></div>
    <button class="go-btn" id="next" hidden>Weiter ➜</button>`);
  wireVoice(token, () => sayDe(q.say || q.task || "Male die Wörter an!"), q.task || "mark");
  $("next").onclick = () => advance(lesson);
  on(".pcolor", "click", (e) => {
    app.querySelectorAll(".pcolor").forEach((b) => b.classList.remove("sel"));
    e.currentTarget.classList.add("sel");
    cur = e.currentTarget.dataset.k;
    chime("pop");
  });
  on(".mword", "click", (e) => {
    const el = e.currentTarget;
    const tk = q.tokens[+el.dataset.i];
    if (el.classList.contains("done") || found >= need) return;
    if (!cur) return ($("fb").innerHTML = `<span class="try">Tipp zuerst oben eine Farbe an!</span>`);
    if (tk.k === cur) {
      el.classList.add("done");
      el.style.setProperty("--mc", byKey[cur].color);
      chime("pop");
      $("fb").innerHTML = "";
      found++;
      $("left").textContent = q.hideLeft ? `Gefunden: ${found}` : found < need ? `Noch ${need - found} ${need - found === 1 ? "Wort" : "Wörter"} zu finden` : "";
      if (found === need) {
        score(lesson, step, q.id, first);
        chime("win");
        $("fb").innerHTML = `<span class="ok">${pick(PRAISE)} Alle gefunden!</span>${q.explain ? `<p class="explain">${esc(q.explain)}</p>` : ""}`;
        $("next").hidden = false;
      }
    } else {
      first = false;
      miss(lesson, step, q.id, `${tk.word} (${tk.k ? byKey[tk.k].label : "keins davon"} statt ${byKey[cur].label})`);
      el.classList.add("wrong");
      setTimeout(() => el.classList.remove("wrong"), 500);
      const what = q.gehoert
        ? (tk.k ? `„${tk.word}“ gehört zu „${byKey[tk.k].label}“.` : `„${tk.word}“ gehört nicht zu „${byKey[cur].label}“.`)
        : tk.k ? `„${tk.word}“ ist ein ${byKey[tk.k].label}.` : `„${tk.word}“ ist kein ${byKey[cur].label}.`;
      const why = (q.why || {})[tk.word.toLowerCase()] || (q.why || {})[tk.word];
      $("fb").innerHTML = `<span class="try">${esc(what)}</span>${why ? `<p class="explain">${esc(why)}</p>` : ""}${ruleLink(q)}`;
    }
  });
};

// ---------- Übung: Eintippen ----------
STEPS.type = (lesson, step) => {
  const q = step.q;
  let first = true;
  let chosen = q.choose ? null : "";
  const token = lessonRender(lesson, `
    ${taskHead(q.task || "Schreib die Antwort!")}
    ${q.vis ? `<div class="prompt-card vis-card">${vis(q.vis)}</div>` : ""}
    ${q.prompt ? promptCard(q.prompt, q.letter) : ""}
    ${q.choose ? `<div class="choices text-choices" id="ch">${q.choose.options.map((o) => `<button class="choice" data-v="${esc(o)}"><span class="word">${esc(o)}</span></button>`).join("")}</div>` : ""}
    <div class="type-row" id="tr" ${q.choose ? "hidden" : ""}>
      <span class="before" id="before">${esc(q.before || "")}</span>
      <input id="ans" class="input type-input" ${q.num ? 'inputmode="numeric" pattern="[0-9]*"' : ""} autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="done">
    </div>
    <div class="feedback" id="fb"></div>
    <button class="go-btn" id="check" ${q.choose ? "hidden" : ""}>Prüfen ✓</button>
    <button class="go-btn" id="next" hidden>Weiter ➜</button>`);
  wireVoice(token, () => sayDe(q.say || q.task || q.prompt), q.task || q.say || q.prompt, sayWord(q.say));
  const showInput = () => {
    $("before").textContent = [q.before, chosen].filter(Boolean).join(" ");
    $("tr").hidden = false;
    $("check").hidden = false;
    $("ans").focus();
  };
  on("#ch .choice", "click", (e) => {
    if (chosen) return;
    const el = e.currentTarget;
    if (lesson.exam) {
      chosen = el.dataset.v;
      if (chosen !== q.choose.answer) first = false;
      el.classList.add("sel");
      app.querySelectorAll("#ch .choice").forEach((b) => (b.disabled = true));
      return showInput();
    }
    if (el.dataset.v === q.choose.answer) {
      chosen = el.dataset.v;
      el.classList.add("right");
      chime("good");
      app.querySelectorAll("#ch .choice").forEach((b) => (b.disabled = true));
      $("fb").innerHTML = "";
      showInput();
    } else {
      first = false;
      el.classList.add("wrong");
      el.disabled = true;
      miss(lesson, step, q.id, el.dataset.v);
      $("fb").innerHTML = `<span class="try">Hmm, probier das andere!</span>`;
    }
  });
  if (!q.choose) setTimeout(() => alive(token) && $("ans").focus(), 300);
  const check = async () => {
    const typed = norm($("ans").value);
    if (!typed) return;
    const full = norm([q.before, chosen, q.answer].filter(Boolean).join(" "));
    const ok = typed === norm(q.answer) || typed === full || (q.also || []).some((a) => norm(a) === typed);
    $("ans").disabled = true;
    $("check").hidden = true;
    if (lesson.exam) return examAnswer(lesson, step, q.id, ok && first, $("ans").value, token);
    if (ok) {
      $("ans").classList.add("right");
      chime("good");
      $("fb").innerHTML = `<span class="ok">${pick(PRAISE)}</span>`;
      score(lesson, step, q.id, first);
      await wait(900);
      if (alive(token)) advance(lesson);
    } else {
      $("ans").classList.add("wrong");
      miss(lesson, step, q.id, $("ans").value);
      $("fb").innerHTML = `<span class="try">Richtig ist:</span> <span class="solution">${esc(full)}</span>${ruleLink(q)}`;
      score(lesson, step, q.id, false);
      $("next").hidden = false;
    }
  };
  $("check").onclick = check;
  $("ans").addEventListener("keydown", (e) => e.key === "Enter" && check());
  $("next").onclick = () => advance(lesson);
};

// ---------- Übung: Auswählen (auch "Stimmt das?") ----------
STEPS.choice = (lesson, step) => {
  const q = step.q;
  let first = true;
  let locked = false;
  const opts = q.keepOrder ? q.options : shuffle(q.options);
  const token = lessonRender(lesson, `
    ${taskHead(q.task || "Was ist richtig?")}
    ${q.vis ? `<div class="prompt-card vis-card">${vis(q.vis)}${q.showText ? `<span class="prompt-text">${esc(q.prompt)}</span>` : ""}</div>` : q.pic ? `<div class="prompt-card pic-card"><span class="huge-pic">${pic(q.pic)}</span>${q.showText ? `<span class="prompt-text">${esc(q.prompt)}</span>` : ""}</div>` : q.prompt && q.prompt !== q.task && (!q.visOptions || q.showText) ? promptCard(q.prompt, q.letter) : ""}
    <div class="choices ${q.visOptions ? "vis-choices" : q.picOptions ? "pic-choices" : "text-choices"} ${q.bigOptions ? "big-options" : ""} ${!q.visOptions && !q.picOptions && opts.some((o) => String(o).length > 16) ? "flash-long" : ""}">${opts.map((o) => `<button class="choice" data-v="${esc(o)}" aria-label="${esc(q.visOptions ? visText(o) : o)}">${q.visOptions ? vis(o) : q.picOptions ? `<span class="mid-pic">${pic(o)}</span>` : `<span class="word">${q.picText ? pic(o) : esc(o)}</span>`}</button>`).join("")}</div>
    <div class="feedback" id="fb"></div>
    <button class="go-btn" id="next" hidden>Weiter ➜</button>`);
  wireVoice(token, () => sayDe(q.say || q.task || q.prompt), q.task || q.say || q.prompt, sayWord(q.say));
  on(".choices .choice", "click", async (e) => {
    if (locked) return;
    const el = e.currentTarget;
    if (lesson.exam) {
      locked = true;
      el.classList.add("sel");
      return examAnswer(lesson, step, q.id, el.dataset.v === q.answer, el.dataset.v, token);
    }
    if (el.dataset.v === q.answer) {
      locked = true;
      el.classList.add("right");
      chime("good");
      score(lesson, step, q.id, first);
      // Nachmessen (optische Täuschungen): nach der Antwort das Bild mit Messlinien zeigen
      if (q.after && document.querySelector(".huge-pic")) document.querySelector(".huge-pic").innerHTML = pic(q.after);
      if (q.explain || q.after) {
        $("fb").innerHTML = `<span class="ok">${first ? pick(PRAISE) : "Genau."}</span>${q.explain ? `<p class="explain">${esc(q.explain)}</p>` : ""}`;
        $("next").hidden = false;
      } else {
        $("fb").innerHTML = `<span class="ok">${pick(PRAISE)}</span>`;
        await wait(800);
        if (alive(token)) advance(lesson);
      }
    } else {
      first = false;
      el.classList.add("wrong");
      el.disabled = true;
      miss(lesson, step, q.id, el.dataset.v);
      $("fb").innerHTML = `<span class="try">Nicht ganz. Versuch es nochmal!</span>${ruleLink(q)}`;
    }
  });
  $("next").onclick = () => advance(lesson);
};

// ---------- Übung: Satz bauen (Satzglieder antippen, in die richtige Reihenfolge bringen) ----------
// Aufgabe: { kind: "build", tiles: ["der Hund", "bellt", "laut"], answers: [["der Hund","bellt","laut"], …], end: ".", show? (Satz oben) }
// Der erste Baustein im Satz bekommt automatisch einen großen Anfangsbuchstaben.
const capFirst = (s) => (s ? s[0].toUpperCase() + s.slice(1) : s);
function buildText(parts, end) {
  return parts.map((p, i) => (i === 0 ? capFirst(p) : p)).join(" ").replace(/ ([,.!?:])/g, "$1") + (end || "");
}
STEPS.build = (lesson, step) => {
  const q = step.q;
  let first = true;
  const pool = shuffle(q.tiles.map((text, i) => ({ text, i })));
  let placed = [];
  const token = lessonRender(lesson, `
    ${taskHead(q.task || "Bau den Satz!")}
    ${q.show ? promptCard(q.show) : ""}
    <div class="build-line" id="line"></div>
    <div class="build-pool" id="pool"></div>
    <div class="feedback" id="fb"></div>
    <button class="go-btn" id="check" disabled>Prüfen ✓</button>
    <button class="go-btn" id="next" hidden>Weiter ➜</button>`);
  wireVoice(token, () => sayDe(q.say || q.task || "Bau den Satz!"), q.task || q.say || "build");
  const draw = () => {
    const words = placed.map((t) => t.text);
    $("line").innerHTML = placed.length
      ? placed.map((t, k) => `<button class="tile placed" data-k="${k}">${esc(k === 0 ? capFirst(t.text) : t.text)}</button>`).join("") + (q.end ? `<span class="build-end">${esc(q.end)}</span>` : "")
      : `<span class="build-empty">Tipp unten die Bausteine an.</span>`;
    $("pool").innerHTML = pool.map((t) => `<button class="tile" data-i="${t.i}" ${placed.includes(t) ? "disabled" : ""}>${esc(t.text)}</button>`).join("");
    $("check").disabled = words.length !== q.tiles.length;
    on("#pool .tile", "click", (e) => {
      const t = pool.find((x) => x.i === +e.currentTarget.dataset.i);
      if (placed.includes(t)) return;
      placed.push(t);
      chime("pop");
      draw();
    });
    on("#line .tile", "click", (e) => {
      if ($("check").hidden) return;
      placed.splice(+e.currentTarget.dataset.k, 1);
      draw();
    });
  };
  draw();
  const same = (a, b) => a.length === b.length && a.every((w, k) => norm(w).toLowerCase() === norm(b[k]).toLowerCase());
  $("check").onclick = async () => {
    const words = placed.map((t) => t.text);
    const ok = q.answers.some((a) => same(a, words));
    const built = buildText(words, q.end);
    if (lesson.exam) {
      $("check").hidden = true;
      return examAnswer(lesson, step, q.id, ok, built, token);
    }
    if (ok) {
      $("check").hidden = true;
      $("line").classList.add("right");
      chime("good");
      score(lesson, step, q.id, first);
      $("fb").innerHTML = `<span class="ok">${first ? pick(PRAISE) : "Genau."}</span>${q.explain ? `<p class="explain">${esc(q.explain)}</p>` : ""}`;
      if (q.explain) $("next").hidden = false;
      else {
        await wait(900);
        if (alive(token)) advance(lesson);
      }
    } else if (first) {
      first = false;
      miss(lesson, step, q.id, built);
      $("line").classList.add("shake");
      setTimeout(() => $("line")?.classList.remove("shake"), 400);
      $("fb").innerHTML = `<span class="try">${esc(q.hint || "Nicht ganz. Tipp einen Baustein an, um ihn zurückzulegen, und versuch es nochmal!")}</span>`;
    } else {
      $("check").hidden = true;
      miss(lesson, step, q.id, built);
      $("fb").innerHTML = `<span class="try">Richtig ist zum Beispiel:</span> <span class="solution">${esc(buildText(q.answers[0], q.end))}</span>${ruleLink(q)}`;
      score(lesson, step, q.id, false);
      $("next").hidden = false;
    }
  };
  $("next").onclick = () => advance(lesson);
};

// ---------- Übung: Schaubild beschriften (Begriffe den Nummern im Bild zuordnen) ----------
// Aufgabe: { kind: "label", image: "auge-vorn", spots: [{ x: 150, y: 22, answer: "Augenbraue" }, …], w: 300, h: 200, extra: ["Nase"] }
// x/y in Bildkoordinaten (viewBox). Nummer antippen (oder es ist automatisch die nächste freie), dann Begriff antippen.
// Beschriftungslinien: Spot mit tx/ty = Nummer steht bei x/y, ein Strich führt zum Teil bei tx/ty.
function leaderLines(spots, W, H) {
  const ls = spots.filter((s) => s.x != null && s.tx != null);
  if (!ls.length) return "";
  return `<svg class="label-lines" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" aria-hidden="true">${ls.map((s) =>
    `<line x1="${s.x}" y1="${s.y}" x2="${s.tx}" y2="${s.ty}" class="ll-halo"/><line x1="${s.x}" y1="${s.y}" x2="${s.tx}" y2="${s.ty}" class="ll"/><circle cx="${s.tx}" cy="${s.ty}" r="4" class="ll-end"/>`).join("")}</svg>`;
}
// Etikett mit Strich: am linken Rand linksbündig, am rechten rechtsbündig, damit es nicht abgeschnitten wird.
function tagPos(s, W, H) {
  const top = `top:${(s.y / H) * 100}%`;
  if (s.tx == null || (s.x > W * 0.2 && s.x < W * 0.8)) return `left:${(s.x / W) * 100}%;${top}`;
  return s.x <= W * 0.2 ? `left:1.5%;${top};transform:translate(0,-50%)` : `left:98.5%;${top};transform:translate(-100%,-50%)`;
}
STEPS.label = (lesson, step) => {
  const q = step.q;
  let first = true;
  const n = q.spots.length;
  const fill = Array(n).fill(null);
  const locked = Array(n).fill(false);
  let active = 0;
  const words = shuffle([...q.spots.map((s) => s.answer), ...(q.extra || [])]);
  const W = q.w || 300, H = q.h || 200;
  const token = lessonRender(lesson, `
    ${taskHead(q.task || "Beschrifte das Bild!")}
    ${q.image ? `<div class="label-pic ${q.text ? "small" : ""}"><img src="img/zeichnungen/${q.image}.svg" alt="">${leaderLines(q.spots, W, H)}${q.spots.map((s, k) => s.x == null ? "" : q.labels ? `<span class="label-tag" style="${tagPos(s, W, H)}">${esc(s.answer)}</span>` : `<button class="label-dot" data-k="${k}" style="left:${(s.x / W) * 100}%;top:${(s.y / H) * 100}%">${k + 1}</button>`).join("")}</div>` : ""}
    ${q.text && readAloud ? `<button class="say-btn say-cloze" data-text="${esc(q.text.join(" ").replace(/__/g, "Lücke"))}" aria-label="Vorlesen">🔊</button>` : ""}
    <div class="${q.text ? "label-cloze" : "label-rows"}" id="rows"></div>
    <div class="build-pool" id="pool"></div>
    <div class="feedback" id="fb"></div>
    <button class="go-btn" id="check" disabled>Prüfen ✓</button>
    <button class="go-btn" id="next" hidden>Weiter ➜</button>`);
  wireVoice(token, () => sayDe(q.task || "Beschrifte das Bild!"), q.task || "label");
  const nextFree = () => { const k = fill.findIndex((x, i) => x === null && !locked[i]); return k < 0 ? active : k; };
  const draw = () => {
    const gap = (k) => `<button class="label-row label-gap ${k === active && !$("check").hidden ? "active" : ""} ${locked[k] ? "right" : ""}" data-k="${k}">${fill[k] === null ? "&nbsp;" : esc(fill[k])}</button>`;
    let g = 0;
    if (q.text) $("rows").innerHTML = q.text.map((para) => `<p>${esc(para).replace(/__/g, () => gap(g++))}</p>`).join("");
    else $("rows").innerHTML = q.spots.map((s, k) => `<button class="label-row ${k === active && !$("check").hidden ? "active" : ""} ${locked[k] ? "right" : ""}" data-k="${k}"><span class="label-num">${k + 1}</span><span class="label-word">${fill[k] === null ? "…" : esc(fill[k])}</span></button>`).join("");
    document.querySelectorAll(".label-dot").forEach((d) => d.classList.toggle("active", +d.dataset.k === active && !$("check").hidden));
    $("pool").innerHTML = words.map((w, i) => `<button class="tile" data-i="${i}" ${fill.includes(w) ? "disabled" : ""}>${esc(w)}</button>`).join("");
    $("check").disabled = fill.some((x) => x === null);
    const pickRow = (e) => {
      if ($("check").hidden) return;
      const k = +e.currentTarget.dataset.k;
      if (locked[k]) return;
      if (k === active && fill[k] !== null) fill[k] = null;
      active = k;
      draw();
    };
    on("#rows .label-row", "click", pickRow);
    on(".label-dot", "click", pickRow);
    on("#pool .tile", "click", (e) => {
      if ($("check").hidden) return;
      fill[active] = words[+e.currentTarget.dataset.i];
      chime("pop");
      active = nextFree();
      draw();
    });
  };
  draw();
  const built = () => q.text ? (() => { let k = 0; return q.text.join(" ").replace(/__/g, () => fill[k++] || "?"); })() : fill.map((w, k) => `${k + 1} ${w || "?"}`).join(", ");
  $("check").onclick = async () => {
    const right = q.spots.map((s, k) => fill[k] === s.answer);
    const ok = right.every(Boolean);
    if (lesson.exam) {
      $("check").hidden = true;
      return examAnswer(lesson, step, q.id, ok, built(), token);
    }
    if (ok) {
      $("check").hidden = true;
      locked.fill(true);
      draw();
      chime("good");
      score(lesson, step, q.id, first);
      $("fb").innerHTML = `<span class="ok">${first ? pick(PRAISE) : "Genau."}</span>${q.explain ? `<p class="explain">${esc(q.explain)}</p>` : ""}`;
      if (q.explain) $("next").hidden = false;
      else {
        await wait(1100);
        if (alive(token)) advance(lesson);
      }
    } else if (first) {
      first = false;
      miss(lesson, step, q.id, built());
      right.forEach((r, k) => { if (r) locked[k] = true; else fill[k] = null; });
      active = nextFree();
      draw();
      $("rows").classList.add("shake");
      setTimeout(() => $("rows")?.classList.remove("shake"), 400);
      $("fb").innerHTML = `<span class="try">${right.filter(Boolean).length} von ${n} stimmen schon (grün). ${q.text ? "Schau aufs Bild und versuch" : "Versuch"} die anderen nochmal!</span>`;
    } else {
      $("check").hidden = true;
      miss(lesson, step, q.id, built());
      q.spots.forEach((s, k) => { fill[k] = s.answer; });
      draw();
      document.querySelectorAll(".label-row").forEach((r, k) => r.classList.add(right[k] ? "right" : "fixed"));
      $("fb").innerHTML = `<span class="try">So ist es richtig. ${q.text ? "Lies den Text nochmal durch." : "Schau dir die Nummern nochmal an."}</span>${ruleLink(q)}`;
      score(lesson, step, q.id, false);
      $("next").hidden = false;
    }
  };
  $("next").onclick = () => advance(lesson);
};

// ---------- Übung: Reihenfolge (Bilder oder Wörter der Reihe nach antippen) ----------
// Aufgabe: { kind: "order", tiles: ["🌱 Samen", "🌿 Keimling", "🌻 Blume"] } – tiles in der richtigen Reihenfolge, angezeigt gemischt.
STEPS.order = (lesson, step) => {
  const q = step.q;
  let first = true;
  let pool = shuffle(q.tiles.map((text, i) => ({ text, i })));
  if (pool.every((t, k) => t.i === k)) pool = pool.reverse();
  let placed = [];
  const tile = (t, attrs, cls = "") => `<button class="tile ${cls} ${q.pics ? "pic-tile" : ""}" ${attrs}>${q.pics ? pic(t.text) : esc(t.text)}</button>`;
  const token = lessonRender(lesson, `
    ${taskHead(q.task || "Was kommt zuerst? Tipp der Reihe nach!")}
    <div class="build-line order-line" id="line"></div>
    <div class="build-pool" id="pool"></div>
    <div class="feedback" id="fb"></div>
    <button class="go-btn" id="check" disabled>Prüfen ✓</button>
    <button class="go-btn" id="next" hidden>Weiter ➜</button>`);
  wireVoice(token, () => sayDe(q.say || q.task || "Was kommt zuerst? Tipp der Reihe nach!"), q.task || q.say || "order");
  const draw = () => {
    $("line").innerHTML = placed.length
      ? placed.map((t, k) => `${k ? `<span class="order-arrow">→</span>` : ""}${tile(t, `data-k="${k}"`, "placed")}`).join("")
      : `<span class="build-empty">Tipp unten an, was zuerst kommt.</span>`;
    $("pool").innerHTML = pool.map((t) => tile(t, `data-i="${t.i}" ${placed.includes(t) ? "disabled" : ""}`)).join("");
    $("check").disabled = placed.length !== q.tiles.length;
    on("#pool .tile", "click", (e) => {
      const t = pool.find((x) => x.i === +e.currentTarget.dataset.i);
      if (placed.includes(t)) return;
      placed.push(t);
      chime("pop");
      draw();
    });
    on("#line .tile", "click", (e) => {
      if ($("check").hidden) return;
      placed.splice(+e.currentTarget.dataset.k, 1);
      draw();
    });
  };
  draw();
  const plain = (s) => String(s).replace(/\[\[[^\]]+\]\]/g, "").replace(/^\P{L}+/u, "").trim() || s;
  const shown = (list) => list.map(plain).join(" → ");
  $("check").onclick = async () => {
    const ok = placed.every((t, k) => t.i === k);
    const built = shown(placed.map((t) => t.text));
    if (lesson.exam) {
      $("check").hidden = true;
      return examAnswer(lesson, step, q.id, ok, built, token);
    }
    if (ok) {
      $("check").hidden = true;
      $("line").classList.add("right");
      chime("good");
      score(lesson, step, q.id, first);
      $("fb").innerHTML = `<span class="ok">${first ? pick(PRAISE) : "Genau."}</span>${q.explain ? `<p class="explain">${esc(q.explain)}</p>` : ""}`;
      if (q.explain) $("next").hidden = false;
      else {
        await wait(900);
        if (alive(token)) advance(lesson);
      }
    } else if (first) {
      first = false;
      miss(lesson, step, q.id, built);
      $("line").classList.add("shake");
      setTimeout(() => $("line")?.classList.remove("shake"), 400);
      $("fb").innerHTML = `<span class="try">Nicht ganz. Tipp oben ein Bild an, um es zurückzulegen, und versuch es nochmal!</span>`;
    } else {
      $("check").hidden = true;
      miss(lesson, step, q.id, built);
      $("fb").innerHTML = `<span class="try">Richtig ist:</span> <div class="order-solution">${q.tiles.map((x) => (q.pics ? pic(x) : esc(x))).join(` <span class="order-arrow">→</span> `)}</div>${ruleLink(q)}`;
      score(lesson, step, q.id, false);
      $("next").hidden = false;
    }
  };
  $("next").onclick = () => advance(lesson);
};

// ---------- Lesetext zuerst in Ruhe lesen (ohne Wertung, ohne Zeit) ----------
// { kind: "lesen", text: "<id>" } – der Text steht danach bei allen Fragen oben (aufklappbar).
STEPS.lesen = (lesson, step) => {
  lesson.textOpen = true;
  const token = lessonRender(lesson, `
    ${taskHead(step.t.task || "Lies den Text genau. Lass dir Zeit!")}
    <p class="hint">Der Text bleibt bei den Fragen oben stehen. Du kannst ihn zuklappen und wieder aufklappen.</p>
    <button class="go-btn" id="next">✓ Gelesen</button>`);
  app.querySelector(".lesetext")?.classList.add("lt-full");
  wireVoice(token, () => sayDe(step.t.task || "Lies den Text genau."), "lesen");
  $("next").onclick = () => advance(lesson);
};

// ---------- Übung: Worttabelle mit Lücken (z. B. Grundform – ich – er, Steigerung) ----------
// { kind: "wtab", head: ["Grundform", "ich", "er/sie/es"], rows: [["treten", "?trete", "?tritt"]] }
// "?" = Lücke zum Eintippen, "?a|b" = beide Schreibweisen gelten (die erste wird gezeigt).
// Erst „Prüfen“: rote Felder verbessern, beim zweiten Prüfen stehen die Lösungen gelb da. Zählt als eine Aufgabe.
const wtabSol = (c) => String(c).slice(1).split("|");
STEPS.wtab = (lesson, step) => {
  const q = step.q;
  let round = 0;
  let warned = false;
  const gaps = [];
  const cell = (c) => {
    if (!String(c).startsWith("?")) return `<td>${esc(c)}</td>`;
    const k = gaps.push(wtabSol(c)) - 1;
    return `<td><input class="input wt-in" data-k="${k}" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"></td>`;
  };
  const token = lessonRender(lesson, `
    ${taskHead(q.task || "Fülle die Tabelle aus.")}
    ${q.prompt && q.showPrompt ? promptCard(q.prompt) : ""}
    <div class="wt-wrap"><table class="wtab">
      ${q.head ? `<thead><tr>${q.head.map((h) => `<th>${esc(h)}</th>`).join("")}</tr></thead>` : ""}
      <tbody>${q.rows.map((r) => `<tr>${r.map(cell).join("")}</tr>`).join("")}</tbody>
    </table></div>
    <div class="feedback" id="fb"></div>
    <button class="go-btn" id="check">Prüfen ✓</button>
    <button class="go-btn" id="next" hidden>Weiter ➜</button>`);
  wireVoice(token, () => sayDe(q.task || "Fülle die Tabelle aus."), q.task || "wtab");
  const ins = [...app.querySelectorAll(".wt-in")];
  ins.forEach((el, i) => el.addEventListener("keydown", (e) => {
    if (e.key !== "Enter") return;
    const nx = ins.slice(i + 1).find((x) => !x.disabled);
    nx ? nx.focus() : $("check").click();
  }));
  setTimeout(() => alive(token) && ins[0]?.focus(), 300);
  const ok = (el) => gaps[+el.dataset.k].some((a) => norm(a) === norm(el.value));
  $("check").onclick = async () => {
    const open = ins.filter((el) => !el.disabled);
    const empty = open.filter((el) => !norm(el.value)).length;
    if (empty && !warned) {
      warned = true;
      $("fb").innerHTML = `<span class="try">${empty === 1 ? "Ein Feld ist" : `${empty} Felder sind`} noch leer. Drück nochmal auf Prüfen, wenn du trotzdem prüfen willst.</span>`;
      return;
    }
    const bad = open.filter((el) => !ok(el));
    const typed = ins.map((el) => el.value || "_").join(", ");
    if (lesson.exam) {
      ins.forEach((el) => (el.disabled = true));
      $("check").hidden = true;
      return examAnswer(lesson, step, q.id, !bad.length, typed, token);
    }
    open.forEach((el) => {
      el.classList.remove("wrong");
      if (ok(el)) {
        el.disabled = true;
        el.classList.add("right");
      } else el.classList.add("wrong");
    });
    if (round === 0) {
      if (bad.length) miss(lesson, step, q.id, typed);
      score(lesson, step, q.id, !bad.length);
    }
    if (!bad.length) {
      chime("win");
      $("check").hidden = true;
      $("fb").innerHTML = `<span class="ok">${round === 0 ? pick(PRAISE) + " Alles richtig!" : "Jetzt stimmt alles. Super verbessert!"}</span>${q.explain ? `<p class="explain">${esc(q.explain)}</p>` : ""}`;
      if (q.explain) return ($("next").hidden = false);
      await wait(1300);
      if (alive(token)) advance(lesson);
      return;
    }
    if (round === 0) {
      round = 1;
      chime("bad");
      bad[0].focus();
      $("fb").innerHTML = `<span class="try">${bad.length === 1 ? "Ein Feld stimmt" : `${bad.length} Felder stimmen`} noch nicht. Verbessere die roten und drück nochmal auf Prüfen.</span>${ruleLink(q)}`;
      $("check").textContent = "Nochmal prüfen ✓";
      return;
    }
    bad.forEach((el) => {
      el.value = gaps[+el.dataset.k][0];
      el.disabled = true;
      el.classList.remove("wrong");
      el.classList.add("shown");
    });
    $("check").hidden = true;
    $("fb").innerHTML = `<span class="try">Schau dir die gelben Wörter an, so ist es richtig.</span>${q.explain ? `<p class="explain">${esc(q.explain)}</p>` : ""}${ruleLink(q)}`;
    $("next").hidden = false;
  };
  $("next").onclick = () => advance(lesson);
};

// ---------- Blindenschrift (Braille) schreiben oder lesen (HSU Kl. 3, Schulheft 18.12.) ----------
// { kind: "braille", word: "AUGE", mode: "write" | "read", help: true }
// write: Unter jedem Buchstaben sechs Punkte, das Kind tippt die richtigen an (wie „Kreise ausmalen“ im Arbeitsblatt).
// read: Die Punkte stehen da, das Kind schreibt das Wort. help: Blindenalphabet aufklappbar als Hilfe.
const brDots = (ch) => BRAILLE[ch] || BRAILLE[ch.toUpperCase()] || "";
const brCell = (ch, k, tap) => `<div class="br-cell" data-k="${k}">${[1, 2, 3, 4, 5, 6].map((d) =>
  tap ? `<button type="button" class="br-dot" data-d="${d}" aria-label="Punkt ${d}"></button>` : `<span class="br-dot ${brDots(ch).includes(d) ? "on" : ""}"></span>`).join("")}</div>`;
const brAlphabet = () => `<details class="br-help"><summary>✋ Blindenalphabet als Hilfe</summary><div class="br-abc">${Object.keys(BRAILLE).map((c) =>
  `<div class="br-abc-i">${brCell(c, -1, false)}<b>${c}</b></div>`).join("")}</div></details>`;
STEPS.braille = (lesson, step) => {
  const q = step.q;
  const write = q.mode !== "read";
  const chars = [...q.word].filter((c) => c !== " ").map((c) => (BRAILLE[c] ? c : c.toUpperCase()));
  let round = 0;
  const task = q.task || (write ? `Schreibe „${q.word}“ in Blindenschrift. Tippe die richtigen Punkte an.` : "Welches Wort steht hier in Blindenschrift?");
  const token = lessonRender(lesson, `
    ${taskHead(task)}
    <div class="br-word">${chars.map((c, k) => `<div class="br-col">${write ? `<b class="br-let">${c}</b>` : ""}${brCell(c, k, write)}</div>`).join("")}</div>
    ${write ? "" : `<input class="input" id="brIn" autocomplete="off" autocapitalize="characters" autocorrect="off" spellcheck="false" placeholder="Antwort">`}
    ${q.help === false ? "" : brAlphabet()}
    <div class="feedback" id="fb"></div>
    <button class="go-btn" id="check">Prüfen ✓</button>
    <button class="go-btn" id="next" hidden>Weiter ➜</button>`);
  wireVoice(token, () => sayDe(task), task);
  const cells = [...app.querySelectorAll(".br-word .br-cell")];
  if (write) app.querySelectorAll(".br-word .br-dot").forEach((b) => (b.onclick = () => !b.closest(".br-cell").classList.contains("done") && b.classList.toggle("on")));
  const got = (cell) => [...cell.querySelectorAll(".br-dot.on")].map((b) => b.dataset.d).join("");
  const okCell = (cell) => got(cell) === brDots(chars[+cell.dataset.k]);
  const typed = () => norm($("brIn").value).replace(/\s+/g, "").toUpperCase();
  const okRead = () => typed() === norm(q.word).replace(/\s+/g, "").toUpperCase();
  $("check").onclick = async () => {
    const bad = write ? cells.filter((c) => !okCell(c)) : (okRead() ? [] : [1]);
    const picked = write ? cells.map(got).join(" ") : $("brIn").value;
    if (lesson.exam) {
      $("check").hidden = true;
      return examAnswer(lesson, step, q.id, !bad.length, picked, token);
    }
    if (round === 0) {
      if (bad.length) miss(lesson, step, q.id, picked);
      score(lesson, step, q.id, !bad.length);
    }
    if (write) cells.forEach((c) => { c.classList.toggle("wrong", !okCell(c)); if (okCell(c)) c.classList.add("done", "right"); });
    if (!bad.length) {
      chime("win");
      $("check").hidden = true;
      $("fb").innerHTML = `<span class="ok">${round === 0 ? pick(PRAISE) + " Alles richtig!" : "Jetzt stimmt alles. Super verbessert!"}</span>${q.explain ? `<p class="explain">${esc(q.explain)}</p>` : ""}`;
      if (q.explain) return ($("next").hidden = false);
      await wait(1300);
      if (alive(token)) advance(lesson);
      return;
    }
    if (round === 0) {
      round = 1;
      chime("bad");
      $("fb").innerHTML = `<span class="try">${write ? (bad.length === 1 ? "Ein Buchstabe stimmt" : `${bad.length} Buchstaben stimmen`) + " noch nicht. Schau im Blindenalphabet nach und verbessere die roten." : "Das stimmt noch nicht. Schau im Blindenalphabet nach und versuch es nochmal."}</span>`;
      $("check").textContent = "Nochmal prüfen ✓";
      return;
    }
    if (write) cells.filter((c) => !okCell(c)).forEach((c) => {
      c.querySelectorAll(".br-dot").forEach((b) => b.classList.toggle("on", brDots(chars[+c.dataset.k]).includes(b.dataset.d)));
      c.classList.remove("wrong");
      c.classList.add("done", "shown");
    });
    else app.querySelector(".br-word").insertAdjacentHTML("afterend", `<p class="br-sol">${chars.map((c) => `<b>${c}</b>`).join("")}</p>`);
    $("check").hidden = true;
    $("fb").innerHTML = `<span class="try">${write ? "Schau dir die gelben Buchstaben an, so ist es richtig." : `Hier steht „${esc(q.word)}“.`}</span>${q.explain ? `<p class="explain">${esc(q.explain)}</p>` : ""}`;
    $("next").hidden = false;
  };
  $("next").onclick = () => advance(lesson);
};

// ---------- Rätsel: Lösungswort (Kreuzworträtsel, freiwillig, nicht in Tests) ----------
// { kind: "kreuz", rows: [{ clue: "Wer teilte seinen Mantel?", answer: "MARTIN", key: 1 }], solution: "ALL" }
// key = welcher Buchstabe (ab 0) zum Lösungswort gehört. Die Kästchen werden so verschoben, dass die Lösung senkrecht steht.
STEPS.kreuz = (lesson, step) => {
  const q = step.q;
  const maxK = Math.max(...q.rows.map((r) => r.key));
  const width = Math.max(...q.rows.map((r) => maxK - r.key + r.answer.length));
  let round = 0;
  const token = lessonRender(lesson, `
    ${taskHead(q.task || "Löse das Rätsel! Die gelben Kästchen ergeben das Lösungswort.")}
    <div class="kz-grid" style="--w:${width}">${q.rows.map((r, i) => `<div class="kz-line"><span class="kz-n">${i + 1}</span>${"<i></i>".repeat(maxK - r.key)}${[...r.answer].map((_, j) => `<b class="kz-box ${j === r.key ? "key" : ""}" data-r="${i}" data-j="${j}"></b>`).join("")}${"<i></i>".repeat(width - (maxK - r.key) - r.answer.length)}</div>`).join("")}</div>
    <div class="kz-sol"><small>Lösungswort:</small> ${q.rows.map((_, i) => `<b class="kz-box key" data-s="${i}"></b>`).join("")}</div>
    <ol class="kz-clues">${q.rows.map((r, i) => `<li><span>${esc(r.clue)}</span><input class="input kz-in" data-r="${i}" maxlength="${r.answer.length + 2}" autocomplete="off" autocapitalize="characters" autocorrect="off" spellcheck="false" placeholder="${r.answer.length} Buchstaben"></li>`).join("")}</ol>
    <div class="feedback" id="fb"></div>
    <button class="go-btn" id="check">Prüfen ✓</button>
    <button class="go-btn" id="next" hidden>Weiter ➜</button>`);
  wireVoice(token, () => sayDe(q.task || "Löse das Rätsel!"), "kreuz");
  const up = (v) => norm(v).toUpperCase().replace(/ß/g, "ẞ");
  const ans = (r) => up(r.answer);
  const ins = [...app.querySelectorAll(".kz-in")];
  const fill = (el) => {
    const i = +el.dataset.r;
    const v = [...up(el.value).replace(/\s/g, "")];
    app.querySelectorAll(`.kz-box[data-r="${i}"]`).forEach((b) => (b.textContent = v[+b.dataset.j] || ""));
    app.querySelector(`.kz-box[data-s="${i}"]`).textContent = v[q.rows[i].key] || "";
  };
  ins.forEach((el, i) => {
    el.addEventListener("input", () => fill(el));
    el.addEventListener("keydown", (e) => e.key === "Enter" && (ins.slice(i + 1).find((x) => !x.disabled) || $("check")).focus());
  });
  $("check").onclick = async () => {
    const open = ins.filter((el) => !el.disabled);
    const bad = open.filter((el) => up(el.value).replace(/\s/g, "") !== ans(q.rows[+el.dataset.r]));
    open.forEach((el) => {
      const good = !bad.includes(el);
      el.classList.toggle("wrong", !good);
      if (good) {
        el.disabled = true;
        el.classList.add("right");
      }
    });
    if (round === 0) score(lesson, step, q.id, !bad.length);
    if (!bad.length) {
      chime("win");
      $("check").hidden = true;
      $("fb").innerHTML = `<span class="ok">${pick(PRAISE)} Das Lösungswort ist <b>${esc(q.solution)}</b>!</span>`;
      $("next").hidden = false;
      return;
    }
    if (round === 0) {
      round = 1;
      chime("bad");
      $("fb").innerHTML = `<span class="try">${bad.length === 1 ? "Ein Wort stimmt" : `${bad.length} Wörter stimmen`} noch nicht. Schau nochmal in den Text!</span>`;
      $("check").textContent = "Nochmal prüfen ✓";
      return;
    }
    bad.forEach((el) => {
      el.value = q.rows[+el.dataset.r].answer;
      fill(el);
      el.disabled = true;
      el.classList.remove("wrong");
      el.classList.add("shown");
    });
    $("check").hidden = true;
    $("fb").innerHTML = `<span class="try">Die gelben Wörter sind die Lösung. Das Lösungswort ist <b>${esc(q.solution)}</b>.</span>`;
    $("next").hidden = false;
  };
  $("next").onclick = () => advance(lesson);
};

// ---------- Übung: Blitzlesen (Wort kurz zeigen, dann aus ähnlichen Wörtern auswählen) ----------
// Aufgabe: { kind: "flash", word: "Haus", ms: 900, options: ["Haus", "Maus", "Hals"], answer: "Haus" }
STEPS.flash = (lesson, step) => {
  const q = step.q;
  let first = true;
  let locked = false;
  let shows = 0;
  const opts = shuffle(q.options);
  const token = lessonRender(lesson, `
    ${taskHead(q.task || "Blitzlesen: Was stand da?")}
    <div class="prompt-card flash-card" id="fc"><button class="go-btn flash-go" id="go">👀 Los!</button></div>
    <div class="choices text-choices ${opts.some((o) => o.length > 14) ? "flash-long" : ""}" id="opts" hidden>${opts.map((o) => `<button class="choice" data-v="${esc(o)}"><span class="word">${esc(o)}</span></button>`).join("")}</div>
    <div class="feedback" id="fb"></div>
    <button class="go-btn" id="again" hidden>👀 Nochmal zeigen</button>
    <button class="go-btn" id="next" hidden>Weiter ➜</button>`);
  wireVoice(token, () => sayDe(q.task || "Blitzlesen: Was stand da?"), q.task || "flash");
  const flash = async () => {
    shows++;
    $("again").hidden = true;
    $("opts").hidden = true;
    $("fc").innerHTML = `<span class="prompt-text flash-word">${esc(q.word)}</span>`;
    // Ohne Zeit (stay): Das Wort bleibt stehen, bis das Kind „Gelesen“ tippt (Wunsch Christin: nichts auf Zeit)
    if (q.stay) {
      $("fc").insertAdjacentHTML("beforeend", `<button class="go-btn flash-go" id="read">✓ Gelesen</button>`);
      await new Promise((res) => ($("read").onclick = res));
    } else await wait(q.ms || 1000);
    if (!alive(token)) return;
    $("fc").innerHTML = `<span class="flash-gone">⚡</span>`;
    $("opts").hidden = false;
    if (!lesson.exam && shows < 2) $("again").hidden = false;
  };
  $("go").onclick = flash;
  $("again").onclick = () => {
    first = false;
    flash();
  };
  on("#opts .choice", "click", async (e) => {
    if (locked) return;
    const el = e.currentTarget;
    if (lesson.exam) {
      locked = true;
      el.classList.add("sel");
      return examAnswer(lesson, step, q.id, el.dataset.v === q.answer, el.dataset.v, token);
    }
    if (el.dataset.v === q.answer) {
      locked = true;
      el.classList.add("right");
      $("again").hidden = true;
      chime("good");
      score(lesson, step, q.id, first);
      $("fc").innerHTML = `<span class="prompt-text flash-word">${esc(q.word)}</span>`;
      $("fb").innerHTML = `<span class="ok">${first ? pick(PRAISE) : "Genau."}</span>`;
      await wait(900);
      if (alive(token)) advance(lesson);
    } else {
      first = false;
      el.classList.add("wrong");
      el.disabled = true;
      miss(lesson, step, q.id, el.dataset.v);
      $("fb").innerHTML = `<span class="try">Nicht ganz. Schau genau auf die Buchstaben!</span>`;
    }
  });
  $("next").onclick = () => advance(lesson);
};

// ---------- Übung: Silben trennen ----------
STEPS.syllables = (lesson, step) => {
  const q = step.q;
  const letters = [...q.word];
  const cuts = new Set();
  const token = lessonRender(lesson, `
    ${taskHead("Wo trennst du das Wort?")}
    <p class="hint">Tipp zwischen die Buchstaben. Geht es nicht zu trennen? Dann gleich auf „Fertig“.</p>
    <div class="syl-wrap"><div class="syl" id="syl">${letters.map((ch, i) => `<span class="let">${esc(ch)}</span>${i < letters.length - 1 ? `<button class="gap" data-i="${i}" aria-label="Hier trennen"></button>` : ""}`).join("")}</div></div>
    
    <div class="feedback" id="fb"></div>
    <button class="go-btn" id="check">Fertig ✓</button>
    <button class="go-btn" id="next" hidden>Weiter ➜</button>`);
  wireVoice(token, () => sayDe("Wo trennst du das Wort " + q.word + "?"), "syllables");
  on(".gap", "click", (e) => {
    const i = +e.currentTarget.dataset.i;
    if (cuts.has(i)) cuts.delete(i);
    else cuts.add(i);
    e.currentTarget.classList.toggle("cut", cuts.has(i));
    chime("pop");
  });
  $("check").onclick = async () => {
    const built = letters.map((ch, i) => ch + (cuts.has(i) ? "-" : "")).join("");
    app.querySelectorAll(".gap").forEach((b) => (b.disabled = true));
    $("check").hidden = true;
    if (lesson.exam) return examAnswer(lesson, step, q.id, built === q.answer, built, token);
    if (built === q.answer) {
      chime("good");
      $("syl").classList.add("right");
      $("fb").innerHTML = `<span class="ok">${pick(PRAISE)}</span>`;
      score(lesson, step, q.id, true);
      await wait(900);
      if (alive(token)) advance(lesson);
    } else {
      miss(lesson, step, q.id, built);
      $("fb").innerHTML = `<span class="try">Richtig ist:</span> <span class="solution">${esc(q.answer.includes("-") ? q.answer : q.answer + " (nicht trennbar)")}</span>${ruleLink(q)}`;
      score(lesson, step, q.id, false);
      $("next").hidden = false;
    }
  };
  $("next").onclick = () => advance(lesson);
};

// ---------- Übung: Paare finden ----------
STEPS.pairs = (lesson, step) => {
  const t = step.t;
  const wrong = new Set();
  let sel = null;
  let found = 0;
  const left = shuffle(t.pairs);
  const right = shuffle(t.pairs);
  const token = lessonRender(lesson, `
    ${taskHead(t.task || "Was gehört zusammen?")}
    <p class="hint">Tipp links ein Wort an und dann rechts das passende.</p>
    <div class="pairs">
      <div class="pcol">${left.map((p) => `<button class="pbtn" data-side="a" data-id="${p.id}">${esc(p.a)}</button>`).join("")}</div>
      <div class="pcol">${right.map((p) => `<button class="pbtn" data-side="b" data-id="${p.id}">${esc(p.b)}</button>`).join("")}</div>
    </div>
    <div class="feedback" id="fb"></div>`);
  wireVoice(token, () => sayDe(t.say || t.task || "Was gehört zusammen?"), t.task || t.say || "pairs");
  on(".pbtn", "click", async (e) => {
    const el = e.currentTarget;
    if (el.classList.contains("done")) return;
    if (!sel || sel.dataset.side === el.dataset.side) {
      if (sel) sel.classList.remove("sel");
      sel = el;
      el.classList.add("sel");
      chime("pop");
      return;
    }
    const a = sel;
    sel = null;
    a.classList.remove("sel");
    const leftBtn = a.dataset.side === "a" ? a : el;
    if (a.dataset.id === el.dataset.id) {
      a.classList.add("done");
      el.classList.add("done");
      chime("good");
      if (++found === t.pairs.length) {
        t.pairs.forEach((p) => score(lesson, step, p.id, !wrong.has(p.id)));
        $("fb").innerHTML = `<span class="ok">${pick(PRAISE)}</span>`;
        chime("win");
        await wait(1000);
        if (alive(token)) advance(lesson);
      }
    } else {
      wrong.add(leftBtn.dataset.id);
      miss(lesson, step, leftBtn.dataset.id, (a === leftBtn ? el : a).textContent);
      [a, el].forEach((b) => {
        b.classList.add("wrong");
        setTimeout(() => b.classList.remove("wrong"), 500);
      });
    }
  });
};

// ---------- Übung: Schriftlich rechnen (Plus mit Übertrag, Minus mit Entbündeln wie in Bayern) ----------
// Aufgabe: { kind: "column", nums: [574, 166], op: "+" }  oder  op: "-" (zwei Zahlen)
// Das Kind rechnet Spalte für Spalte von rechts (Einer) nach links und tippt jede Ziffer ein.
// Plus: nach jeder Spalte den Übertrag eintragen (oder „kein Übertrag“).
// Minus: reicht die obere Ziffer nicht, zuerst „Entbündeln“ (1 aus der Nachbarstelle holen).
const PLACE_NAMES = ["E", "Z", "H", "T"];
function columnPlan(q) {
  const add = q.op === "+";
  const res = add ? q.nums.reduce((a, b) => a + b, 0) : q.nums[0] - q.nums[1];
  const n = Math.max(...q.nums.map((x) => String(x).length), String(res).length);
  const dig = (x) => String(x).padStart(n, " ").split("").reverse().map((c) => (c === " " ? null : Number(c)));
  return { add, res, n, rows: q.nums.map(dig), resDigits: dig(res) };
}

STEPS.column = (lesson, step) => {
  const q = step.q;
  const P = columnPlan(q);
  const n = P.n;
  const top = P.rows[0].map((d) => d ?? 0); // Minus: wird beim Entbündeln verändert
  const note = Array(n).fill(""); // Minus: neue Zahl über der Stelle
  const crossed = Array(n).fill(false);
  const result = Array(n).fill("");
  const carry = Array(n).fill("");
  const bad = Array(n).fill(false);
  let first = true;
  let tries = 0;
  // Ablauf: Liste von Feldern, die nacheinander dran sind
  const seq = [];
  for (let i = 0; i < n; i++) {
    if (P.add || P.resDigits[i] !== null || i === 0) seq.push({ t: "res", i });
    if (P.add && i < n - 1) seq.push({ t: "carry", i: i + 1 });
  }
  // Plus: Ergebnis der Spalte mit Übertrag
  const colSum = (i) => P.rows.reduce((s, r) => s + (r[i] || 0), 0) + (i > 0 ? Number(carryNeed(i)) : 0);
  const carryNeed = (i) => Math.floor((P.rows.reduce((s, r) => s + (r[i - 1] || 0), 0) + (i > 1 ? Number(carryNeed(i - 1)) : 0)) / 10);
  const bottom = (i) => P.rows[1]?.[i] || 0;
  const needBorrow = (i) => !P.add && top[i] < bottom(i);
  let pos = 0;

  function borrow(i) {
    // nächste Stelle links, die etwas hergeben kann (über Nullen hinweg)
    let j = i + 1;
    while (j < n && top[j] === 0) j++;
    if (j >= n) return;
    for (let k = j; k > i; k--) {
      top[k] -= 1;
      crossed[k] = true;
      note[k] = String(top[k]);
      top[k - 1] += 10;
    }
    crossed[i] = true;
    note[i] = String(top[i]);
  }

  const cellHtml = (cls, text, attrs = "") => `<span class="cc ${cls}" ${attrs}>${esc(text)}</span>`;
  function gridHtml() {
    const cur = seq[pos];
    const cols = `repeat(${n + 1}, var(--cw))`;
    let h = `<div class="cgrid" style="grid-template-columns:${cols}">`;
    h += cellHtml("op", "");
    for (let i = n - 1; i >= 0; i--) h += cellHtml(`head p${PLACE_NAMES[i]}`, PLACE_NAMES[i]);
    if (!P.add) {
      h += cellHtml("op", "");
      for (let i = n - 1; i >= 0; i--) h += cellHtml("note", note[i]);
    }
    P.rows.forEach((r, ri) => {
      h += cellHtml("op", ri === P.rows.length - 1 ? (P.add ? "+" : "−") : "");
      for (let i = n - 1; i >= 0; i--) h += cellHtml(`num ${ri === 0 && crossed[i] ? "crossed" : ""}`, r[i] ?? "");
    });
    if (P.add) {
      h += cellHtml("op", "");
      for (let i = n - 1; i >= 0; i--) h += cellHtml(`carry ${cur && cur.t === "carry" && cur.i === i ? "active" : ""} ${i === 0 ? "none" : ""}`, carry[i]);
    }
    h += `<span class="cline" style="grid-column:1 / span ${n + 1}"></span>`;
    h += cellHtml("op", "");
    for (let i = n - 1; i >= 0; i--) h += cellHtml(`res ${cur && cur.t === "res" && cur.i === i ? "active" : ""} ${bad[i] ? "shown" : ""}`, result[i]);
    return h + "</div>";
  }

  const token = lessonRender(lesson, `
    ${taskHead(q.task || (P.add ? "Rechne schriftlich. Fang bei den Einern an!" : "Rechne schriftlich. Fang bei den Einern an!"))}
    <div class="prompt-card column-card"><div id="cg">${gridHtml()}</div></div>
    <div class="keypad" id="kp">
      ${[1, 2, 3, 4, 5, 6, 7, 8, 9, 0].map((d) => `<button class="key" data-d="${d}">${d}</button>`).join("")}
      <button class="key wide" id="special"></button>
    </div>
    <div class="feedback" id="fb"></div>
    <button class="go-btn" id="next" hidden>Weiter ➜</button>`);
  wireVoice(token, () => sayDe(q.task || "Rechne schriftlich. Fang bei den Einern an!"), "column");

  function redraw() {
    $("cg").innerHTML = gridHtml();
    const cur = seq[pos];
    const sp = $("special");
    if (!cur) {
      $("kp").hidden = true;
      return;
    }
    sp.hidden = false;
    if (cur.t === "carry") sp.textContent = "Kein Übertrag ➜";
    else if (!P.add) sp.textContent = "Entbündeln";
    else sp.hidden = true;
  }

  const expected = (cur) => (cur.t === "carry" ? carryNeed(cur.i) : P.add ? colSum(cur.i) % 10 : top[cur.i] - bottom(cur.i));

  async function finish() {
    redraw();
    if (lesson.exam) return examAnswer(lesson, step, q.id, first, result.slice().reverse().join(""), token);
    chime("good");
    $("fb").innerHTML = `<span class="ok">${pick(PRAISE)}</span>`;
    score(lesson, step, q.id, first);
    await wait(1100);
    if (alive(token)) advance(lesson);
  }

  function put(cur, v) {
    if (cur.t === "carry") carry[cur.i] = v === 0 ? "" : String(v);
    else result[cur.i] = String(v);
    tries = 0;
    pos++;
    if (pos >= seq.length) return finish();
    redraw();
  }

  function wrong(msg, picked) {
    first = false;
    if (lesson.exam) return;
    miss(lesson, step, q.id, picked);
    $("fb").innerHTML = `<span class="try">${esc(msg)}</span>`;
    const a = app.querySelector(".cc.active");
    if (a) {
      a.classList.add("wrong");
      setTimeout(() => a.classList.remove("wrong"), 500);
    }
  }

  function press(v) {
    const cur = seq[pos];
    if (!cur) return;
    // Minus: obere Ziffer reicht nicht, aber nicht entbündelt
    if (!P.add && cur.t === "res" && needBorrow(cur.i)) {
      if (lesson.exam) {
        first = false;
        borrow(cur.i);
        return press(v);
      }
      return wrong(`${top[cur.i]} − ${bottom(cur.i)} geht nicht. Entbündle zuerst!`, String(v));
    }
    const exp = expected(cur);
    if (v === exp) {
      chime("pop");
      $("fb").innerHTML = "";
      return put(cur, v);
    }
    if (lesson.exam) {
      first = false;
      return put(cur, v);
    }
    tries++;
    if (tries >= 2) {
      wrong("", String(v));
      bad[cur.i] = cur.t === "res";
      const hint = cur.t === "carry" ? (exp ? "Hier gibt es einen Übertrag: 1." : "Hier gibt es keinen Übertrag.") : `Richtig ist ${exp}.`;
      $("fb").innerHTML = `<span class="try">${hint}</span>`;
      return put(cur, exp);
    }
    wrong(cur.t === "carry" ? "Schau nochmal: Waren es 10 oder mehr?" : "Nicht ganz. Rechne die Spalte nochmal!", String(v));
  }

  on("#kp .key[data-d]", "click", (e) => press(Number(e.currentTarget.dataset.d)));
  $("special").onclick = () => {
    const cur = seq[pos];
    if (!cur) return;
    if (cur.t === "carry") return press(0);
    if (needBorrow(cur.i)) {
      borrow(cur.i);
      chime("pop");
      $("fb").innerHTML = `<span class="ok">Entbündelt! Jetzt ${top[cur.i]} − ${bottom(cur.i)}.</span>`;
      if (lesson.exam) $("fb").innerHTML = "";
      return redraw();
    }
    wrong(`Das geht ohne Entbündeln: ${top[cur.i]} − ${bottom(cur.i)}.`, "Entbündeln");
  };
  $("next").onclick = () => advance(lesson);
  redraw();
};

// ---------- Rechenrätsel: Rechengitter und Zahlenschlange ----------
// Das Kind tippt ein leeres Kästchen an und trägt die Zahl mit der Zifferntastatur ein.
// Erst „Prüfen“ zeigt, was stimmt (grün) und was nicht (rot). Rote Kästchen darf es einmal verbessern,
// danach stehen die richtigen Zahlen gelb da. Gewertet wird jedes Kästchen beim ersten Prüfen.
// Falsche Rechnungen kommen einzeln in die Lernkartei (ID "rr:7·?=56") und am Ende der Lektion nochmal.
const PUZZLE_KINDS = ["gitter", "schlange", "suchsel", "kreuz"];
const opShow = (o) => (o === "-" ? "−" : o);
const calc = (o, a, b) => ({ "+": a + b, "-": a - b, "·": a * b, ":": a / b })[o];

// Zusatz für Schulformate: single = die ganze Aufgabe zählt einmal (wie eine Einzelfrage, auch in Tests/Proben),
// precheck(cells) = Hinweis vor dem Werten (z. B. „Rest zu groß“), onChange(cells) = nach jeder Eingabe,
// Kästchen mit ops = true bekommen Rechenzeichen statt Ziffern.
const eqVal = (c) => c.val !== "" && (typeof c.sol === "number" ? Number(c.val) === c.sol : c.val === String(c.sol));
function puzzleBoard(lesson, step, { board, cells, task, cardFor, follow, single, precheck, onChange }) {
  const q = step.q;
  let active = cells.find((c) => !c.done)?.k ?? null;
  let round = 0;
  let warnedEmpty = false;
  let first = true;
  const hasOps = cells.some((c) => c.ops);
  const token = lessonRender(lesson, `
    ${taskHead(task)}
    <div class="puzzle-area ${single ? "pz-school" : ""}">
      <div class="puzzle-wrap"><div class="puzzle-card" id="pz" data-id="${esc(q.id)}">${board}</div></div>
      <div class="puzzle-dock">
        <div class="feedback" id="fb"></div>
        <div class="keypad pz-keys" id="kp">
          ${[1, 2, 3, 4, 5, 6, 7, 8, 9, 0].map((d) => `<button class="key" data-d="${d}">${d}</button>`).join("")}
          <button class="key back" id="del" aria-label="Löschen">⌫</button>
          ${hasOps ? ["+", "−", "·", ":"].map((o) => `<button class="key op" data-o="${o}">${o}</button>`).join("") : ""}
        </div>
        <button class="go-btn" id="check">Prüfen ✓</button>
        <button class="go-btn" id="next" hidden>Weiter ➜</button>
      </div>
    </div>`);
  wireVoice(token, () => sayDe(task), q.id.replace(/\d+$/, ""));
  const el = (k) => app.querySelector(`.pz-in[data-k="${k}"]`);
  const paint = () => {
    app.querySelectorAll(".pz-in").forEach((b) => b.classList.toggle("active", Number(b.dataset.k) === active));
    $("kp").classList.toggle("off", active === null);
    const opMode = !!cells[active]?.ops;
    app.querySelectorAll("#kp .key[data-d]").forEach((b) => (b.hidden = opMode));
    app.querySelectorAll("#kp .key[data-o]").forEach((b) => (b.hidden = !opMode));
  };
  const setVal = (c, v) => {
    c.val = v;
    el(c.k).querySelector("span").textContent = v;
    if (onChange) onChange(cells);
  };
  on("#kp .key[data-o]", "click", (e) => {
    const c = cells[active];
    if (!c || c.locked || !c.ops) return;
    setVal(c, e.currentTarget.dataset.o);
    el(c.k).classList.remove("wrong");
  });
  on(".pz-in", "click", (e) => {
    const c = cells[Number(e.currentTarget.dataset.k)];
    if (c.locked) return;
    active = c.k;
    chime("pop");
    paint();
  });
  on("#kp .key[data-d]", "click", (e) => {
    const c = cells[active];
    if (!c || c.locked) return;
    if (c.ops || c.val.length >= 4) return;
    setVal(c, (c.val === "0" ? "" : c.val) + e.currentTarget.dataset.d);
    el(c.k).classList.remove("wrong", "follow");
    warnedEmpty = false;
  });
  $("del").onclick = () => {
    const c = cells[active];
    if (c && !c.locked) setVal(c, c.val.slice(0, -1));
  };
  $("check").onclick = async () => {
    if (precheck && !lesson.exam) {
      const hint = precheck(cells);
      if (hint) {
        first = false;
        chime("bad");
        $("fb").innerHTML = `<span class="try">${esc(hint)}</span>`;
        return;
      }
    }
    const open = cells.filter((c) => !c.locked);
    const empty = open.filter((c) => !c.val).length;
    if (empty && !warnedEmpty) {
      warnedEmpty = true;
      $("fb").innerHTML = `<span class="try">${empty === 1 ? "Ein Kästchen ist" : `${empty} Kästchen sind`} noch leer. Drück nochmal auf Prüfen, wenn du trotzdem prüfen willst.</span>`;
      return;
    }
    const oks = new Map(open.map((c) => [c.k, eqVal(c)]));
    if (single && lesson.exam) {
      open.forEach((c) => (c.locked = true));
      $("check").hidden = true;
      $("kp").hidden = true;
      return examAnswer(lesson, step, q.id, open.every((c) => oks.get(c.k)), open.map((c) => c.val || "_").join(" "), token);
    }
    open.forEach((c) => {
      const b = el(c.k);
      b.classList.remove("active", "wrong", "follow");
      if (oks.get(c.k)) {
        c.locked = true;
        b.classList.add("right");
      } else b.classList.add(round === 0 && follow && follow(c) ? "follow" : "wrong");
    });
    const bad = open.filter((c) => !oks.get(c.k));
    if (round === 0 && single) {
      if (bad.length) miss(lesson, step, q.id, open.map((c) => c.val || "_").join(" "));
      score(lesson, step, q.id, first && !bad.length);
    } else if (round === 0) {
      // Wertung: jedes Kästchen zählt
      lesson.total += open.length;
      lesson.right += open.length - bad.length;
      if (bad.length) {
        miss(lesson, step, q.id, `${bad.length} von ${open.length} falsch`);
        // die falschen Rechnungen einzeln merken (höchstens 4 pro Rätsel), Folgefehler nicht doppelt
        const ids = [...new Set(bad.filter((c) => !(follow && follow(c))).map(cardFor).filter(Boolean))].slice(0, 4);
        for (const id of ids) {
          const it = item(id);
          if (!it) continue;
          store.grade(current.profile, id, false);
          if (!lesson.missed.includes(id)) lesson.missed.push(id);
          if (!lesson.isTest) lesson.steps.push({ ...singleStep(it.q), unit: lesson.u.id, retry: true });
        }
        store.save();
      }
    }
    if (!bad.length) {
      chime("win");
      active = null;
      paint();
      $("fb").innerHTML = `<span class="ok">${round === 0 ? pick(PRAISE) + " Alles richtig!" : "Jetzt stimmt alles. Super verbessert!"}</span>`;
      $("check").hidden = true;
      $("kp").hidden = true;
      await wait(1400);
      if (alive(token)) advance(lesson);
      return;
    }
    if (round === 0) {
      round = 1;
      chime("bad");
      active = bad[0].k;
      paint();
      const hasFollow = follow && bad.some((c) => follow(c));
      $("fb").innerHTML = `<span class="try">${bad.length === 1 ? "Ein Kästchen stimmt" : `${bad.length} Kästchen stimmen`} noch nicht. Verbessere die roten und drück nochmal auf Prüfen.${hasFollow ? "<br>Orange: richtig gerechnet, aber die Zahl davor war falsch." : ""}</span>`;
      $("check").textContent = "Nochmal prüfen ✓";
      return;
    }
    // zweites Prüfen: richtige Zahlen gelb zeigen
    bad.forEach((c) => {
      c.locked = true;
      setVal(c, String(c.sol));
      el(c.k).classList.remove("wrong", "follow");
      el(c.k).classList.add("shown");
    });
    active = null;
    paint();
    $("kp").hidden = true;
    $("check").hidden = true;
    $("fb").innerHTML = `<span class="try">Schau dir die gelben Zahlen an, so ist es richtig.</span>`;
    $("next").hidden = false;
  };
  $("next").onclick = () => advance(lesson);
  paint();
}

// Rechengitter: grid = Zeilen aus "" (leer), Rechenzeichen, "=", Zahl (vorgegeben) oder "?Zahl" (zu finden).
// Rechnungen sind zusammenhängende Felder einer Zeile oder Spalte: Zahl Zeichen Zahl = Zahl.
// ---------- Übung: Suchsel (ohne Zeit, Wunsch Christin: kein Zeitdruck) ----------
// Aufgabe: { kind: "suchsel", grid: ["ABC…", …], words: [{ w: "LUDWIG", show: "Ludwig", r, c, dr, dc }] }
// Ersten und letzten Buchstaben antippen. Wörter stehen waagerecht (→) oder senkrecht (↓).
STEPS.suchsel = (lesson, step) => {
  const q = step.q;
  const G = q.grid.map((row) => [...row]);
  const found = new Set();
  let start = null;
  const token = lessonRender(lesson, `
    ${taskHead(q.task || "Finde die Wörter!")}
    <div class="ss-words" id="ssw"></div>
    <div class="ss-grid" id="ssg" style="--cols:${G[0].length}">${G.map((row, r) => row.map((ch, c) => `<button class="ss-cell" data-r="${r}" data-c="${c}">${esc(ch)}</button>`).join("")).join("")}</div>
    <div class="feedback" id="fb"></div>
    <button class="go-btn" id="next" hidden>Weiter ➜</button>`);
  wireVoice(token, () => sayDe(q.task || "Finde die Wörter!"), q.task || "suchsel");
  const cell = (r, c) => app.querySelector(`.ss-cell[data-r="${r}"][data-c="${c}"]`);
  const cellsOf = (w) => [...w.w].map((_, i) => [w.r + i * w.dr, w.c + i * w.dc]);
  const drawWords = () => ($("ssw").innerHTML = q.words.map((w, i) => `<span class="ss-word ${found.has(i) ? "done" : ""}">${found.has(i) ? "✓ " : ""}${esc(w.show)}</span>`).join(""));
  drawWords();
  on(".ss-cell", "click", async (e) => {
    const r = +e.currentTarget.dataset.r, c = +e.currentTarget.dataset.c;
    if (!start) {
      start = [r, c];
      e.currentTarget.classList.add("start");
      chime("pop");
      return;
    }
    const [r0, c0] = start;
    cell(r0, c0)?.classList.remove("start");
    start = null;
    if (r0 === r && c0 === c) return;
    const k = q.words.findIndex((w, i) => {
      if (found.has(i)) return false;
      const cs = cellsOf(w), a = cs[0], b = cs[cs.length - 1];
      return (a[0] === r0 && a[1] === c0 && b[0] === r && b[1] === c) || (b[0] === r0 && b[1] === c0 && a[0] === r && a[1] === c);
    });
    if (k < 0) {
      $("fb").innerHTML = `<span class="try">Das ist keins der Wörter. Such weiter!</span>`;
      return;
    }
    found.add(k);
    cellsOf(q.words[k]).forEach(([y, x]) => cell(y, x)?.classList.add("found", "f" + (k % 6)));
    chime("good");
    drawWords();
    $("fb").innerHTML = `<span class="ok">${esc(q.words[k].show)} gefunden!</span>`;
    if (found.size === q.words.length) {
      score(lesson, step, q.id, true);
      $("fb").innerHTML = `<span class="ok">${pick(PRAISE)} Du hast alle Wörter gefunden.</span>`;
      $("next").hidden = false;
    }
  });
  $("next").onclick = () => advance(lesson);
};

STEPS.gitter = (lesson, step) => {
  const q = step.q;
  const g = q.grid;
  const R = g.length;
  const C = g[0].length;
  const cells = [];
  const at = {};
  g.forEach((row, r) => row.forEach((v, c) => {
    if (String(v).startsWith("?")) {
      at[r + "," + c] = cells.length;
      cells.push({ k: cells.length, r, c, sol: Number(v.slice(1)), val: "" });
    }
  }));
  // Rechnungen finden
  const eqs = [];
  const num = (r, c) => /^\??\d+$/.test(String(g[r]?.[c] ?? ""));
  for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) {
    if (!num(r, c)) continue;
    for (const [dr, dc] of [[0, 1], [1, 0]]) {
      if (num(r + dr * 2, c + dc * 2) && g[r + dr * 3]?.[c + dc * 3] === "=" && num(r + dr * 4, c + dc * 4) && !num(r - dr * 2, c - dc * 2)) {
        eqs.push({ op: g[r + dr][c + dc], cells: [0, 2, 4].map((s) => [r + dr * s, c + dc * s]) });
      }
    }
  }
  const valOf = ([r, c]) => Number(String(g[r][c]).replace("?", ""));
  const cardFor = (cell) => {
    const mine = eqs.filter((e) => e.cells.some(([r, c]) => r === cell.r && c === cell.c));
    const e = mine.find((x) => x.cells[2][0] === cell.r && x.cells[2][1] === cell.c) || mine[0];
    if (!e) return null;
    const p = e.cells.map((rc) => (rc[0] === cell.r && rc[1] === cell.c ? "?" : valOf(rc)));
    return `rr:${p[0]}${e.op}${p[1]}=${p[2]}`;
  };
  const wide = (i) => i % 2 === 0;
  const X = (n) => Array.from({ length: n }, (_, i) => (wide(i) ? 1 : 0.62)).reduce((a, b) => a + b, 0);
  const tracks = (n) => Array.from({ length: n }, (_, i) => (wide(i) ? "var(--u)" : "calc(var(--u) * .62)")).join(" ");
  let h = `<div class="pz-grid" style="--x:${X(C).toFixed(2)};--y:${X(R).toFixed(2)};grid-template-columns:${tracks(C)};grid-template-rows:${tracks(R)}">`;
  g.forEach((row, r) => row.forEach((v, c) => {
    if (v === "") return (h += `<span class="pz-empty"></span>`);
    if (String(v).startsWith("?")) return (h += `<button class="pz-cell pz-in" data-k="${at[r + "," + c]}"><span></span></button>`);
    if (/^\d+$/.test(v)) return (h += `<span class="pz-cell pz-given">${v}</span>`);
    return (h += `<span class="pz-cell pz-op">${esc(opShow(v))}</span>`);
  }));
  h += "</div>";
  puzzleBoard(lesson, step, { board: h, cells, task: q.task || "Fülle die leeren Kästchen aus.", cardFor });
};

// Zahlenschlange: nodes = [[Zeile, Spalte, Wert]] (Knoten 0 = Startzahl), edges = [[von, nach, Zeichen, Zahl]]
STEPS.schlange = (lesson, step) => {
  const q = step.q;
  const { w, h: H, nodes, edges } = q;
  const parent = {};
  edges.forEach((e) => (parent[e[1]] = e));
  const cells = [];
  const kOf = {};
  nodes.forEach((n, i) => {
    if (i === 0) return;
    kOf[i] = cells.length;
    cells.push({ k: cells.length, node: i, sol: n[2], val: "" });
  });
  const entered = (i) => (i === 0 ? nodes[0][2] : cells[kOf[i]].val === "" ? null : Number(cells[kOf[i]].val));
  // Folgefehler: richtig gerechnet, aber mit einer falschen Zahl davor
  const follow = (cell) => {
    const [from, , o, n] = parent[cell.node];
    const pv = entered(from);
    return from !== 0 && pv !== null && pv !== nodes[from][2] && cell.val !== "" && calc(o, pv, n) === Number(cell.val);
  };
  const cardFor = (cell) => {
    const [from, , o, n] = parent[cell.node];
    return `rr:${nodes[from][2]}${o}${n}=?`;
  };
  const cols = Array.from({ length: 2 * w - 1 }, (_, i) => (i % 2 ? "calc(var(--u) * .9)" : "var(--u)")).join(" ");
  const rows = Array.from({ length: 2 * H - 1 }, (_, i) => (i % 2 ? "calc(var(--u) * .78)" : "var(--u)")).join(" ");
  let b = `<div class="pz-grid pz-snake" style="--x:${(w + (w - 1) * 0.9).toFixed(2)};--y:${(H + (H - 1) * 0.78).toFixed(2)};grid-template-columns:${cols};grid-template-rows:${rows}">`;
  nodes.forEach(([r, c], i) => {
    const pos = `grid-row:${2 * r + 1};grid-column:${2 * c + 1}`;
    b += i === 0
      ? `<span class="pz-cell pz-given pz-start" style="${pos}">${nodes[0][2]}</span>`
      : `<button class="pz-cell pz-in" data-k="${kOf[i]}" style="${pos}"><span></span></button>`;
  });
  edges.forEach(([a, z, o, n]) => {
    const [r1, c1] = nodes[a];
    const [r2, c2] = nodes[z];
    const dir = r2 > r1 ? "down" : r2 < r1 ? "up" : c2 > c1 ? "right" : "left";
    const arrow = { down: "↓", up: "↑", right: "→", left: "←" }[dir];
    b += `<span class="pz-edge ${dir}" style="grid-row:${r1 + r2 + 1};grid-column:${c1 + c2 + 1}"><b>${esc(opShow(o))}${n}</b><i>${arrow}</i></span>`;
  });
  b += "</div>";
  puzzleBoard(lesson, step, { board: b, cells, task: q.task || "Folge den Pfeilen und rechne.", cardFor, follow });
};

// ---------- Schulformate Mathe 3. Klasse (nach Nathans Arbeitsblättern) ----------
// Alle nutzen das Rätsel-Brett (Zifferntastatur, Prüfen, einmal verbessern, gelbe Lösung),
// zählen aber als eine Aufgabe (single) und dürfen deshalb auch in Tests und Proben.
// Lücken schreibt man in eckige Klammern: "38 : 7 = [5] R [3]", Rechenzeichen als Lücke: "6 [·] 7 = 42".
const OPS = ["+", "−", "·", ":"];
function blankCell(cells, sol, extra = {}) {
  const c = { k: cells.length, sol: OPS.includes(sol) ? sol : Number(sol), val: "", ops: OPS.includes(sol), ...extra };
  cells.push(c);
  return `<button class="pz-in sb-in ${c.ops ? "sb-op" : ""}" data-k="${c.k}" style="--n:${Math.max(2, String(sol).length)}"><span></span></button>`;
}
function lineHtml(cells, line) {
  let h = "";
  let last = 0;
  const re = /\[([^\]]+)\]/g;
  let m;
  while ((m = re.exec(line))) {
    const before = line.slice(last, m.index);
    if (before) h += `<span class="sb-t">${esc(before)}</span>`;
    h += blankCell(cells, m[1], { rest: /R\s*$/.test(before) });
    last = re.lastIndex;
  }
  if (last < line.length) h += `<span class="sb-t">${esc(line.slice(last))}</span>`;
  return `<div class="sb-line">${h}</div>`;
}
function tableHtml(cells, q) {
  const cols = Math.max(...q.table.map((r) => r.length));
  let h = q.haus ? `<div class="sb-roof"><span>${esc(q.haus)}</span></div>` : "";
  h += `<div class="sb-table ${q.haus ? "sb-house" : ""}" style="grid-template-columns:repeat(${cols}, auto)">`;
  q.table.forEach((row, r) => row.forEach((v, c) => {
    const head = (q.headRow && r === 0) || (q.headCol && c === 0);
    if (v === "") h += `<span class="sb-cell sb-empty"></span>`;
    else if (String(v).startsWith("?")) h += `<span class="sb-cell">${blankCell(cells, String(v).slice(1))}</span>`;
    else h += `<span class="sb-cell ${head ? "sb-head" : "sb-given"}">${esc(v)}</span>`;
  }));
  return h + "</div>";
}
// Rest-Hinweis (Nathans häufigster Fehler): Rest größer oder gleich dem Teiler
const restCheck = (q) => (cells) => {
  if (!q.teiler) return null;
  const bad = cells.find((c) => c.rest && c.val !== "" && Number(c.val) >= q.teiler);
  return bad ? `Der Rest ${bad.val} ist zu groß! Der Rest muss kleiner als ${q.teiler} sein. Passt die ${q.teiler} noch einmal hinein?` : null;
};

// Lückenrechnungen, Tabellen, Teilen-Häuser: { kind: "felder", vis?, text?, table?, haus?, headRow?, headCol?, lines? }
STEPS.felder = (lesson, step) => {
  const q = step.q;
  const cells = [];
  let b = `<div class="sb-card">`;
  if (q.vis) b += `<div class="sb-vis">${vis(q.vis)}</div>`;
  if (q.text) b += `<p class="sb-text">${esc(q.text)}</p>`;
  if (q.table) b += tableHtml(cells, q);
  if (q.lines) b += `<div class="sb-lines">${q.lines.map((l) => lineHtml(cells, l)).join("")}</div>`;
  b += "</div>";
  puzzleBoard(lesson, step, { board: b, cells, task: q.task || "Fülle die Lücken aus.", single: true, precheck: restCheck(q) });
};

// Zahlenmauer: rows von oben nach unten, z. B. [["?40"], ["?18", "22"], ["7", "11", "?11"]]
STEPS.mauer = (lesson, step) => {
  const q = step.q;
  const cells = [];
  const W = Math.max(...q.rows.map((r) => r.length));
  let b = `<div class="sb-card"><div class="sb-wall" style="grid-template-columns:repeat(${2 * W}, calc(var(--b) / 2))">`;
  q.rows.forEach((row, r) => row.forEach((v, i) => {
    const pos = `grid-row:${r + 1};grid-column:${W - row.length + 2 * i + 1} / span 2`;
    b += String(v).startsWith("?")
      ? `<span class="sb-brick" style="${pos}">${blankCell(cells, String(v).slice(1))}</span>`
      : `<span class="sb-brick sb-given" style="${pos}">${esc(v)}</span>`;
  }));
  b += `</div>${q.lines ? `<div class="sb-lines">${q.lines.map((l) => lineHtml(cells, l)).join("")}</div>` : ""}</div>`;
  puzzleBoard(lesson, step, { board: b, cells, task: q.task || "Rechne die Zahlenmauer aus. Zwei Steine nebeneinander ergeben den Stein darüber.", single: true });
};

// Rechendreieck: inner = [oben, links, rechts], outer = [Seite links (oben+links), unten (links+rechts), Seite rechts (oben+rechts)]
STEPS.dreieck = (lesson, step) => {
  const q = step.q;
  const cells = [];
  const at = [[50, 30], [28, 70], [72, 70], [17, 40], [50, 95], [83, 40]];
  const vals = [...q.inner, ...q.outer];
  let b = `<div class="sb-card"><div class="sb-tri"><svg viewBox="0 0 100 100" preserveAspectRatio="none"><polygon points="50,6 6,86 94,86" fill="#f4eeff" stroke="#5b3fa6" stroke-width="1.2"/></svg>`;
  b += `<span class="sb-tri-op">${esc(q.op || "+")}</span>`;
  vals.forEach((v, i) => {
    const [x, y] = at[i];
    const st = `left:${x}%;top:${y}%`;
    b += String(v).startsWith("?")
      ? `<span class="sb-tri-f ${i < 3 ? "in" : "out"}" style="${st}">${blankCell(cells, String(v).slice(1))}</span>`
      : `<span class="sb-tri-f sb-given ${i < 3 ? "in" : "out"}" style="${st}">${esc(v)}</span>`;
  });
  b += "</div></div>";
  const t = q.op === "·" ? "Rechendreieck: Malnehmen! Die zwei Zahlen innen ergeben mal genommen die Zahl außen an der Seite." : "Rechendreieck: Die zwei Zahlen innen ergeben zusammen die Zahl außen an der Seite.";
  puzzleBoard(lesson, step, { board: b, cells, task: q.task || t, single: true });
};

// Selbstkontrolle wie im Arbeitsblatt: { kind: "kontrolle", items: [["6 · 7", 42], …], key: {"42": "S", …} }  → Lösungswort
//                              oder  { kind: "kontrolle", items, pool: [42, 36, 25, …] } → eine Zahl bleibt übrig (extra)
STEPS.kontrolle = (lesson, step) => {
  const q = step.q;
  const cells = [];
  let b = `<div class="sb-card sb-ctrl"><div class="sb-lines">`;
  q.items.forEach(([t, r]) => {
    b += `<div class="sb-line"><span class="sb-t">${esc(t)} = </span>${blankCell(cells, String(r))}${q.key ? `<span class="sb-letter" data-k="${cells.length - 1}">?</span>` : ""}</div>`;
  });
  b += "</div>";
  if (q.key) {
    const keys = Object.entries(q.key).sort((a, z) => Number(a[0]) - Number(z[0]));
    b += `<div class="sb-key">${keys.map(([n, l]) => `<span><b>${esc(n)}</b> ${esc(l)}</span>`).join("")}</div>`;
    b += `<div class="sb-word">${q.items.map((_, i) => `<span data-w="${i}"></span>`).join("")}</div>`;
  }
  if (q.pool) {
    b += `<div class="sb-pool">${q.pool.map((n) => `<span data-n="${n}">${n}</span>`).join("")}</div>`;
    b += `<div class="sb-lines"><div class="sb-line"><span class="sb-t">Übrig bleibt: </span>${blankCell(cells, String(q.extra))}</div></div>`;
  }
  b += "</div>";
  const onChange = (cs) => {
    if (q.key) cs.slice(0, q.items.length).forEach((c, i) => {
      const l = c.val ? q.key[c.val] || "✗" : "";
      const sp = app.querySelector(`.sb-letter[data-k="${c.k}"]`);
      if (sp) sp.textContent = l || "?";
      const w = app.querySelector(`.sb-word [data-w="${i}"]`);
      if (w) w.textContent = l === "✗" ? "" : l;
    });
    if (q.pool) {
      const used = new Set(cs.slice(0, q.items.length).map((c) => c.val).filter(Boolean));
      app.querySelectorAll(".sb-pool [data-n]").forEach((s) => s.classList.toggle("used", used.has(s.dataset.n)));
    }
  };
  const t = q.key ? "Rechne. Jede Zahl hat einen Buchstaben. Ergibt sich ein Lösungswort?" : "Rechne und streiche die Ergebnisse durch. Eine Zahl bleibt übrig!";
  puzzleBoard(lesson, step, { board: b, cells, task: q.task || t, single: true, onChange });
};

// Mehrere Antworten antippen: { kind: "mehrfach", prompt: "7 · _ < 30", options: [1,…,10], answers: [1,2,3,4] }
STEPS.mehrfach = (lesson, step) => {
  const q = step.q;
  const sel = new Set();
  const token = lessonRender(lesson, `
    ${taskHead(q.task || "Welche Zahlen passen? Tipp alle an, die passen.")}
    ${promptCard(q.prompt)}
    <div class="choices text-choices multi-choices">${q.options.map((o) => `<button class="choice" data-v="${esc(o)}"><span class="word">${esc(o)}</span></button>`).join("")}</div>
    <div class="feedback" id="fb"></div>
    <button class="go-btn" id="check">Prüfen ✓</button>
    <button class="go-btn" id="next" hidden>Weiter ➜</button>`);
  wireVoice(token, () => sayDe(q.task || "Welche Zahlen passen? Tipp alle an, die passen."), q.task || "mehrfach");
  const want = new Set(q.answers.map(String));
  on(".multi-choices .choice", "click", (e) => {
    const v = e.currentTarget.dataset.v;
    if (sel.has(v)) sel.delete(v); else sel.add(v);
    e.currentTarget.classList.toggle("sel", sel.has(v));
    chime("pop");
  });
  $("check").onclick = async () => {
    if (!sel.size) return;
    const ok = sel.size === want.size && [...sel].every((v) => want.has(v));
    app.querySelectorAll(".multi-choices .choice").forEach((b) => (b.disabled = true));
    $("check").hidden = true;
    const picked = [...sel].join(", ");
    if (lesson.exam) return examAnswer(lesson, step, q.id, ok, picked, token);
    app.querySelectorAll(".multi-choices .choice").forEach((b) => {
      const v = b.dataset.v;
      b.classList.remove("sel");
      if (want.has(v)) b.classList.add(sel.has(v) ? "right" : "shown");
      else if (sel.has(v)) b.classList.add("wrong");
    });
    score(lesson, step, q.id, ok);
    if (ok) {
      chime("good");
      $("fb").innerHTML = `<span class="ok">${pick(PRAISE)} Alle gefunden!</span>`;
      await wait(1100);
      if (alive(token)) advance(lesson);
    } else {
      miss(lesson, step, q.id, picked);
      $("fb").innerHTML = `<span class="try">Richtig sind: <span class="solution">${esc(q.answers.join(", "))}</span>. Gelb = hast du vergessen, rot = passt nicht.</span>`;
      $("next").hidden = false;
    }
  };
  $("next").onclick = () => advance(lesson);
};

// Geheimschrift schreiben: { kind: "geheim", prompt: "345", answer: "345" } – Quadrat, Strich, Punkt antippen
STEPS.geheim = (lesson, step) => {
  const q = step.q;
  const n = [0, 0, 0];
  const token = lessonRender(lesson, `
    ${taskHead(q.task || "Schreib die Zahl in Geheimschrift.")}
    ${promptCard(q.prompt)}
    <div class="prompt-card geheim-out" id="out"></div>
    <div class="geheim-keys">
      <button class="choice" data-i="0"><span class="g-sym g-q"></span><small>Hunderter</small></button>
      <button class="choice" data-i="1"><span class="g-sym g-s"></span><small>Zehner</small></button>
      <button class="choice" data-i="2"><span class="g-sym g-p"></span><small>Einer</small></button>
      <button class="choice" id="undo"><span class="word">⌫</span><small>weg</small></button>
    </div>
    <div class="feedback" id="fb"></div>
    <button class="go-btn" id="check">Prüfen ✓</button>
    <button class="go-btn" id="next" hidden>Weiter ➜</button>`);
  wireVoice(token, () => sayDe(q.task || "Schreib die Zahl in Geheimschrift."), q.task || "geheim");
  const hist = [];
  const draw = () => ($("out").innerHTML = n.some(Boolean) ? geheimSvg(...n) : `<span class="hint">Tipp unten Quadrat, Strich oder Punkt an.</span>`);
  draw();
  on(".geheim-keys [data-i]", "click", (e) => {
    const i = Number(e.currentTarget.dataset.i);
    if (n[i] >= 9) return;
    n[i]++;
    hist.push(i);
    chime("pop");
    draw();
  });
  $("undo").onclick = () => {
    if (hist.length) n[hist.pop()]--;
    draw();
  };
  const sol = String(q.answer).padStart(3, "0").split("").map(Number);
  $("check").onclick = async () => {
    if (!n.some(Boolean)) return;
    const ok = n.every((v, i) => v === sol[i]);
    const picked = `${n[0]} H ${n[1]} Z ${n[2]} E`;
    app.querySelectorAll(".geheim-keys button").forEach((b) => (b.disabled = true));
    $("check").hidden = true;
    if (lesson.exam) return examAnswer(lesson, step, q.id, ok, picked, token);
    score(lesson, step, q.id, ok);
    if (ok) {
      chime("good");
      $("fb").innerHTML = `<span class="ok">${pick(PRAISE)}</span>`;
      await wait(1000);
      if (alive(token)) advance(lesson);
    } else {
      miss(lesson, step, q.id, picked);
      $("fb").innerHTML = `<span class="try">Du hast ${esc(picked)}. Richtig ist:</span><div class="prompt-card">${geheimSvg(...sol)}</div>`;
      $("next").hidden = false;
    }
  };
  $("next").onclick = () => advance(lesson);
};

// Sachaufgabe wie im Heft: Frage – Rechnung – Antwort
// { kind: "sach", text, fragen?: [richtige, …], frage?, rechnung: [[a, "−", b, c], …] (mehrere = Zwei-Schritt), antwort: "Lea hat noch [12] Euro." }
const OPC = { "+": (a, b) => a + b, "−": (a, b) => a - b, "·": (a, b) => a * b, ":": (a, b) => a / b };
STEPS.sach = (lesson, step) => {
  const q = step.q;
  let first = true;
  let stage = q.fragen ? 0 : 1;
  const frage = q.fragen ? q.fragen[0] : q.frage;
  const fragen = q.fragen ? shuffle(q.fragen) : [];
  const ansParts = q.antwort.split(/\[([^\]]+)\]/);
  const token = lessonRender(lesson, `
    ${taskHead(q.task || "Lies genau. Dann Frage, Rechnung, Antwort.")}
    <div class="prompt-card sach-card">
      <p class="sach-text">${esc(q.text)}</p>
      <div class="sach-step" id="s0" ${q.fragen ? "" : "hidden"}>
        <p class="sach-lab">F: Welche Frage passt?</p>
        <div class="choices text-choices sach-q">${fragen.map((f) => `<button class="choice" data-v="${esc(f)}"><span class="word">${esc(f)}</span></button>`).join("")}</div>
      </div>
      <p class="sach-frage" id="fr" ${q.fragen ? "hidden" : ""}><b>F:</b> ${esc(frage)}</p>
      <div class="sach-step" id="s1" ${q.fragen ? "hidden" : ""}>
        <p class="sach-lab">R: Schreib die Rechnung.${q.rechnung.length > 1 ? " Es sind zwei Schritte." : ""}</p>
        ${q.rechnung.map((_, r) => `<div class="sach-r" data-r="${r}">
          <input class="input sach-n" data-p="0" inputmode="numeric" pattern="[0-9]*" autocomplete="off">
          <span class="sach-ops">${OPS.map((o) => `<button class="sach-op" data-o="${o}">${o}</button>`).join("")}</span>
          <input class="input sach-n" data-p="1" inputmode="numeric" pattern="[0-9]*" autocomplete="off">
          <span>=</span>
          <input class="input sach-n" data-p="2" inputmode="numeric" pattern="[0-9]*" autocomplete="off">
        </div>`).join("")}
      </div>
      <div class="sach-step" id="s2" hidden>
        <p class="sach-lab">A: Schreib den Antwortsatz fertig.</p>
        <p class="sach-a">${ansParts.map((p, i) => (i % 2 ? `<input class="input sach-n sach-ai" inputmode="numeric" pattern="[0-9]*" autocomplete="off" data-sol="${esc(p)}">` : esc(p))).join("")}</p>
      </div>
    </div>
    <div class="feedback" id="fb"></div>
    <button class="go-btn" id="check" ${q.fragen ? "hidden" : ""}>Prüfen ✓</button>
    <button class="go-btn" id="next" hidden>Weiter ➜</button>`);
  wireVoice(token, () => sayDe(q.task || "Lies genau. Dann Frage, Rechnung, Antwort."), q.task || "sach");
  const fb = (h) => ($("fb").innerHTML = h);
  const done = async (ok) => {
    $("check").hidden = true;
    if (lesson.exam) return examAnswer(lesson, step, q.id, ok && first, "", token);
    score(lesson, step, q.id, ok && first);
    if (ok && first) {
      chime("win");
      fb(`<span class="ok">${pick(PRAISE)} Frage, Rechnung und Antwort stimmen!</span>`);
      await wait(1300);
      if (alive(token)) advance(lesson);
    } else {
      fb(ok ? `<span class="ok">Jetzt stimmt alles!</span>` : fbWrong);
      $("next").hidden = false;
    }
  };
  let fbWrong = "";
  on(".sach-q .choice", "click", (e) => {
    if (stage !== 0) return;
    const el = e.currentTarget;
    if (el.dataset.v === frage || lesson.exam) {
      if (el.dataset.v !== frage) first = false;
      stage = 1;
      chime(lesson.exam ? "pop" : "good");
      $("s0").hidden = true;
      $("fr").hidden = false;
      $("s1").hidden = false;
      $("check").hidden = false;
      fb("");
    } else {
      first = false;
      el.classList.add("wrong");
      el.disabled = true;
      miss(lesson, step, q.id, el.dataset.v);
      fb(`<span class="try">Diese Frage kann man mit dem Text nicht beantworten, oder sie passt nicht. Lies nochmal!</span>`);
    }
  });
  const opOf = {};
  on(".sach-op", "click", (e) => {
    const r = e.currentTarget.closest(".sach-r");
    r.querySelectorAll(".sach-op").forEach((b) => b.classList.remove("sel"));
    e.currentTarget.classList.add("sel");
    opOf[r.dataset.r] = e.currentTarget.dataset.o;
    chime("pop");
  });
  // Rechnung prüfen: richtige Zahlen und Zeichen, Plus und Mal dürfen getauscht sein
  const rowOk = (r) => {
    const [a, o, b, c] = q.rechnung[r];
    const ins = [...app.querySelectorAll(`.sach-r[data-r="${r}"] .sach-n`)].map((x) => Number(norm(x.value)));
    const op = opOf[r];
    if (op !== o || ins[2] !== c) return false;
    if (ins[0] === a && ins[1] === b) return true;
    return (o === "+" || o === "·") && ins[0] === b && ins[1] === a;
  };
  let tries = 0;
  $("check").onclick = () => {
    if (stage === 1) {
      const filled = [...app.querySelectorAll(".sach-r .sach-n")].every((x) => norm(x.value)) && q.rechnung.every((_, r) => opOf[r]);
      if (!filled) return fb(`<span class="try">Trag alle Zahlen ein und tipp ein Rechenzeichen an.</span>`);
      let oks = q.rechnung.map((_, r) => rowOk(r));
      // Zwei Schritte: auch ein anderer richtiger Weg zählt (z. B. erst plus, dann minus),
      // wenn jede Zeile stimmt, nur Zahlen aus dem Text oder Zwischenergebnisse vorkommen und das Endergebnis passt
      if (q.rechnung.length > 1 && !oks.every(Boolean)) {
        const known = new Set((q.text.match(/\d+/g) || []).map(Number));
        const rows = q.rechnung.map((_, r) => [...app.querySelectorAll(`.sach-r[data-r="${r}"] .sach-n`)].map((x) => Number(norm(x.value))));
        const fine = rows.every(([a, b, c], r) => {
          const ok = opOf[r] && OPC[opOf[r]](a, b) === c && known.has(a) && known.has(b);
          known.add(c);
          return ok;
        }) && rows[rows.length - 1][2] === q.rechnung[q.rechnung.length - 1][3];
        if (fine) oks = oks.map(() => true);
      }
      if (lesson.exam) {
        if (!oks.every(Boolean)) first = false;
      } else if (!oks.every(Boolean)) {
        first = false;
        tries++;
        miss(lesson, step, q.id, "Rechnung");
        oks.forEach((ok, r) => app.querySelector(`.sach-r[data-r="${r}"]`).classList.toggle("wrong", !ok));
        if (tries < 2) return fb(`<span class="try">Die Rechnung stimmt noch nicht. Welche Zahlen brauchst du? Plus, minus, mal oder geteilt?</span>`);
        // nach dem zweiten Versuch Lösung zeigen
        q.rechnung.forEach(([a, o, b, c], r) => {
          const row = app.querySelector(`.sach-r[data-r="${r}"]`);
          const ins = row.querySelectorAll(".sach-n");
          [a, b, c].forEach((v, i) => (ins[i].value = v));
          row.querySelectorAll(".sach-op").forEach((x) => x.classList.toggle("sel", x.dataset.o === o));
          row.classList.remove("wrong");
          row.classList.add("shown");
        });
      }
      app.querySelectorAll(".sach-r input, .sach-op").forEach((x) => (x.disabled = true));
      app.querySelectorAll(".sach-r").forEach((x) => !x.classList.contains("shown") && x.classList.add("right"));
      stage = 2;
      $("s2").hidden = false;
      fb(oks.every(Boolean) && !lesson.exam ? `<span class="ok">Rechnung stimmt!</span>` : lesson.exam ? "" : `<span class="try">So ist die Rechnung richtig (gelb). Jetzt der Antwortsatz.</span>`);
      app.querySelector(".sach-ai")?.focus();
      return;
    }
    if (stage === 2) {
      const ins = [...app.querySelectorAll(".sach-ai")];
      if (ins.some((x) => !norm(x.value))) return;
      const ok = ins.every((x) => norm(x.value) === norm(x.dataset.sol));
      ins.forEach((x) => (x.disabled = true));
      if (!lesson.exam) ins.forEach((x) => x.classList.add(norm(x.value) === norm(x.dataset.sol) ? "right" : "wrong"));
      if (!ok && !lesson.exam) {
        miss(lesson, step, q.id, ins.map((x) => x.value).join(" "));
        ins.forEach((x) => (x.value = x.dataset.sol));
        fbWrong = `<span class="try">Richtig ist:</span> <span class="solution">${esc(q.antwort.replace(/\[([^\]]+)\]/g, "$1"))}</span>`;
      }
      stage = 3;
      return done(ok);
    }
  };
  $("next").onclick = () => advance(lesson);
};

// ---------- Übung: Rechenweg in Schritten (halbschriftlich) ----------
// Aufgabe: { kind: "chain", prompt: "478 + 245", lines: [["478 + 200 =", "678"], ["678 + 40 =", "718"], ["718 + 5 =", "723"]], answer: "723" }
STEPS.chain = (lesson, step) => {
  const q = step.q;
  const token = lessonRender(lesson, `
    ${taskHead(q.task || "Rechne in Schritten.")}
    ${q.vis ? `<div class="prompt-card vis-card">${vis(q.vis)}</div>` : ""}
    <div class="prompt-card chain-card">
      <div class="chain-main">${esc(q.prompt)} = <span class="chain-q">?</span></div>
      ${q.lines.map(([t], k) => `<label class="chain-line"><span>${esc(t)}</span><input class="input chain-in" data-k="${k}" inputmode="numeric" pattern="[0-9]*" autocomplete="off"></label>`).join("")}
    </div>
    <div class="feedback" id="fb"></div>
    <button class="go-btn" id="check">Prüfen ✓</button>
    <button class="go-btn" id="next" hidden>Weiter ➜</button>`);
  wireVoice(token, () => sayDe(q.task || "Rechne in Schritten."), q.task || "chain");
  const ins = [...app.querySelectorAll(".chain-in")];
  ins.forEach((el, k) => el.addEventListener("keydown", (e) => e.key === "Enter" && (ins[k + 1] ? ins[k + 1].focus() : $("check").click())));
  setTimeout(() => alive(token) && ins[0]?.focus(), 300);
  $("check").onclick = async () => {
    if (ins.some((el) => !norm(el.value))) return;
    const oks = ins.map((el, k) => norm(el.value) === norm(q.lines[k][1]));
    const all = oks.every(Boolean);
    ins.forEach((el) => (el.disabled = true));
    $("check").hidden = true;
    if (lesson.exam) return examAnswer(lesson, step, q.id, all, ins.map((el) => el.value).join(" | "), token);
    ins.forEach((el, k) => el.classList.add(oks[k] ? "right" : "wrong"));
    if (all) {
      chime("good");
      $("fb").innerHTML = `<span class="ok">${pick(PRAISE)}</span>`;
      score(lesson, step, q.id, true);
      app.querySelector(".chain-q").textContent = q.answer;
      await wait(1100);
      if (alive(token)) advance(lesson);
    } else {
      miss(lesson, step, q.id, ins.map((el) => el.value).join(" | "));
      ins.forEach((el, k) => !oks[k] && (el.value = q.lines[k][1]));
      $("fb").innerHTML = `<span class="try">Schau dir die gelben Zahlen an, so ist es richtig.</span>`;
      score(lesson, step, q.id, false);
      $("next").hidden = false;
    }
  };
  $("next").onclick = () => advance(lesson);
};

// ---------- Übung: Ausmalbild (Silbe lesen, Farbe wählen, Fläche antippen) ----------
// Strichzeichnung (image) + Flächenkarte (map, Grauwert = Flächennummer) + regions {Nummer: Silbe}
const loadImg = (src) =>
  new Promise((ok, bad) => {
    const i = new Image();
    i.onload = () => ok(i);
    i.onerror = () => bad(new Error("Bild fehlt: " + src));
    i.src = src;
  });
const hex = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));

STEPS.paint = async (lesson, step) => {
  const t = step.t || step.q;
  const byKey = Object.fromEntries(t.colors.map((c) => [c.key, c]));
  let cur = null;
  let misses = 0;
  const done = new Set();
  const total = Object.values(t.regions).filter(Boolean).length;
  const token = lessonRender(lesson, `
    ${taskHead(t.task || "Lies die Silben. Tipp eine Farbe an, dann die passenden Flächen.")}
    <div class="paint-pal">${t.colors.map((c) => `<button class="pcolor" data-k="${c.key}" style="--pc:${c.color}"><span>${esc(c.label)}</span></button>`).join("")}</div>
    <div class="paint-wrap"><canvas class="paint" id="pc"></canvas><p class="hint" id="pload">Bild wird geladen …</p></div>
    <div class="feedback" id="fb"></div>
    <button class="go-btn" id="next" hidden>Weiter ➜</button>`);
  wireVoice(token, () => sayDe(t.say || t.task || "Male aus!"), t.task || "paint");
  $("next").onclick = () => advance(lesson);
  on(".pcolor", "click", (e) => {
    app.querySelectorAll(".pcolor").forEach((b) => b.classList.remove("sel"));
    e.currentTarget.classList.add("sel");
    cur = e.currentTarget.dataset.k;
    chime("pop");
  });
  let base, map;
  try {
    [base, map] = await Promise.all([loadImg(t.image), loadImg(t.map)]);
  } catch (e) {
    if (alive(token)) $("pload").textContent = e.message;
    return;
  }
  if (!alive(token)) return;
  $("pload").remove();
  const cv = $("pc");
  const W = (cv.width = base.naturalWidth);
  const H = (cv.height = base.naturalHeight);
  const ctx = cv.getContext("2d", { willReadFrequently: true });
  ctx.drawImage(map, 0, 0);
  const ids = ctx.getImageData(0, 0, W, H).data;
  ctx.drawImage(base, 0, 0);
  const img = ctx.getImageData(0, 0, W, H);
  const lum = new Uint8Array(W * H);
  for (let i = 0; i < W * H; i++) lum[i] = img.data[i * 4];
  const regionAt = (x, y) => {
    // Linie getroffen? Dann im kleinen Umkreis die nächste Fläche suchen
    for (let r = 0; r <= 14; r += 2)
      for (let dy = -r; dy <= r; dy += 2)
        for (let dx = -r; dx <= r; dx += 2) {
          const xx = x + dx;
          const yy = y + dy;
          if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue;
          const id = ids[(yy * W + xx) * 4];
          if (id) return id;
        }
    return 0;
  };
  const fill = (id, color) => {
    const [r, g, b] = hex(color);
    const d = img.data;
    for (let i = 0; i < W * H; i++) {
      if (ids[i * 4] !== id) continue;
      const l = lum[i] / 255;
      d[i * 4] = r * l;
      d[i * 4 + 1] = g * l;
      d[i * 4 + 2] = b * l;
    }
    ctx.putImageData(img, 0, 0);
  };
  // Flächen ohne Wort (zu klein) sind schon ausgemalt
  for (const [id, k] of Object.entries(t.prefill || {})) {
    const c = byKey[k] ? byKey[k].color : /^#[0-9a-f]{6}$/i.test(k) ? k : null;
    if (c) fill(+id, c);
  }
  cv.addEventListener("click", async (e) => {
    const box = cv.getBoundingClientRect();
    const x = Math.round(((e.clientX - box.left) / box.width) * W);
    const y = Math.round(((e.clientY - box.top) / box.height) * H);
    const id = regionAt(x, y);
    if (!id || done.has(id) || !t.regions[id]) return;
    const want = t.regions[id];
    if (!cur) {
      $("fb").innerHTML = `<span class="try">Tipp zuerst oben eine Farbe an!</span>`;
      return;
    }
    if (want === cur) {
      done.add(id);
      fill(id, byKey[cur].color);
      chime("pop");
      $("fb").innerHTML = "";
      if (done.size === total) {
        // einmal werten, ohne Wiederholung am Ende der Lektion (das Bild wäre zu lang)
        const ok = misses <= 1;
        if (!step.retry) {
          store.grade(current.profile, t.id, ok);
          store.save();
          if (!step.review) {
            lesson.total++;
            if (ok) lesson.right++;
          }
        }
        chime("win");
        $("fb").innerHTML = `<span class="ok">${pick(PRAISE)} Dein Bild ist fertig!</span>`;
        $("next").hidden = false;
      }
    } else {
      misses++;
      miss(lesson, step, t.id, byKey[cur].label + " statt " + byKey[want].label);
      $("fb").innerHTML = t.wordHint
        ? `<span class="try">Nicht ganz. Das Wort ist ein <b>${esc(byKey[want].label)}</b>.</span>${ruleLink(t)}`
        : `<span class="try">Lies genau: Hier steht <b>${esc(byKey[want].label)}</b>.</span>`;
      cv.classList.add("shake");
      setTimeout(() => cv.classList.remove("shake"), 400);
    }
  });
};

// ---------- Übung: Sortieren ----------
STEPS.sort = (lesson, step) => {
  const t = step.t;
  const order = shuffle(t.items);
  let i = 0;
  let first = true;
  const token = lessonRender(lesson, `
    ${taskHead(t.task || "Wohin gehört das Wort?")}
    <div class="prompt-card ${t.pics ? "pic-card" : ""}">${t.pics ? `<span class="huge-pic" id="curpic"></span>` : ""}<span class="prompt-text" id="cur"></span></div>
    <div class="bins ${t.pics ? "pic-bins" : ""}">${t.groups.map((g) => `<button class="bin" data-g="${esc(g)}"><span class="bin-title">${t.pics ? pic(g) : esc(g)}</span><span class="bin-items"></span></button>`).join("")}</div>
    <div class="feedback" id="fb"></div>`);
  wireVoice(token, () => sayDe(t.say || t.task || "Wohin gehört das Wort?"), t.task || t.say || "sort");
  const show = () => {
    $("cur").textContent = order[i].text;
    if (t.pics) $("curpic").innerHTML = pic(order[i].pic || "");
  };
  show();
  on(".bin", "click", async (e) => {
    if (i >= order.length) return;
    const el = e.currentTarget;
    const it = order[i];
    if (el.dataset.g === it.group) {
      chime("good");
      score(lesson, step, it.id, first);
      el.querySelector(".bin-items").insertAdjacentHTML("beforeend", t.pics && it.pic ? `<span class="bin-pic">${pic(it.pic)}</span>` : `<span>${esc(it.text)}</span>`);
      first = true;
      $("fb").innerHTML = "";
      if (++i < order.length) return show();
      $("fb").innerHTML = `<span class="ok">${pick(PRAISE)}</span>`;
      chime("win");
      await wait(1200);
      if (alive(token)) advance(lesson);
    } else {
      first = false;
      miss(lesson, step, it.id, el.dataset.g);
      el.classList.add("wrong");
      setTimeout(() => el.classList.remove("wrong"), 500);
      $("fb").innerHTML = `<span class="try">Nicht ganz. Wo passt es besser?</span>${ruleLink(it.regel ? it : t)}`;
    }
  });
};

// ---------- Übung: Im Heft schreiben + Foto ----------
STEPS.photo = (lesson, step) => {
  const t = step.t;
  const pid = current.profile;
  const token = lessonRender(lesson, `
    ${taskHead("✍️ Schreib in dein Heft!")}
    <p class="photo-task">${esc(t.task)}</p>
    ${t.show ? `<div class="write-list">${t.show.map((w) => `<span>${esc(w)}</span>`).join("")}</div>` : ""}
    
    <label class="go-btn photo-btn" id="camlabel">📷 Fertig? Foto machen<input type="file" accept="image/*" capture="environment" id="cam" hidden></label>
    <div id="after"></div>`);
  wireVoice(token, () => sayDe(t.say || t.task), t.task || t.say);
  $("cam").onchange = async (e) => {
    const f = e.target.files[0];
    if (!f) return;
    $("camlabel").hidden = true;
    $("after").innerHTML = `<p class="hint">Foto wird gespeichert …</p>`;
    let ok = true;
    let url = "";
    try {
      const blob = await photos.shrink(f);
      url = URL.createObjectURL(blob);
      await photos.addPhoto({ pid, taskId: t.id, unitTitle: unitById(t.unit || step.unit)?.title_de || "", task: t.task, blob });
      store.setRedo(pid, t.id, false);
      store.save();
    } catch (err) {
      ok = false;
    }
    if (!alive(token)) return url && URL.revokeObjectURL(url);
    chime(ok ? "win" : "bad");
    $("after").innerHTML = `
      ${ok ? `<p class="feedback"><span class="ok">Foto gespeichert! 📸</span></p>${url ? `<img class="photo-preview" src="${url}" alt="Dein Foto">` : ""}` : `<p class="feedback"><span class="try">Das Foto konnte nicht gespeichert werden.</span></p>`}
      ${t.solution ? `<p class="task">Vergleiche mit der Lösung:</p><div class="write-list solution-list">${t.solution.map((w) => `<span>${esc(w)}</span>`).join("")}</div>` : ""}
      <div class="row">${nextBtn()}</div>`;
    $("next").onclick = () => {
      if (url) URL.revokeObjectURL(url);
      advance(lesson);
    };
  };
};

// ---------- Ende einer Schul-Lektion ----------
function finishSchoolLesson(lesson) {
  const pid = current.profile;
  const u = lesson.u;
  const pct = lesson.total ? Math.round((lesson.right / lesson.total) * 100) : 100;
  const mark = store.passMark(pid);
  const passed = pct >= mark;
  // Diamanten für Qualität laut diaRules: Voreinstellung alles richtig 3, bestanden 2, darunter 1 (Test-Lektion doppelt)
  const dr = store.diaRules(pid);
  const base = pct === 100 ? dr.top : passed ? dr.pass : dr.fail;
  let gained = lesson.total ? store.awardLesson(pid, u.id, lesson.n, lesson.isTest ? base * dr.test : base) : 0;
  if (passed) {
    store.setLessonDone(pid, u.id, lesson.n);
    if (lesson.reviewCount) gained += store.awardDailyBonus(pid);
  }
  if (lesson.d0 !== undefined) gained = Math.max(gained, store.diamonds(pid) - lesson.d0);
  store.logAttempt(pid, {
    u: u.id, n: lesson.n, pct, right: lesson.right, total: lesson.total,
    wrong: lesson.wrongClicks, sec: Math.round((Date.now() - lesson.started) / 1000), ok: passed, dia: gained
  });
  const streak = store.touchStreak(pid);
  store.save();
  const missed = lesson.missed.map((id) => item(id)?.q).filter(Boolean);
  const hasNext = lesson.n + 1 < u.lessons.length;
  render(`
    <div class="screen center result" style="--c:${u.color}">
      <h2>${passed ? (lesson.isTest ? "Test geschafft!" : pick(PRAISE)) : "Fast geschafft!"}</h2>
      ${passed
        ? (gained ? `<div class="gems">${"💎".repeat(Math.min(gained, 7))}</div><p class="gem-text">+${gained} Diamanten</p>` : `<div class="result-stars"><span class="star on">★</span></div><p class="sub">Diamanten hast du hier schon alle.</p>`)
        : `${gained ? `<div class="gems">${"💎".repeat(gained)}</div><p class="gem-text">+${gained} ${gained === 1 ? "Diamant" : "Diamanten"}</p>` : ""}<p class="fail-text">Du hattest ${pct} %. Zum Weiterkommen brauchst du ${mark} %.<br>Übe die Lektion noch einmal, dann klappt es!</p>`}
      ${lesson.total ? `<p class="score">${lesson.right} von ${lesson.total} gleich richtig</p>` : ""}
      ${u.punkte && lesson.total ? smileys(pct, lesson.right, lesson.total) : ""}
      ${lesson.selfRead ? `<p class="self-read">📖 ${lesson.selfRead} ${lesson.selfRead === 1 ? "Aufgabe" : "Aufgaben"} ganz allein gelesen. Toll!</p>` : ""}
      <p class="sub">🔥 ${streak.count} ${streak.count === 1 ? "Tag" : "Tage"} in Folge</p>
      ${missed.length ? `<p class="sub">${passed ? (lesson.isTest ? "Das üben wir noch:" : "Das kommt in den nächsten Tagen nochmal dran:") : "Darauf achtest du beim nächsten Mal:"}</p>
        <div class="missed">${missed.map((q) => {
          const [a, b] = describe(q);
          return `<div><span>${esc(a)}</span> → <b>${esc(b)}</b></div>`;
        }).join("")}</div>` : ""}
      ${passed ? "" : `<button class="go-btn" id="again">🔁 Nochmal üben</button>`}
      <button class="${passed ? "go-btn" : "wide-btn"}" id="next">${passed && hasNext ? "Weiter ➜" : "Zurück zur Übersicht"}</button>
    </div>`);
  chime(passed ? "win" : "pop");
  showRewards(pid);
  if ($("again")) $("again").onclick = () => startLesson(u.id, lesson.n, lesson.missed);
  $("next").onclick = () => showUnit(u.id);
}

// Gesamtpunktzahl wie auf dem Schulblatt: drei Smileys, einer ist angemalt
function smileys(pct, right, total) {
  const k = pct >= 90 ? 0 : pct >= 60 ? 1 : 2;
  return `<div class="smileys">${[["😀", "super"], ["🙂", "gut"], ["😐", "übe noch"]].map(([e, t], i) => `<span class="${i === k ? "on" : ""}"><b>${e}</b><small>${t}</small></span>`).join("")}</div>
    <p class="sub">Punkte: ${right} von ${total}</p>`;
}

// ---------- Belohnung erreicht: Feuerwerk und Text ----------
function showRewards(pid) {
  const got = store.newRewards(pid);
  if (!got.length) return zz.tradePopup(pid);
  store.save();
  const box = document.createElement("div");
  box.className = "reward-overlay";
  const sparks = Array.from({ length: 36 }, (_, i) => {
    const a = (i / 36) * Math.PI * 2;
    const r = 90 + (i % 3) * 45;
    const col = ["#ffd23f", "#ff6bcb", "#7cf3ff", "#a5ff7c", "#ffffff"][i % 5];
    return `<i style="--x:${Math.round(Math.cos(a) * r)}px;--y:${Math.round(Math.sin(a) * r)}px;--c:${col};--d:${(i % 4) * 0.12}s"></i>`;
  }).join("");
  box.innerHTML = `<div class="fireworks">${sparks}</div><div class="fireworks second">${sparks}</div>
    <div class="reward-card">
      <div class="reward-gem">🎁</div>
      <h2>Geschafft!</h2>
      <p class="small">Du hast ${got[got.length - 1].at} 💎 gesammelt.</p>
      ${got.map((r) => `<p class="reward-text">${esc(r.text)}</p>`).join("")}
      <p class="small">Zeig das Mama oder Papa!</p>
      <button class="go-btn" id="rewardok">Juhu! 🎉</button>
    </div>`;
  document.body.appendChild(box);
  chime("win");
  setTimeout(() => chime("win"), 700);
  box.querySelector("#rewardok").onclick = () => {
    box.remove();
    zz.tradePopup(pid);
  };
}

// ---------- Probe: Arbeit über mehrere Einheiten mit Note ----------
const PROBE_SIZE = 20;
const PROBE_MIN_UNITS = 2;
function unitComplete(pid, u) {
  return lessonsOf(u).every((l, n) => isExtra(l) || store.lessonDone(pid, u.id, n));
}
function probeUnits(pid, st) {
  return st.units.filter((u) => isSchool(u) && !u.frei && (isTestUser() || unitComplete(pid, u)));
}
function probeReady(pid, st) {
  const need = Math.min(PROBE_MIN_UNITS, st.units.filter((u) => isSchool(u) && !u.frei).length);
  return need > 0 && probeUnits(pid, st).length >= need;
}

function startProbe(stageId) {
  resetSpoken();
  const pid = current.profile;
  const sub = content.subjects.find((x) => x.stages.some((st) => st.id === stageId));
  const st = sub.stages.find((x) => x.id === stageId);
  const units = probeUnits(pid, st);
  // Aus jeder geschafften Einheit gleich viele Aufgaben, gemischt
  const per = Math.max(2, Math.ceil(PROBE_SIZE / units.length));
  const pool = units.flatMap((u) => shuffle(u.singles.filter((q) => !PUZZLE_KINDS.includes(q.kind))).slice(0, per).map((q) => ({ ...singleStep(q), unit: u.id })));
  const steps = shuffle(pool).slice(0, PROBE_SIZE);
  const lesson = { u: units[0], n: 0, steps, pos: 0, reviewCount: 0, school: true, isTest: true, exam: true, stage: st, subject: sub,
    right: 0, total: 0, missed: [], wrongClicks: 0, started: Date.now() };
  nextStep(lesson);
}

function finishProbe(lesson) {
  const pid = current.profile;
  const pct = lesson.total ? Math.round((lesson.right / lesson.total) * 100) : 0;
  const note = store.gradeFor(pct);
  // Diamanten pro Probe nur einmal (bestes Ergebnis). Früheren Durchgang merken, damit die Ergebnisseite erklären kann, warum es keine neuen gibt.
  const prev = (store.profile(pid).log || []).filter((x) => x.u === "probe:" + lesson.stage.id).sort((a, b) => b.at - a.at)[0];
  const gained = store.awardLesson(pid, "probe:" + lesson.stage.id, 0, store.diaRules(pid).probe[note - 1]);
  store.logAttempt(pid, { u: "probe:" + lesson.stage.id, n: 0, pct, right: lesson.right, total: lesson.total, wrong: lesson.wrongClicks,
    sec: Math.round((Date.now() - lesson.started) / 1000), ok: note <= 4, note, dia: gained });
  store.touchStreak(pid);
  store.save();
  const missed = lesson.missed.map((id) => item(id)?.q).filter(Boolean);
  const words = ["sehr gut", "gut", "befriedigend", "ausreichend", "mangelhaft", "ungenügend"];
  render(`
    <div class="screen center result">
      <h2>📝 Probe: ${esc(lesson.stage.title)}</h2>
      <div class="grade grade-${note}">${note}</div>
      <p class="grade-word">${words[note - 1]}</p>
      <p class="score">${lesson.right} von ${lesson.total} richtig (${pct} %)</p>
      ${gained ? `<div class="gems">${"💎".repeat(gained)}</div><p class="gem-text">+${gained} ${gained === 1 ? "Diamant" : "Diamanten"}</p>` : `<p class="sub">Keine neuen Diamanten: Für diese Probe gab es schon einmal Diamanten für diese oder eine bessere Note${prev ? ` (zuletzt geschrieben am ${new Date(prev.at).toLocaleDateString("de-DE")}${prev.note ? `, Note ${prev.note}` : ""})` : ""}. Neue gibt es nur für eine bessere Note.</p>`}
      ${missed.length ? `<p class="sub">Das war noch falsch:</p>
        <div class="missed">${missed.map((q) => {
          const [a, b] = describe(q);
          return `<div><span>${esc(a)}</span> → <b>${esc(b)}</b></div>`;
        }).join("")}</div>` : `<p class="sub">Alles richtig! 🎉</p>`}
      <button class="go-btn" id="next">Fertig ➜</button>
    </div>`);
  chime(note <= 3 ? "win" : "pop");
  showRewards(pid);
  $("next").onclick = () => showHome(lesson.subject.id);
}

// ---------- Sticker-Album ----------
function showAlbum() {
  const pid = current.profile;
  const units = subjectsFor(pid).flatMap((s) => stagesFor(pid, s).flatMap((st) => st.units)).filter((u) => u.words.length);
  render(`
    <div class="screen">
      <header class="bar">
        <button class="icon-btn back-btn" id="back" aria-label="Zurück"><span class="back-arrow">←</span> Zurück</button>
        <span class="who">📒 Sticker-Album</span>
      </header>
      ${units.map((u) => {
        const has = store.lessonDone(pid, u.id, 0);
        return `<h3 class="album-title">${store.lessonDone(pid, u.id, 4) ? pic(u.image) : "⬜"} ${esc(u.title_de)}</h3>
          <div class="album">${u.words.map((w) => `<button class="sticker ${has ? "" : "empty"}" data-id="${w.id}" ${has ? "" : "disabled"}>${has ? pic(w.image) : "?"}</button>`).join("")}</div>`;
      }).join("")}
    </div>`);
  $("back").onclick = () => showHome();
  on(".sticker:not(.empty)", "click", (e) => play(item(e.currentTarget.dataset.id)));
}

// ---------- Elternbereich ----------
// Eltern-Code: wird beim ersten Öffnen festgelegt, liegt nur auf diesem Gerät (als Prüfsumme),
// ist nicht in der Sicherungsdatei und bleibt beim Zurücksetzen erhalten.
const PIN_KEY = "learnino-eltern-code";
const PIN_LOCK_KEY = "learnino-eltern-sperre";
async function pinHash(code) {
  const text = "learnino:" + code;
  try {
    const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
    return [...new Uint8Array(buf)].map((x) => x.toString(16).padStart(2, "0")).join("");
  } catch (e) {
    let h = 5381;
    for (const ch of text) h = ((h * 33) ^ ch.charCodeAt(0)) >>> 0;
    return "s" + h.toString(16);
  }
}
const lsGet = (k) => {
  try {
    return localStorage.getItem(k);
  } catch (e) {
    return null;
  }
};
const lsSet = (k, v) => {
  try {
    localStorage.setItem(k, v);
  } catch (e) {
    /* blockiert */
  }
};
const validPin = (c) => /^\d{4,8}$/.test(c);

// Eltern-Code prüfen (auch für das Zockzeit-Konto): "ok" | "wrong" | "locked" | "nopin"
async function checkPin(code) {
  if (!lsGet(PIN_KEY)) return "nopin";
  const lock = JSON.parse(lsGet(PIN_LOCK_KEY) || '{"n":0,"until":0}');
  if (Date.now() < lock.until) return "locked";
  if ((await pinHash(code)) === lsGet(PIN_KEY)) {
    lsSet(PIN_LOCK_KEY, '{"n":0,"until":0}');
    return "ok";
  }
  lock.n++;
  if (lock.n >= 3) {
    lock.until = Date.now() + 60000;
    lock.n = 0;
  }
  lsSet(PIN_LOCK_KEY, JSON.stringify(lock));
  return lock.until > Date.now() ? "locked" : "wrong";
}

function showParentGate(msg = "") {
  if (!lsGet(PIN_KEY)) return showPinSetup(showParents, "");
  render(`
    <div class="screen center">
      <h2>🔒 Elternbereich</h2>
      <p class="sub">Eltern-Code eingeben</p>
      <input id="ans" class="input pin-input" type="password" inputmode="numeric" pattern="[0-9]*" autocomplete="off" maxlength="8">
      <p class="small pin-msg" id="msg">${esc(msg)}</p>
      <button class="go-btn" id="ok">Öffnen</button>
      <button class="link-btn" id="back">Zurück</button>
    </div>`);
  $("back").onclick = showProfiles;
  const tryOpen = async () => {
    const lock = JSON.parse(lsGet(PIN_LOCK_KEY) || '{"n":0,"until":0}');
    if (Date.now() < lock.until) {
      $("msg").textContent = `Zu oft falsch. Bitte in ${Math.ceil((lock.until - Date.now()) / 1000)} Sekunden nochmal.`;
      $("ans").value = "";
      return;
    }
    if ((await pinHash($("ans").value.trim())) === lsGet(PIN_KEY)) {
      lsSet(PIN_LOCK_KEY, '{"n":0,"until":0}');
      return showParents();
    }
    lock.n++;
    if (lock.n >= 3) {
      lock.until = Date.now() + 60000;
      lock.n = 0;
    }
    lsSet(PIN_LOCK_KEY, JSON.stringify(lock));
    $("ans").value = "";
    $("msg").textContent = lock.until > Date.now() ? "Zu oft falsch. Eine Minute warten." : "Falscher Code.";
  };
  $("ok").onclick = tryOpen;
  // Wichtig: kein "return false" für andere Tasten, sonst erscheinen keine Ziffern
  $("ans").addEventListener("keydown", (e) => {
    if (e.key === "Enter") tryOpen();
  });
  $("ans").focus();
}

// Code festlegen (beim ersten Mal) oder ändern (im Elternbereich)
function showPinSetup(done, back) {
  render(`
    <div class="screen center">
      <h2>🔒 Eltern-Code festlegen</h2>
      <p class="sub">4 bis 8 Ziffern. Damit öffnest du später den Elternbereich. Schreib ihn dir auf: Ohne Code kommt man nicht mehr hinein.</p>
      <input id="p1" class="input pin-input" type="password" inputmode="numeric" pattern="[0-9]*" autocomplete="off" maxlength="8" placeholder="Code">
      <input id="p2" class="input pin-input" type="password" inputmode="numeric" pattern="[0-9]*" autocomplete="off" maxlength="8" placeholder="Nochmal">
      <p class="small pin-msg" id="msg"></p>
      <button class="go-btn" id="ok">Speichern</button>
      <button class="link-btn" id="back">Zurück</button>
    </div>`);
  $("back").onclick = back ? () => showParents() : showProfiles;
  $("ok").onclick = async () => {
    const a = $("p1").value.trim();
    if (!validPin(a)) return ($("msg").textContent = "Bitte 4 bis 8 Ziffern eingeben.");
    if (a !== $("p2").value.trim()) return ($("msg").textContent = "Die beiden Eingaben sind verschieden.");
    lsSet(PIN_KEY, await pinHash(a));
    done("✅ Eltern-Code gespeichert.");
  };
  $("p1").focus();
}

function boxCounts(pid, unit) {
  const n = [0, 0, 0, 0, 0, 0];
  for (const id of unitIds(unit)) n[store.card(pid, id)?.box || 0]++;
  return n;
}

function unitTable(u) {
  const box = (pid, id) => {
    const c = store.card(pid, id);
    return c ? "Kasten " + c.box + (store.isTrouble(c) ? " ⚠️" : "") : "–";
  };
  if (isSchool(u)) {
    return `<table class="words">
      <tr><th>Aufgabe</th><th>Lösung</th>${PROFILES.map((p) => `<th>${esc(pname(p))}</th>`).join("")}</tr>
      ${u.singles.map((q) => {
        const [a, b] = describe(q);
        return `<tr><td>${esc(a)}</td><td>${esc(b)}</td>${PROFILES.map((p) => `<td>${box(p.id, q.id)}</td>`).join("")}</tr>`;
      }).join("")}
    </table>`;
  }
  return `<table class="words">
    <tr><th></th><th>Englisch</th><th>Deutsch</th>${PROFILES.map((p) => `<th>${esc(pname(p))}</th>`).join("")}</tr>
    ${[...u.words, ...u.phrases].map((w) => `<tr><td>${pic(w.image)}</td><td><button class="link-btn inline-btn" data-say="${w.id}">${esc(w.en)} 🔊</button></td><td>${esc(w.de || "")}</td>${PROFILES.map((p) => `<td>${box(p.id, w.id)}</td>`).join("")}</tr>`).join("")}
  </table>`;
}

function troubleChild(p) {
  const list = store.troubleCards(p.id).filter((c) => item(c.id));
  return `<details class="fold sub-fold" data-key="tr-${p.id}"><summary>⚠️ Das klappt noch nicht <span class="small">· ${list.length || "nichts, prima!"}</span></summary>
    <p class="small">Aufgaben, die mindestens zweimal falsch waren. Sie kommen öfter dran (spätestens alle 2 Tage), bis sie dreimal hintereinander richtig waren.</p>
    ${list.length ? `<table class="words">
      <tr><th>Aufgabe</th><th>Lösung</th><th>falsch</th></tr>
      ${list.map((c) => {
        const it = item(c.id);
        const [a, b] = it.kind === "task" ? describe(it.q) : [it.en, it.de || ""];
        return `<tr><td>${esc(a)}</td><td>${esc(b)}</td><td>${c.wrong}×</td></tr>`;
      }).join("")}
    </table>` : ""}
  </details>`;
}

async function fillPhotos() {
  const box = $("photos");
  if (!box) return;
  const list = await photos.allPhotos();
  if (!$("photos")) return;
  if (!list.length) {
    box.innerHTML = `<p class="small">Noch keine Fotos.</p>`;
    return;
  }
  const label = { neu: "🆕 neu", ok: "✅ passt", nochmal: "🔁 nochmal" };
  box.innerHTML = list.map((f) => {
    const p = PROFILES.find((x) => x.id === f.pid);
    const url = URL.createObjectURL(f.blob);
    return `<div class="photo-item" data-id="${f.id}">
      <a href="${url}" target="_blank"><img src="${url}" alt="Foto"></a>
      <div class="photo-info">
        <b>${esc(p ? pname(p) : f.pid)}</b> · ${new Date(f.date).toLocaleString("de-DE", { dateStyle: "short", timeStyle: "short" })} · <span class="pstatus">${label[f.status] || ""}</span><br>
        <span class="small">${esc(f.unitTitle)}: ${esc(f.task)}</span>
        <div class="row left">
          <button class="wide-btn mini" data-act="ok">✅ Passt</button>
          <button class="wide-btn mini" data-act="nochmal">🔁 Nochmal</button>
          <button class="wide-btn mini danger" data-act="del">🗑️</button>
        </div>
      </div>
    </div>`;
  }).join("");
  box.querySelectorAll("[data-act]").forEach((b) =>
    b.addEventListener("click", async (e) => {
      const el = e.currentTarget.closest(".photo-item");
      const f = list.find((x) => x.id === +el.dataset.id);
      const act = e.currentTarget.dataset.act;
      if (act === "del") {
        if (!confirm("Foto löschen?")) return;
        await photos.deletePhoto(f.id);
        el.remove();
        return;
      }
      await photos.setStatus(f.id, act);
      store.setRedo(f.pid, f.taskId, act === "nochmal");
      store.save();
      el.querySelector(".pstatus").textContent = label[act];
    })
  );
}

// ---------- Auswertung: Durchgänge und schwierigste Aufgaben ----------
function lessonName(uid, n) {
  if (String(uid).startsWith("probe:")) {
    const st = content.subjects.flatMap((x) => x.stages).find((x) => x.id === uid.slice(6));
    return "📝 Probe " + (st ? st.title : "");
  }
  const u = unitById(uid);
  if (!u) return uid;
  const l = lessonsOf(u)[n];
  return `${u.title_de} · ${l ? l.title : n + 1}`;
}
const fmtWhen = (t) => new Date(t).toLocaleString("de-DE", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
const fmtDur = (sec) => (sec >= 60 ? Math.round(sec / 60) + " min" : sec + " s");
function evalChild(p) {
  const fmt = fmtWhen;
  const dur = fmtDur;
  const log = (store.profile(p.id).log || []).slice().sort((a, b) => b.at - a.at);
  const days = new Set(log.filter((x) => Date.now() - x.at < 7 * 86400000).map((x) => new Date(x.at).toDateString())).size;
  const week = log.filter((x) => Date.now() - x.at < 7 * 86400000);
  const avg = week.length ? Math.round(week.reduce((n, x) => n + x.pct, 0) / week.length) : null;
  const hard = Object.entries(store.profile(p.id).cards)
    .filter(([id, c]) => c.miss && item(id))
    .sort((a, b) => b[1].miss - a[1].miss)
    .slice(0, 10);
  return `<details class="fold sub-fold" data-key="ev-${p.id}"><summary>📊 Auswertung <span class="small">${week.length ? `· 7 Tage: ${week.length} Durchgänge an ${days} Tagen, ⌀ ${avg} %` : log.length ? `· 7 Tage keine, zuletzt ${new Date(log[0].at).toLocaleDateString("de-DE")}` : "· noch keine Durchgänge"}</span></summary>
    ${log.length ? `<table class="words eval"><tr><th>Wann</th><th>Lektion</th><th>Ergebnis</th><th>Fehl&shy;klicks</th><th>💎</th><th>Dauer</th></tr>
      ${log.slice(0, 15).map((x) => `<tr class="${x.ok ? "" : "fail"}"><td>${fmt(x.at)}</td><td>${esc(lessonName(x.u, x.n))}</td><td>${x.pct} % ${x.note ? `· Note ${x.note}` : x.ok ? "✓" : "✗"}</td><td>${x.wrong}</td><td>${x.dia === undefined ? "–" : x.dia}</td><td>${dur(x.sec)}</td></tr>`).join("")}
    </table>
    <p class="small">Ergebnis: Anteil der Aufgaben, die beim ersten Versuch richtig waren. Fehlklicks: jedes falsche Antippen, auch mehrere Versuche bei derselben Aufgabe und bei den Wiederholungen am Ende der Lektion. Darum können es mehr sein als Fehler. In der Probe ist jeder Fehlklick ein Fehler. 💎: in diesem Durchgang neu verdient (– bei Durchgängen vor Version 62).</p>` : ""}
    ${hard.length ? `<p class="small"><b>Am häufigsten falsch:</b></p><table class="words eval"><tr><th>Aufgabe</th><th>Richtig</th><th>Getippt</th><th>falsch</th></tr>
      ${hard.map(([id, c]) => {
        const it = item(id);
        const [a, b] = it.kind === "task" ? describe(it.q) : [it.en, it.de || ""];
        const picks = Object.entries(c.picks || {}).sort((x, y) => y[1] - x[1]).slice(0, 3).map(([k, v]) => `${esc(k)}${v > 1 ? ` (${v}×)` : ""}`).join(", ");
        return `<tr><td>${esc(a)}</td><td>${esc(b)}</td><td>${picks || "–"}</td><td>${c.miss}×</td></tr>`;
      }).join("")}</table>` : ""}
  </details>`;
}
function rewardsChild(p) {
  const pr = store.profile(p.id);
  return `<details class="fold sub-fold" data-key="rw-${p.id}"><summary>🎁 Extra-Belohnungen (einmalig) <span class="small">· ${store.zzEarned(p.id)} 💎 seit Kontostart</span></summary>
    <p class="small">Zockzeit für Diamanten stellst du unten bei „Zockzeit-Konto“ als Kurs ein. Hier nur einmalige Belohnungen wie „Eis essen“. Es zählen alle Diamanten seit Kontostart, auch schon eingetauschte.</p>
    ${pr.rewards.length ? `<table class="words eval"><tr><th>ab</th><th>Belohnung</th><th></th><th></th></tr>
      ${pr.rewards.map((r) => `<tr><td>${r.at} 💎</td><td>${esc(r.text)}</td><td>${pr.rewardsGot[r.id] ? `✅ ${new Date(pr.rewardsGot[r.id]).toLocaleDateString("de-DE")}` : ""}</td><td><button class="link-btn rw-del" data-p="${p.id}" data-id="${r.id}" aria-label="Löschen">✕</button></td></tr>`).join("")}
    </table>` : `<p class="small">Noch keine Belohnung festgelegt.</p>`}
    <div class="row rw-add"><input class="input rw-at" data-p="${p.id}" inputmode="numeric" placeholder="💎" maxlength="4"><input class="input rw-text" data-p="${p.id}" placeholder="z. B. 15 Minuten mehr Zockzeit" maxlength="120"><button class="wide-btn rw-btn" data-p="${p.id}">Hinzufügen</button></div>
  </details>`;
}
function gradesHtml() {
  return `<details class="psec" data-key="sec-grades"><summary><h3>📝 Notenspiegel für Proben</h3></summary>
    <p class="small">Eine Probe gibt es pro Klassenstufe eines Fachs, sobald ${PROBE_MIN_UNITS} Themen ganz geschafft sind: ${PROBE_SIZE} gemischte Aufgaben aus den geschafften Themen, ohne Hilfe. Ab so viel Prozent gibt es die Note. Voreinstellung ist ein in bayerischen Grundschulen häufiger Richtwert; jede Schule legt ihren eigenen fest.</p>
    <div class="grade-row">${store.gradeScale().map((v, i) => `<label>Note ${i + 1} ab<input class="input grade-in" data-i="${i}" inputmode="numeric" value="${v}" maxlength="3"> %</label>`).join("")}<label>Note 6 darunter</label></div>
    <button class="wide-btn" id="gradesave">Notenspiegel speichern</button>
  </details>`;
}

// Alles, was ein Kind betrifft, in einem Kasten
function childHtml(p) {
  const pr = store.profile(p.id);
  return `<details class="psec child-sec" data-key="kid-${p.id}"><summary><h3>${p.id === "entdecker" ? "👧" : "👦"} ${esc(pname(p))} <span class="small">${pr.name ? `· ${p.title} ` : ""}· ⭐ ${store.totalStars(p.id)} · 💎 ${store.zzDiamonds(p.id)} zum Tauschen</span></h3></summary>
    ${evalChild(p)}
    ${troubleChild(p)}
    ${rewardsChild(p)}
    <details class="fold sub-fold" data-key="set-${p.id}"><summary>⚙️ Einstellungen</summary>
      <div class="voice-row"><span>Name</span><input class="input name-input" data-p="${p.id}" value="${esc(pr.name || "")}" placeholder="${esc(p.title)}" maxlength="20" autocomplete="off"></div>
      <div class="voice-row"><span>🎯 Bestehen ab</span><select class="input pass-sel" data-p="${p.id}">
        ${[70, 80, 90, 100].map((v) => `<option value="${v}" ${store.passMark(p.id) === v ? "selected" : ""}>${v} %</option>`).join("")}
      </select></div>
      <div class="voice-row"><span>🔊 Vorlesen</span>${voiceSel(p)}</div>
      <p class="small">Bestehen: So viel muss beim ersten Versuch richtig sein, damit die nächste Lektion aufgeht. Vorlesen: <b>Vorlesen</b> liest jede neue Aufgabenstellung einmal vor, danach per 🔊. <b>Erst selbst lesen</b>: Der 🔊-Knopf geht erst nach ein paar Sekunden. <b>Aus</b>: keine deutsche Stimme.</p>
    </details>
    <details class="fold sub-fold" data-key="un-${p.id}"><summary>👁️ Freigeschaltet</summary>
      <p class="small">Was soll ${esc(pname(p))} sehen? Ausgeschaltetes verschwindet, der Fortschritt bleibt gespeichert.</p>
      ${content.subjects.map((sub) => `<details class="fold sub-fold" data-key="un-${p.id}-${sub.id}"><summary>${esc(sub.title)}${store.isEnabled(p.id, sub.id) ? "" : ` <span class="small">(aus)</span>`}</summary>
        <label class="field check subj"><input type="checkbox" class="en-box" data-p="${p.id}" data-id="${sub.id}" ${store.isEnabled(p.id, sub.id) ? "checked" : ""}> ${esc(sub.title)} anzeigen</label>
        ${sub.stages.map((st) => `
          <div class="unlock-topics">
            <label class="field check subj"><input type="checkbox" class="en-box" data-p="${p.id}" data-id="${st.id}" ${store.isEnabled(p.id, st.id, stageDefault(p.id, st)) ? "checked" : ""}> ${esc(st.title)}</label>
            <div class="unlock-topics">
              ${st.units.map((u) => `<label class="field check"><input type="checkbox" class="en-box" data-p="${p.id}" data-id="${u.id}" ${store.isEnabled(p.id, u.id) ? "checked" : ""}> ${esc(u.title_de)}</label>`).join("")}
            </div>
          </div>`).join("")}</details>`).join("")}
    </details>
  </details>`;
}
function voiceSel(p) {
  return `<select class="input voice-sel" data-p="${p.id}">
    ${[["auto", "Vorlesen"], ["selbst", "Erst selbst lesen"], ["aus", "Aus"]].map(([v, l]) => `<option value="${v}" ${voiceMode(p.id) === v ? "selected" : ""}>${l}</option>`).join("")}
  </select>`;
}

// Welche Kästen im Elternbereich offen sind, bleibt bis zum Schließen der App erhalten
const openFolds = new Set();
function rememberFolds() {
  app.querySelectorAll("details[data-key]").forEach((d) => {
    if (openFolds.has(d.dataset.key)) d.open = true;
    d.addEventListener("toggle", () => (d.open ? openFolds.add(d.dataset.key) : openFolds.delete(d.dataset.key)));
  });
}

function showParents(msg = "") {
  const v = voiceInfo();
  const saved = store.savedAt();
  render(`
    <div class="screen parents">
      <header class="bar">
        <button class="icon-btn back-btn" id="back" aria-label="Zurück"><span class="back-arrow">←</span> Zurück</button>
        <span class="who">Elternbereich</span>
      </header>
      ${msg ? `<p class="notice">${msg}</p>` : ""}
      ${content.errors.length ? `<section class="errors"><h3>⚠️ Probleme mit den Inhalten</h3><ul>${content.errors.map((e) => `<li>${esc(e)}</li>`).join("")}</ul></section>` : ""}
      ${PROFILES.map(childHtml).join("")}
      ${zz.parentsHtml()}
      <details class="psec" data-key="sec-2996"><summary><h3>Lernstand</h3></summary>
        <p class="small">Lernkartei: Jede Aufgabe wandert bei richtiger Antwort einen Kasten weiter (1 → 5), bei falscher zurück in Kasten 1. Eine Einheit ist geschafft 🏆, wenn alles mindestens in Kasten 3 ist. Fällig heute: ${PROFILES.map((p) => `${esc(pname(p))} ${store.dueCards(p.id).length}`).join(", ")}.</p>
        ${content.subjects.flatMap((s) => s.stages.map((st) => ({ s, st }))).map(({ s, st }) => `<details class="fold sub-fold" data-key="ls-${st.id}"><summary>${esc(s.title)} · ${esc(st.title)}</summary>
        ${st.units.map((u) => `
          <details class="unit-details">
            <summary>${esc(u.title_de)} <span class="small">${PROFILES.map((p) => {
              const n = boxCounts(p.id, u);
              const sure = n[3] + n[4] + n[5];
              return `${esc(pname(p))}: ${sure}/${unitIds(u).length} sicher${unitMastered(p.id, u) ? " 🏆" : ""}`;
            }).join(" · ")}</span></summary>
            ${unitTable(u)}
          </details>`).join("")}</details>`).join("")}
      </details>
      ${gradesHtml()}
      <details class="psec" data-key="sec-59838"><summary><h3>📷 Fotomappe</h3></summary>
        <p class="small">Fotos von Heft-Aufgaben. „Nochmal“ gibt die Aufgabe zurück: Sie kommt beim nächsten Üben im Fach wieder. Die Fotos liegen nur auf diesem Gerät und sind nicht in der Sicherungsdatei.</p>
        <div id="photos"><p class="small">Lade Fotos …</p></div>
      </details>
      ${cloud.configured() ? `<details class="psec" data-key="sec-cloud"><summary><h3>☁️ Online-Speicherung</h3></summary>
        <div id="cloudbox">${cloudHtml()}</div>
      </details>` : ""}
      <details class="psec" data-key="sec-94573"><summary><h3>Fortschritt sichern und laden</h3></summary>
        <p class="small">„Sichern“ erstellt eine Datei. Leg sie in OneDrive ab. Auf dem anderen Gerät „Laden“ tippen und die Datei aus OneDrive wählen.</p>
        <div class="row">
          <button class="wide-btn" id="export">💾 Sichern</button>
          <label class="wide-btn file-btn">📂 Laden<input type="file" id="import" accept=".json,application/json" hidden></label>
        </div>
        ${saved ? `<p class="small">Zuletzt gespeichert: ${new Date(saved).toLocaleString("de-DE")}</p>` : ""}
      </details>
      <details class="psec" data-key="sec-18526"><summary><h3>Stimme</h3></summary>
        <p class="small">${v.supported ? (v.british ? `Britische Stimme gefunden: ${esc(v.name)}` : "Keine britische Stimme gefunden. Bitte in den Android-Einstellungen unter „Sprachausgabe“ (Google) die Sprache „Englisch (Vereinigtes Königreich)“ herunterladen, dann funktioniert sie auch offline.") : "Dieses Gerät unterstützt keine Sprachausgabe."} Liegt für einen Inhalt eine Aufnahme im Ordner audio/en, wird stattdessen die Aufnahme abgespielt.</p>
        <button class="wide-btn" id="test">🔊 Stimme testen</button>
      </details>
      <details class="psec" data-key="sec-78279"><summary><h3>🧪 Testmodus</h3></summary>
        <p class="small">Zum Ausprobieren ohne den Fortschritt der Kinder zu verändern. Der Testmodus sieht alle Fächer und Stufen und hat einen eigenen Lernstand. Fällig im Test: ${store.dueCards(TEST_PROFILE.id).length}.</p>
        <div class="voice-row"><span>🔊 Vorlesen im Test</span>${voiceSel(TEST_PROFILE)}</div>
        <div class="row">
          <button class="wide-btn" id="testmode">🧪 Testmodus starten</button>
          <button class="wide-btn" id="testreset">Test-Fortschritt löschen</button>
        </div>
      </details>
      <details class="psec" data-key="sec-88268"><summary><h3>🔒 Eltern-Code</h3></summary>
        <p class="small">Der Code gilt nur auf diesem Gerät. Auf dem Handy legst du beim ersten Öffnen dort einen eigenen fest.</p>
        <button class="wide-btn" id="pinchange">Code ändern</button>
      </details>
      ${Object.keys(content.fotos || {}).length ? `<details class="psec" data-key="sec-fotos"><summary><h3>📷 Bildnachweis</h3></summary>
        <p class="small">Die Fotos in HSU stammen von Wikimedia Commons und stehen unter freien Lizenzen. Sie wurden verkleinert.</p>
        <ul class="credits">${Object.values(content.fotos).sort((a, b) => a.label.localeCompare(b.label, "de")).map((f) => `<li><b>${esc(f.label)}</b>: ${esc(f.artist || "unbekannt")}, <a href="${esc(f.licurl || f.page)}" target="_blank" rel="noopener">${esc(f.lic)}</a>, <a href="${esc(f.page)}" target="_blank" rel="noopener">Quelle</a></li>`).join("")}</ul>
      </details>` : ""}
      <details class="psec" data-key="sec-93725"><summary><h3>Zurücksetzen</h3></summary>
        <button class="wide-btn danger" id="reset">Gesamten Fortschritt löschen</button>
      </details>
      <p class="small center-text">Learnino Version ${APP_VERSION}</p>
    </div>`);
  $("back").onclick = showProfiles;
  rememberFolds();
  fillPhotos();
  wireCloud();
  zz.wireParents();
  on(".name-input", "change", (e) => {
    store.profile(e.target.dataset.p).name = e.target.value.trim();
    store.touchPrefs(e.target.dataset.p);
    store.save();
  });
  on(".rw-btn", "click", (e) => {
    const pid = e.currentTarget.dataset.p;
    const at = parseInt(app.querySelector(`.rw-at[data-p="${pid}"]`).value, 10);
    const text = app.querySelector(`.rw-text[data-p="${pid}"]`).value.trim();
    if (!(at > 0) || !text) return alert("Bitte Anzahl Diamanten und einen Text eingeben.");
    store.addReward(pid, at, text);
    store.save();
    showParents("✅ Belohnung gespeichert.");
  });
  on(".rw-del", "click", (e) => {
    if (!confirm("Diese Belohnung löschen?")) return;
    store.removeReward(e.currentTarget.dataset.p, e.currentTarget.dataset.id);
    store.save();
    showParents("Belohnung gelöscht.");
  });
  $("gradesave").onclick = () => {
    const v = [...app.querySelectorAll(".grade-in")].map((x) => parseInt(x.value, 10));
    if (v.some((x) => !(x >= 0 && x <= 100)) || v.some((x, i) => i && x >= v[i - 1])) return alert("Bitte Werte von 0 bis 100 eingeben, von Note 1 nach Note 5 absteigend.");
    store.setGradeScale(v);
    store.save();
    showParents("✅ Notenspiegel gespeichert.");
  };
  on(".pass-sel", "change", (e) => {
    store.setPassMark(e.target.dataset.p, e.target.value);
    store.save();
  });
  on(".voice-sel", "change", (e) => {
    store.profile(e.target.dataset.p).voice = e.target.value;
    store.touchPrefs(e.target.dataset.p);
    store.save();
  });
  on(".en-box", "change", (e) => {
    store.setEnabled(e.target.dataset.p, e.target.dataset.id, e.target.checked);
    store.save();
  });
  on("[data-say]", "click", (e) => play(item(e.currentTarget.dataset.say)));
  $("test").onclick = () => sayParts([["en", "Hello! My name is Learnino. Let's learn English!"]]);
  $("export").onclick = async () => {
    const file = store.exportFile();
    if (navigator.canShare && navigator.canShare({ files: [file] })) {
      try {
        await navigator.share({ files: [file], title: "Learnino Fortschritt" });
        return;
      } catch (e) {
        if (e.name === "AbortError") return;
      }
    }
    const a = document.createElement("a");
    a.href = URL.createObjectURL(file);
    a.download = file.name;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  };
  $("import").onchange = async (e) => {
    const f = e.target.files[0];
    if (!f) return;
    try {
      store.importData(await f.text());
      showParents("✅ Fortschritt geladen.");
    } catch (err) {
      showParents("⚠️ Diese Datei konnte nicht geladen werden (vielleicht von einer alten App-Version).");
    }
  };
  $("pinchange").onclick = () => showPinSetup(showParents, true);
  $("testmode").onclick = () => {
    current.profile = TEST_PROFILE.id;
    current.subject = null;
    showHome();
  };
  $("testreset").onclick = () => {
    store.resetProfile(TEST_PROFILE.id);
    showParents("Test-Fortschritt gelöscht.");
  };
  $("reset").onclick = () => {
    if (confirm("Wirklich den gesamten Fortschritt beider Kinder löschen?")) {
      store.resetAll();
      showParents("Fortschritt gelöscht.");
    }
  };
}

// ---------- Online-Speicherung (Elternbereich) ----------
function cloudStatusText() {
  const st = cloud.getStatus();
  if (st.state === "busy") return "Wird abgeglichen …";
  if (st.state === "offline") return "Kein Internet. Wird später abgeglichen.";
  if (st.state === "error") return "⚠️ Abgleich hat nicht geklappt: " + st.error;
  if (st.at) return "✅ Zuletzt abgeglichen: " + new Date(st.at).toLocaleString("de-DE", { dateStyle: "short", timeStyle: "short" });
  return "";
}

function cloudHtml(note = "") {
  if (cloud.loggedIn()) {
    return `<p class="small">Angemeldet als <b>${esc(cloud.email())}</b>. Der Lernstand beider Kinder gleicht sich automatisch ab, sobald Internet da ist. Die Fotos bleiben auf dem Gerät.</p>
      <p class="small" id="cloudstatus">${esc(cloudStatusText())}</p>
      <div class="row">
        <button class="wide-btn" id="cloudsync">🔄 Jetzt abgleichen</button>
        <button class="wide-btn" id="cloudout">Abmelden</button>
      </div>`;
  }
  const mail = cloud.email();
  return `<p class="small">Melde dich auf jedem Gerät einmal mit derselben E-Mail an. Danach gleicht sich der Lernstand automatisch ab.</p>
    ${note ? `<p class="notice">${esc(note)}</p>` : ""}
    <input class="input" id="cloudmail" type="email" placeholder="E-Mail" value="${esc(mail)}" autocomplete="email">
    <button class="wide-btn" id="cloudlink">📧 Anmelde-Link schicken</button>
    ${mail ? `<p class="small">E-Mail öffnen und auf den Link tippen. Steht in der E-Mail ein Zahlencode, kannst du ihn auch hier eingeben:</p>
    <div class="row"><input class="input" id="cloudcode" inputmode="numeric" placeholder="Code" autocomplete="one-time-code" maxlength="10"><button class="wide-btn" id="cloudverify">Anmelden</button></div>` : ""}`;
}

function wireCloud(note = "") {
  const box = $("cloudbox");
  if (!box) return;
  box.innerHTML = cloudHtml(note);
  const off = cloud.onChange(() => {
    if (!document.body.contains(box)) return off();
    const el = $("cloudstatus");
    if (el) el.textContent = cloudStatusText();
  });
  if ($("cloudsync")) $("cloudsync").onclick = () => cloud.sync().then((ok) => ok && showParents("✅ Online abgeglichen."));
  if ($("cloudout")) $("cloudout").onclick = () => {
    if (confirm("Abmelden? Der Lernstand bleibt auf diesem Gerät, wird aber nicht mehr abgeglichen.")) {
      cloud.logout();
      wireCloud();
    }
  };
  if ($("cloudlink")) $("cloudlink").onclick = async () => {
    const mail = $("cloudmail").value.trim();
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(mail)) return wireCloud("Bitte eine gültige E-Mail eingeben.");
    $("cloudlink").disabled = true;
    try {
      await cloud.sendLink(mail);
      wireCloud("E-Mail ist unterwegs. Bitte auf diesem Gerät öffnen und auf den Link tippen.");
    } catch (e) {
      wireCloud("Das hat nicht geklappt: " + e.message);
    }
  };
  if ($("cloudverify")) $("cloudverify").onclick = async () => {
    try {
      await cloud.verifyCode(cloud.email(), $("cloudcode").value.trim());
      showParents("✅ Angemeldet und abgeglichen.");
    } catch (e) {
      wireCloud("Code passt nicht: " + e.message);
    }
  };
}

// ---------- Start ----------
let updateWaiting = false;
if ("serviceWorker" in navigator && location.protocol !== "file:") {
  const hadController = !!navigator.serviceWorker.controller;
  let reloaded = false;
  // Sobald ein Update installiert ist, einmal neu laden, damit es sofort sichtbar ist
  // Nicht mitten in einer Lektion: dann erst beim nächsten Wechsel zur Profilauswahl
  navigator.serviceWorker.addEventListener("controllerchange", () => {
    if (!hadController || reloaded) return;
    if (!current.view || ["profiles", "home", "subjects"].includes(current.view)) {
      reloaded = true;
      location.reload();
    } else updateWaiting = true;
  });
  navigator.serviceWorker.register("sw.js", { updateViaCache: "none" }).then((reg) => reg.update()).catch(() => {});
}

app.innerHTML = `<div class="screen center"><h1 class="logo">Learnino</h1><p class="sub">Einen Moment…</p></div>`;
// Online-Abgleich: Anmelde-Link auswerten, dann beim Start einmal abgleichen
let loginNote = null;
if (cloud.configured()) {
  loginNote = cloud.handleRedirect();
  cloud.start();
}
// Startseite sofort zeigen und im Hintergrund abgleichen. Nur auf einem Gerät ohne Zockzeit-Konto
// (erster Start) auf den Abgleich warten: sonst würde das Konto mit dem leeren Gerätestand angelegt
// und überschriebe den richtigen Diamantenstand der anderen Geräte.
const needsCloud = () => PROFILES.some((p) => !store.zz(p.id).diaFrom);
loadContent()
  .then(() => {
    if (!cloud.loggedIn()) return null;
    const sync = cloud.sync();
    return needsCloud() ? Promise.race([sync, wait(4000)]) : null;
  })
  .then(() => {
    // Zockzeit-Konto starten: bisherige Diamanten zählen als eingetauscht (Start bei 0)
    let fresh = false;
    for (const p of PROFILES) if (!store.zz(p.id).diaFrom) (store.zzInit(p.id), (fresh = true));
    if (fresh) store.save();
    zz.recoverRun();
    zzmedia.cleanup();
    showProfiles();
    if (loginNote) toast(loginNote.ok ? "✅ " + loginNote.message + ". Der Lernstand wird jetzt online gespeichert." : "⚠️ Anmeldung fehlgeschlagen: " + loginNote.message);
  });

zz.init({ render, esc, $, on, pic, chime, pname, profiles: PROFILES, showProfiles, checkPin, showParents: (m) => showParents(m) });

// Neuer Stand von einem anderen Gerät: Übersichtsseiten gleich neu zeichnen (nicht mitten in einer Lektion)
cloud.onChange((st) => {
  if (st.state !== "ok" || !st.changed) return;
  if (current.view === "profiles") showProfiles();
  else if (current.view === "home") showHome();
  else if (current.view === "subjects") showHome();
  else zz.refresh();
});

function toast(text) {
  const el = document.createElement("div");
  el.className = "toast";
  el.textContent = text;
  document.body.appendChild(el);
  setTimeout(() => el.remove(), 6000);
}
