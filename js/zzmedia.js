// Zockzeit: Mikrofon (hört, ob Klavier gespielt wird), Hörproben und Notenblatt-Fotos.
// Alles bleibt nur auf diesem Gerät (IndexedDB), wird nicht hochgeladen und ist nicht in der Sicherungsdatei.
// Die Tonerkennung läuft ganz auf dem Gerät: Es wird nur die Lautstärke und ob es nach Tönen
// (statt nach Rauschen) klingt ausgewertet.

import { shrink as shrinkPhoto } from "./photos.js";

const DB = "learnino-zockzeit";
const STORE = "media";
let dbP = null;
function db() {
  if (!dbP) {
    dbP = new Promise((resolve, reject) => {
      const req = indexedDB.open(DB, 1);
      req.onupgradeneeded = () => {
        const s = req.result.createObjectStore(STORE, { keyPath: "id", autoIncrement: true });
        s.createIndex("run", "run");
        s.createIndex("song", "song");
      };
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => reject(req.error);
    });
  }
  return dbP;
}
async function req(mode, fn) {
  try {
    const d = await db();
    return await new Promise((resolve, reject) => {
      const t = d.transaction(STORE, mode);
      const r = fn(t.objectStore(STORE));
      t.oncomplete = () => resolve(r && "result" in r ? r.result : undefined);
      t.onerror = () => reject(t.error);
    });
  } catch (e) {
    return undefined;
  }
}

export const shrink = (f) => shrinkPhoto(f, 1600);
export function add(entry) {
  return req("readwrite", (s) => s.add({ ...entry, date: new Date().toISOString() }));
}
export async function forRun(run) {
  return (await req("readonly", (s) => s.index("run").getAll(run))) || [];
}
export async function forSong(song) {
  return ((await req("readonly", (s) => s.index("song").getAll(song))) || []).sort((a, b) => b.date.localeCompare(a.date));
}
export async function removeRun(run) {
  for (const m of await forRun(run)) await req("readwrite", (s) => s.delete(m.id));
}
// Hörproben vom Klavier nach 30 Tagen löschen (Lieder-Aufnahmen und Notenblätter bleiben)
export async function cleanup() {
  const all = (await req("readonly", (s) => s.getAll())) || [];
  const old = Date.now() - 30 * 86400000;
  for (const m of all) if (!m.song && new Date(m.date).getTime() < old) await req("readwrite", (s) => s.delete(m.id));
}
let playing = null;
export async function play(id) {
  const m = await req("readonly", (s) => s.get(id));
  if (!m) return;
  if (playing) playing.pause();
  playing = new Audio(URL.createObjectURL(m.blob));
  playing.play().catch(() => {});
}

function getStream() {
  return navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false } });
}
const thrOf = (sens) => -25 - Number(sens) * 0.4; // 0 = unempfindlich (-25 dB), 100 = sehr empfindlich (-65 dB)

// Mikrofon öffnen. level() → { v: 0..1 für die Anzeige, on: klingt nach Tönen über der Schwelle }
export async function listen(sens = 50) {
  if (!navigator.mediaDevices?.getUserMedia) return null;
  let stream;
  try {
    stream = await getStream();
  } catch (e) {
    return null;
  }
  const AC = window.AudioContext || window.webkitAudioContext;
  const ac = new AC();
  try {
    await ac.resume();
  } catch (e) {
    /* egal */
  }
  const src = ac.createMediaStreamSource(stream);
  const an = ac.createAnalyser();
  an.fftSize = 2048;
  src.connect(an);
  const time = new Float32Array(an.fftSize);
  const freq = new Float32Array(an.frequencyBinCount);
  let thr = thrOf(sens);
  const binHz = ac.sampleRate / an.fftSize;
  const lo = Math.floor(60 / binHz);
  const hi = Math.floor(4200 / binHz);
  return {
    setSens(s) {
      thr = thrOf(s);
    },
    line: () => (thr + 80) / 80,
    level() {
      an.getFloatTimeDomainData(time);
      let sum = 0;
      for (const x of time) sum += x * x;
      const db = 10 * Math.log10(sum / time.length + 1e-12);
      // Spektrale Flachheit: Töne haben einzelne Spitzen (klein), Rauschen ist flach (nahe 1)
      an.getFloatFrequencyData(freq);
      let lg = 0;
      let ar = 0;
      let n = 0;
      for (let i = lo; i < hi; i++) {
        const p = Math.pow(10, freq[i] / 10);
        lg += Math.log(p + 1e-20);
        ar += p;
        n++;
      }
      const flat = Math.exp(lg / n) / (ar / n + 1e-20);
      return { v: Math.max(0, (db + 80) / 80), on: db > thr && flat < 0.3, db, flat };
    },
    // Kurze Hörprobe aus demselben Mikrofon
    sample(ms) {
      return new Promise((resolve) => {
        if (!window.MediaRecorder) return resolve(null);
        try {
          const rec = new MediaRecorder(stream);
          const chunks = [];
          rec.ondataavailable = (e) => e.data.size && chunks.push(e.data);
          rec.onstop = () => resolve(chunks.length ? new Blob(chunks, { type: rec.mimeType }) : null);
          rec.start();
          setTimeout(() => rec.state !== "inactive" && rec.stop(), ms);
        } catch (e) {
          resolve(null);
        }
      });
    },
    stop() {
      try {
        stream.getTracks().forEach((t) => t.stop());
        ac.close();
      } catch (e) {
        /* egal */
      }
    }
  };
}

// Aufnahme bis Stopp (höchstens maxMs), z. B. ein selbst komponiertes Lied vorspielen
// Fragt einmal nach dem Mikrofon (damit die Abfrage nicht mitten im Vorlesen kommt). true = erlaubt
export async function askMic() {
  if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) return false;
  try {
    const s = await getStream();
    s.getTracks().forEach((t) => t.stop());
    return true;
  } catch (e) {
    return false;
  }
}
export async function recordUntil(maxMs, onEnd) {
  if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) return null;
  let stream;
  try {
    stream = await getStream();
  } catch (e) {
    return null;
  }
  const rec = new MediaRecorder(stream);
  const chunks = [];
  rec.ondataavailable = (e) => e.data.size && chunks.push(e.data);
  const result = new Promise((resolve) => {
    rec.onstop = () => {
      stream.getTracks().forEach((t) => t.stop());
      onEnd && onEnd();
      resolve(chunks.length ? new Blob(chunks, { type: rec.mimeType }) : null);
    };
  });
  rec.start();
  const t = setTimeout(() => rec.state !== "inactive" && rec.stop(), maxMs);
  return {
    stop: () => {
      clearTimeout(t);
      if (rec.state !== "inactive") rec.stop();
    },
    result
  };
}
