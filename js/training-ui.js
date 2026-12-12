/* Training tab: today, this week, current block, weigh-ins, settings. */
import { getSettings, saveSettings } from './settings.js';
import { blockForDate, sessionsForDate, weekOf, adjustForVerdict, conflicts, weightTrend } from './training.js';
import { todaySydney, toDays, addDays, formatShort, DAY_KEYS } from './dates.js';

const WEIGH_KEY = 'lifeos_weighins';
const DAY_NAMES = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
const BORDER = { boxing: 'border-rose-400', lift: 'border-cyan-400', run: 'border-amber-400', swim: 'border-sky-400', mobility: 'border-slate-500', test: 'border-purple-400', race: 'border-purple-400' };
const PILL = {
  green: 'bg-emerald-500/10 text-emerald-300 border-emerald-500/40',
  amber: 'bg-amber-500/10 text-amber-300 border-amber-500/40',
  red: 'bg-rose-500/10 text-rose-300 border-rose-500/40',
};

let program = null, root = null, verdict = { level: 'unknown', title: '', reason: '' };

const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const fmtTime = t => { const [h, m] = t.split(':').map(Number); return `${((h + 11) % 12) + 1}:${String(m).padStart(2, '0')} ${h < 12 ? 'am' : 'pm'}`; };
const readWeighIns = () => { try { return JSON.parse(localStorage.getItem(WEIGH_KEY) || '[]'); } catch { return []; } };

function sessionCard(s, settings) {
  const clash = conflicts(s, settings);
  const body = s.exercises
    ? `<ul class="mt-2 space-y-1 text-xs text-slate-300">${s.exercises.map(e => `<li class="flex justify-between gap-3"><span>${esc(e.name)}</span><span class="mono text-slate-400 whitespace-nowrap">${e.sets} × ${esc(e.reps)}</span></li>`).join('')}</ul>
       <p class="mt-2 text-[11px] text-slate-400">Stop each set with ${esc(s.rir)} rep${s.rir === '1' ? '' : 's'} left in the tank.</p>`
    : `<ul class="mt-2 space-y-1 text-xs text-slate-300 list-disc pl-4">${(s.details || []).map(d => `<li>${esc(d)}</li>`).join('')}</ul>`;
  return `<details class="rounded-xl bg-white/[0.03] border border-white/5 border-l-4 ${BORDER[s.type] || 'border-slate-500'} p-3.5" ${s.adjusted ? 'open' : ''}>
    <summary class="cursor-pointer list-none flex items-start justify-between gap-3">
      <div><div class="text-sm font-bold text-white">${esc(s.title)}${s.optional ? ' <span class="text-[10px] text-slate-400 font-normal">optional</span>' : ''}</div>
        <div class="text-xs text-slate-400 mt-0.5">${fmtTime(s.time)}${s.place ? ' · ' + esc(s.place) : ''}</div></div>
      <span class="text-[11px] text-slate-500 whitespace-nowrap">${s.exercises || (s.details || []).length ? 'Details' : ''}</span>
    </summary>
    ${s.planned ? `<p class="mt-2 text-[11px] text-amber-300">Adjusted for today. Planned: ${esc(s.planned.title)}.</p>` : ''}
    ${clash ? `<p class="mt-2 text-[11px] text-rose-300">${esc(clash)} Move this session.</p>` : ''}
    ${body}
  </details>`;
}

function weighChart(entries, settings) {
  const e = [...entries].sort((a, b) => a.date.localeCompare(b.date)).slice(-30);
  if (e.length < 2) return '<p class="text-xs text-slate-400 py-6 text-center border border-dashed border-white/10 rounded-xl">Log two weigh-ins to see your trend.</p>';
  const W = 320, H = 140, pl = 30, pr = 8, pt = 10, pb = 22;
  const d0 = toDays(e[0].date), d1 = Math.max(toDays(e[e.length - 1].date), d0 + 14);
  const kgs = e.map(x => x.kg), lo = Math.min(...kgs) - 1, hi = Math.max(...kgs, e[0].kg + 0.35 * ((d1 - d0) / 7)) + 1;
  const X = d => pl + ((d - d0) / (d1 - d0)) * (W - pl - pr), Y = k => pt + (1 - (k - lo) / (hi - lo)) * (H - pt - pb);
  const bandLo = k => e[0].kg + 0.2 * ((k - d0) / 7), bandHi = k => e[0].kg + 0.35 * ((k - d0) / 7);
  const band = `M${X(d0)},${Y(bandHi(d0))}L${X(d1)},${Y(bandHi(d1))}L${X(d1)},${Y(bandLo(d1))}L${X(d0)},${Y(bandLo(d0))}Z`;
  const line = e.map((x, i) => `${i ? 'L' : 'M'}${X(toDays(x.date))},${Y(x.kg)}`).join('');
  const dots = e.map(x => `<circle cx="${X(toDays(x.date))}" cy="${Y(x.kg)}" r="3.5" fill="#22d3ee" stroke="#0a0d14" stroke-width="2"><title>${formatShort(x.date)}: ${x.kg} kg</title></circle>`).join('');
  const ticks = [Math.ceil(lo), Math.round((lo + hi) / 2), Math.floor(hi)].map(k => `<text x="${pl - 4}" y="${Y(k) + 3}" font-size="10" fill="#6b7587" text-anchor="end">${k}</text>`).join('');
  return `<svg viewBox="0 0 ${W} ${H}" class="w-full" role="img" aria-label="Weight over time against the 0.2 to 0.35 kg a week target band">
    <path d="${band}" fill="#22d3ee" fill-opacity="0.10"/>${ticks}
    <path d="${line}" fill="none" stroke="#22d3ee" stroke-width="2" stroke-linejoin="round"/>${dots}
    <text x="${pl}" y="${H - 5}" font-size="10" fill="#6b7587">${formatShort(e[0].date)}</text>
    <text x="${W - pr}" y="${H - 5}" font-size="10" fill="#6b7587" text-anchor="end">${formatShort(e[e.length - 1].date)}</text></svg>
    <p class="text-[11px] text-slate-500 mt-1">Shaded band: gaining 0.2–0.35 kg a week from your first weigh-in.</p>`;
}

function render() {
  if (!program || !root) return;
  const settings = getSettings(), today = todaySydney();
  const before = today < program.start, after = today > program.end;
  const viewDate = before ? program.start : today;
  const block = blockForDate(viewDate, program, settings);
  const level = verdict.level;
  const todays = before || after ? [] : sessionsForDate(today, program, settings).map(s => adjustForVerdict(s, level));
  const wk = weekOf(viewDate, program, settings);
  const weigh = readWeighIns(), trend = weightTrend(weigh);
  const daysToStart = toDays(program.start) - toDays(today);

  const heading = before ? `Starts ${formatShort(program.start)} (in ${daysToStart} day${daysToStart === 1 ? '' : 's'})`
    : after ? 'Programme complete' : `${esc(block.name)}`;
  const sub = before ? 'Week 1 is shown below so you can plan around it.'
    : after ? 'Next: buy a road bike and start the 70.3 build.' : `${esc(block.focus)}`;
  const nutrition = block ? esc(block.nutrition.replace('{protein}', settings.proteinTarget)) : '';

  const verdictHtml = level === 'amber' || level === 'red' || level === 'green'
    ? `<div class="inline-flex items-center gap-2 px-3 py-1 rounded-full border text-xs font-bold ${PILL[level]}">${esc(verdict.title)}</div><span class="text-xs text-slate-400 ml-2">${esc(verdict.reason)}</span>` : '';

  root.innerHTML = `
    <div class="glass rounded-2xl p-5">
      <div class="text-xs text-slate-400">Current block</div>
      <h3 class="text-lg font-bold text-white mt-0.5">${heading}</h3>
      <p class="text-sm text-slate-300 mt-1">${sub}</p>
      ${block ? `<p class="text-xs text-slate-400 mt-2">${formatShort(block.start)} to ${formatShort(block.end)}</p><p class="text-xs text-cyan-200 mt-2">${nutrition}</p>` : ''}
    </div>

    <div class="glass rounded-2xl p-5">
      <div class="flex items-center justify-between flex-wrap gap-2"><h3 class="text-base font-bold text-white">Today, ${formatShort(today)}</h3><div>${verdictHtml}</div></div>
      <div class="mt-4 space-y-3">${
        before ? '<p class="text-sm text-slate-300">Rest until the programme starts. Use the time to book your first classes.</p>'
        : after ? '<p class="text-sm text-slate-300">No sessions scheduled.</p>'
        : todays.length ? todays.map(s => sessionCard(s, settings)).join('') : '<p class="text-sm text-slate-300">Rest day. Eat, sleep, and stay off your feet where you can.</p>'}</div>
    </div>

    <div class="glass rounded-2xl p-5">
      <h3 class="text-base font-bold text-white">${before ? 'Week 1' : 'This week'}</h3>
      <div class="mt-3 divide-y divide-white/5">${wk.days.map((ss, i) => {
        const date = addDays(wk.weekStart, i), isToday = date === today;
        return `<div class="flex gap-3 py-2.5 ${isToday ? 'bg-cyan-500/5 -mx-2 px-2 rounded-lg' : ''}">
          <div class="w-14 shrink-0 text-xs ${isToday ? 'text-cyan-300 font-bold' : 'text-slate-400'}">${DAY_NAMES[i].slice(0, 3)}<div class="text-[10px] text-slate-500">${formatShort(date).split(' ').slice(1).join(' ')}</div></div>
          <div class="text-xs text-slate-200 space-y-0.5">${ss.length ? ss.map(s => `<div>${fmtTime(s.time)} ${esc(s.title)}</div>`).join('') : '<span class="text-slate-500">Rest</span>'}</div></div>`;
      }).join('')}</div>
    </div>

    <div class="glass rounded-2xl p-5">
      <h3 class="text-base font-bold text-white">Weight</h3>
      <p class="text-xs text-slate-400 mt-1">${trend.avg7 === null ? 'No weigh-ins yet. Weigh yourself first thing, after the toilet, a few mornings a week.'
        : `7-day average <strong class="text-white">${trend.avg7.toFixed(1)} kg</strong> of ${settings.targetWeightKg} kg${trend.perWeek === null ? '' : `, changing <strong class="text-white">${trend.perWeek >= 0 ? '+' : ''}${trend.perWeek.toFixed(2)} kg a week</strong> (target +0.2 to +0.35)`}.`}</p>
      <form data-form="weighin" class="mt-3 flex flex-wrap items-end gap-3">
        <label class="text-xs text-slate-300">Weight (kg)<input name="kg" type="number" step="0.1" min="40" max="200" required class="block mt-1 w-28 bg-black/50 border border-white/10 rounded-lg px-3 py-2 text-white text-sm"></label>
        <label class="text-xs text-slate-300">Date<input name="date" type="date" value="${today}" required class="block mt-1 bg-black/50 border border-white/10 rounded-lg px-3 py-2 text-white text-sm"></label>
        <button class="px-4 py-2 rounded-lg bg-cyan-500/20 hover:bg-cyan-500/30 text-cyan-300 font-bold text-sm border border-cyan-500/30">Save weigh-in</button>
      </form>
      <div class="mt-4">${weighChart(weigh, settings)}</div>
      ${weigh.length ? `<details class="mt-3"><summary class="text-xs text-slate-400 cursor-pointer">Show as table</summary><table class="mt-2 text-xs text-slate-300 w-full">${[...weigh].sort((a, b) => b.date.localeCompare(a.date)).slice(0, 12).map(w => `<tr><td class="py-0.5">${formatShort(w.date)}</td><td class="mono text-right">${w.kg} kg</td></tr>`).join('')}</table></details>` : ''}
    </div>

    <details class="glass rounded-2xl p-5">
      <summary class="cursor-pointer text-base font-bold text-white list-none">Settings</summary>
      <form data-form="settings" class="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs text-slate-300">
        <label>Ramadan starts<input name="ramadanStart" type="date" value="${settings.ramadanStart}" class="block mt-1 w-full bg-black/50 border border-white/10 rounded-lg px-3 py-2 text-white text-sm"></label>
        <label>Ramadan ends<input name="ramadanEnd" type="date" value="${settings.ramadanEnd}" class="block mt-1 w-full bg-black/50 border border-white/10 rounded-lg px-3 py-2 text-white text-sm"></label>
        <label>Protein target (g a day)<input name="proteinTarget" type="number" min="80" max="300" value="${settings.proteinTarget}" class="block mt-1 w-full bg-black/50 border border-white/10 rounded-lg px-3 py-2 text-white text-sm"></label>
        <label>Target weight (kg)<input name="targetWeightKg" type="number" step="0.5" min="50" max="150" value="${settings.targetWeightKg}" class="block mt-1 w-full bg-black/50 border border-white/10 rounded-lg px-3 py-2 text-white text-sm"></label>
        <label class="sm:col-span-2">Gym for evening lifts<input name="gym" type="text" value="${esc(settings.gym)}" placeholder="e.g. Gunyama Park gym" class="block mt-1 w-full bg-black/50 border border-white/10 rounded-lg px-3 py-2 text-white text-sm"></label>
        <div class="sm:col-span-2"><button class="px-4 py-2 rounded-lg bg-cyan-500/20 hover:bg-cyan-500/30 text-cyan-300 font-bold text-sm border border-cyan-500/30">Save settings</button></div>
      </form>
      <div class="mt-5 border-t border-white/5 pt-4">
        <div class="text-sm font-semibold text-white">Study times (sessions that clash get flagged)</div>
        <ul class="mt-2 space-y-1.5">${(settings.studyBlocks || []).map((b, i) => `<li class="flex items-center justify-between text-xs text-slate-200"><span>${DAY_NAMES[b.day]} ${fmtTime(b.start)} to ${fmtTime(b.end)}</span><button data-t-action="removeStudy" data-i="${i}" class="px-2 py-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-300">Remove</button></li>`).join('') || '<li class="text-xs text-slate-500">None added yet.</li>'}</ul>
        <form data-form="study" class="mt-3 flex flex-wrap items-end gap-3 text-xs text-slate-300">
          <label>Day<select name="day" class="block mt-1 bg-black/50 border border-white/10 rounded-lg px-3 py-2 text-white text-sm">${DAY_NAMES.map((n, i) => `<option value="${i}">${n}</option>`).join('')}</select></label>
          <label>From<input name="start" type="time" value="19:00" required class="block mt-1 bg-black/50 border border-white/10 rounded-lg px-3 py-2 text-white text-sm"></label>
          <label>To<input name="end" type="time" value="21:00" required class="block mt-1 bg-black/50 border border-white/10 rounded-lg px-3 py-2 text-white text-sm"></label>
          <button class="px-4 py-2 rounded-lg bg-cyan-500/20 hover:bg-cyan-500/30 text-cyan-300 font-bold text-sm border border-cyan-500/30">Add study time</button>
        </form>
      </div>
    </details>`;

  const line = document.getElementById('today-line');
  if (line) {
    line.textContent = before ? `Training starts ${formatShort(program.start)}, in ${daysToStart} day${daysToStart === 1 ? '' : 's'}.`
      : after ? 'Programme complete.'
      : todays.length ? 'Today: ' + todays.map(s => `${s.title} ${fmtTime(s.time)}`).join(', then ') : 'Today: rest day.';
  }
}

function onSubmit(e) {
  const form = e.target.closest('form[data-form]');
  if (!form) return;
  e.preventDefault();
  const f = new FormData(form), kind = form.dataset.form, s = getSettings();
  if (kind === 'weighin') {
    const kg = Number(f.get('kg')); if (!Number.isFinite(kg)) return;
    const date = f.get('date'); const all = readWeighIns().filter(w => w.date !== date);
    all.push({ date, kg }); localStorage.setItem(WEIGH_KEY, JSON.stringify(all));
  } else if (kind === 'settings') {
    saveSettings({ ...s, ramadanStart: f.get('ramadanStart') || s.ramadanStart, ramadanEnd: f.get('ramadanEnd') || s.ramadanEnd,
      proteinTarget: Number(f.get('proteinTarget')) || s.proteinTarget, targetWeightKg: Number(f.get('targetWeightKg')) || s.targetWeightKg, gym: String(f.get('gym') || '').trim() });
  } else if (kind === 'study') {
    if (f.get('end') <= f.get('start')) return alert('The end time must be after the start time.');
    saveSettings({ ...s, studyBlocks: [...s.studyBlocks, { day: Number(f.get('day')), start: f.get('start'), end: f.get('end') }] });
  }
  render();
}

function onClick(e) {
  const btn = e.target.closest('[data-t-action="removeStudy"]');
  if (!btn) return;
  const s = getSettings();
  saveSettings({ ...s, studyBlocks: s.studyBlocks.filter((_, i) => i !== Number(btn.dataset.i)) });
  render();
}

export async function mountTraining(el) {
  root = el;
  root.addEventListener('submit', onSubmit);
  root.addEventListener('click', onClick);
  try { program = await (await fetch('data/program.json')).json(); } catch { root.innerHTML = '<div class="glass rounded-2xl p-5 text-sm text-slate-300">Couldn’t load the training programme. Check your connection and reload.</div>'; return; }
  render();
}

export function setVerdict(v) { verdict = v; render(); }
