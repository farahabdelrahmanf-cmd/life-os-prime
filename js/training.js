/* Training programme logic. Pure functions over data/program.json and the user's settings. */
import { addDays, toDays, weekdayIndex, mondayOf, DAY_KEYS, toMinutes } from './dates.js';

const resolveToken = (tok, settings) => {
  const m = /^@(\w+)([+-]\d+)?$/.exec(tok);
  if (!m) return tok;
  const base = settings[m[1]];
  return m[2] ? addDays(base, Number(m[2])) : base;
};

export function resolveBlocks(program, settings) {
  return program.blocks.map(b => ({ ...b, start: resolveToken(b.start, settings), end: resolveToken(b.end, settings) }));
}

export function blockForDate(iso, program, settings) {
  if (iso < program.start || iso > program.end) return null;
  return resolveBlocks(program, settings).find(b => iso >= b.start && iso <= b.end) || null;
}

function catalogue(id, program) {
  const def = program.sessions[id];
  if (!def) throw new Error(`Unknown session ${id}`);
  const { extends: parent, ...own } = def;
  return { id, ...(parent ? catalogue(parent, program) : {}), ...own, id };
}

/** "1–2" + 1 -> "2–3", "3" + 1 -> "4" */
export const bumpRir = (rir, n = 1) => String(rir).replace(/\d+/g, d => String(Number(d) + n));

function applyBlock(session, block, iso, program) {
  const deload = (block.deloads || []).some(d => iso >= d.start && iso <= d.end);
  let s = { ...session, day: weekdayIndex(iso), date: iso };
  if (s.type === 'run' && s.quality && deload) {
    s = { ...catalogue('easyRun', program), time: s.time, day: s.day, date: iso };
  }
  if (s.type === 'lift') {
    const delta = deload ? -1 : (s.muscle === 'upper' ? block.upperSets : block.lowerSets);
    s.exercises = s.exercises.map(e => ({ ...e, sets: Math.max(1, e.sets + delta) }));
    s.rir = deload ? '4' : bumpRir(block.rir, s.rirBonus || 0);
  }
  return s;
}

export function sessionsForDate(iso, program, settings) {
  const block = blockForDate(iso, program, settings);
  if (!block) return [];
  const week = program.weeks[block.week];
  const weekIdx = Math.round((toDays(mondayOf(iso)) - toDays(mondayOf(block.start))) / 7);
  const ids = (week[DAY_KEYS[weekdayIndex(iso)]] || [])
    .map(id => (id === '@rotation' ? (block.rotation.length ? block.rotation[weekIdx % block.rotation.length] : null) : id))
    .filter(Boolean);
  let out = ids.map(id => applyBlock(catalogue(id, program), block, iso, program));
  for (const ev of program.events || []) {
    if (ev.date !== iso) continue;
    if (ev.replaceType) out = out.filter(s => s.type !== ev.replaceType);
    out.push({ ...catalogue(ev.session, program), day: weekdayIndex(iso), date: iso });
  }
  return out.sort((a, b) => a.time.localeCompare(b.time));
}

export function weekOf(iso, program, settings) {
  const weekStart = mondayOf(iso);
  return { weekStart, days: Array.from({ length: 7 }, (_, i) => sessionsForDate(addDays(weekStart, i), program, settings)) };
}

/** Make a planned session fit today's recovery verdict ('green' | 'amber' | 'red' | 'unknown'). */
export function adjustForVerdict(session, level) {
  if (level !== 'amber' && level !== 'red') return session;
  const planned = { title: session.title, type: session.type };
  if (level === 'red') {
    if (session.type === 'mobility') return session;
    return { id: 'rest', type: 'mobility', day: session.day, date: session.date, time: '09:00', durationMin: 20,
      title: 'Rest or 20 min walk', place: '', details: ['Recovery does more for you today than a session would.'], planned, adjusted: true };
  }
  if (session.type === 'run' && session.quality) {
    return { ...session, quality: false, title: 'Easy run 30 min', durationMin: 30, details: ['Conversational pace. No intervals today.'], planned, adjusted: true };
  }
  if (session.type === 'lift') {
    return { ...session, exercises: session.exercises.map(e => ({ ...e, sets: Math.max(1, e.sets - 1) })), rir: bumpRir(session.rir, 1), planned, adjusted: true };
  }
  if (session.type === 'boxing') {
    return { ...session, title: 'Boxing: technique and pads only', details: ['No sparring and no hard rounds today.'], planned, adjusted: true };
  }
  return session;
}

export function conflicts(session, settings) {
  const start = toMinutes(session.time);
  const end = start + (session.durationMin || 60);
  for (const b of settings.studyBlocks || []) {
    if (b.day !== session.day) continue;
    if (start < toMinutes(b.end) && toMinutes(b.start) < end) return `Clashes with study ${b.start}–${b.end}.`;
  }
  return null;
}

/** avg7 = mean of readings in the 7 days up to the latest; perWeek = least-squares slope over the last 8 weeks. */
export function weightTrend(entries) {
  const e = [...(entries || [])].filter(x => Number.isFinite(x.kg)).sort((a, b) => a.date.localeCompare(b.date));
  if (!e.length) return { avg7: null, perWeek: null };
  const last = toDays(e[e.length - 1].date);
  const recent = e.filter(x => last - toDays(x.date) <= 6);
  const avg7 = recent.reduce((t, x) => t + x.kg, 0) / recent.length;
  const win = e.filter(x => last - toDays(x.date) <= 56);
  const span = toDays(win[win.length - 1].date) - toDays(win[0].date);
  if (win.length < 2 || span < 5) return { avg7, perWeek: null };
  const xs = win.map(x => toDays(x.date)), mx = xs.reduce((a, b) => a + b, 0) / xs.length, my = win.reduce((a, x) => a + x.kg, 0) / win.length;
  const slope = xs.reduce((t, x, i) => t + (x - mx) * (win[i].kg - my), 0) / xs.reduce((t, x) => t + (x - mx) ** 2, 0);
  return { avg7, perWeek: slope * 7 };
}
