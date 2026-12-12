import { readinessVerdict } from './readiness.js';
import { initHeart } from './heart3d.js';
/* LIFE OS vitals hero: heartbeat, ECG, gauges, charts. Data shape: see garmin_data.json */
  /* ---------- VITALS HERO ---------- */
      const REDUCED = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const HEART = '#ff2e4d';
    const NS = 'http://www.w3.org/2000/svg';
    let bpm = 60, vitalsData = null;

    const el = (tag, attrs = {}, parent) => {
      const n = document.createElementNS(NS, tag);
      for (const k in attrs) n.setAttribute(k, attrs[k]);
      if (parent) parent.appendChild(n);
      return n;
    };
    const fmtDur = s => { if (!s) return null; const h = Math.floor(s / 3600), m = Math.round((s % 3600) / 60); return h ? `${h}h ${m}m` : `${m}m`; };
    const title = s => s ? String(s).toLowerCase().replace(/_/g, ' ').replace(/^\w/, c => c.toUpperCase()) : null;
    const fmtClock = mins => { const h = Math.floor(mins / 60), m = mins % 60, ap = h < 12 ? 'am' : 'pm', h12 = ((h + 11) % 12) + 1; return `${h12}:${String(m).padStart(2, '0')} ${ap}`; };
    const dayName = iso => new Date(iso + 'T12:00:00').toLocaleDateString('en-AU', { weekday: 'short', day: 'numeric', month: 'short' });

    /* ----- Heartbeat + ECG monitor ----- */
    // One PQRST complex, t in seconds from start of the beat. R peak at 0.20 s.
    const pqrst = t => {
      const g = (mu, sd, a) => a * Math.exp(-((t - mu) ** 2) / (2 * sd * sd));
      return g(0.08, 0.025, 0.12) + g(0.17, 0.008, -0.12) + g(0.20, 0.010, 1) + g(0.23, 0.010, -0.28) + g(0.42, 0.045, 0.24);
    };
    const R_AT = 0.20;

    export function startMonitor() {
      const canvas = document.getElementById('ecg');
      const heart = document.getElementById('heart');
      const heart3d = initHeart(document.getElementById('heart3d'), { still: REDUCED });
      if (heart3d) heart.classList.add('has3d');
      if (!canvas || !heart) return;
      const ctx = canvas.getContext('2d');
      let W = 0, H = 0, dpr = 1;
      const resize = () => {
        dpr = Math.min(window.devicePixelRatio || 1, 2);
        W = canvas.clientWidth; H = canvas.clientHeight;
        canvas.width = W * dpr; canvas.height = H * dpr;
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      };
      resize();
      window.addEventListener('resize', resize);

      const baseY = () => H * 0.42, amp = () => Math.min(H * 0.30, 110);
      const style = () => { ctx.strokeStyle = HEART; ctx.lineWidth = 2; ctx.lineJoin = 'round'; ctx.shadowColor = HEART; ctx.shadowBlur = 10; };

      if (REDUCED) { // static strip, no animation
        style(); ctx.beginPath();
        const period = 60 / bpm, pxPerSec = W / 4;
        for (let x = 0; x <= W; x++) { const t = (x / pxPerSec) % period; const y = baseY() - pqrst(t) * amp(); x ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
        ctx.stroke(); return;
      }

      let beatStart = performance.now() / 1000, period = 60 / bpm, fired = false;
      let lastT = performance.now() / 1000, x = 0, lastY = baseY();
      const fire = () => {
        if (heart3d) heart3d.beat();
        heart.style.setProperty('--beat-ms', Math.min(700, period * 1000 * 0.75) + 'ms');
        heart.classList.remove('beat'); void heart.offsetWidth; heart.classList.add('beat');
        const r = document.createElement('div'); r.className = 'ripple'; heart.appendChild(r);
        setTimeout(() => r.remove(), 1700);
      };

      function frame(nowMs) {
        const now = nowMs / 1000;
        let dt = Math.min(now - lastT, 0.1); lastT = now;
        const pxPerSec = Math.max(W / 4, 90);
        // fade the old trace so it leaves a glowing tail
        ctx.save(); ctx.shadowBlur = 0; ctx.globalCompositeOperation = 'destination-out';
        ctx.fillStyle = 'rgba(0,0,0,0.018)'; ctx.fillRect(0, 0, W, H); ctx.restore();

        style(); ctx.beginPath(); ctx.moveTo(x, lastY);
        const steps = Math.max(1, Math.ceil(dt * pxPerSec));
        for (let i = 1; i <= steps; i++) {
          const tt = now - dt + (dt * i) / steps;
          if (tt - beatStart >= period) { beatStart += period; period = (60 / bpm) * (1 + (Math.random() - 0.5) * 0.06); fired = false; }
          const ph = tt - beatStart;
          if (!fired && ph >= R_AT) { fired = true; fire(); }
          x += pxPerSec * (dt / steps);
          if (x > W) { x = 0; ctx.stroke(); ctx.beginPath(); lastY = baseY() - pqrst(ph) * amp(); ctx.moveTo(0, lastY); continue; }
          lastY = baseY() - pqrst(ph) * amp();
          ctx.lineTo(x, lastY);
        }
        ctx.stroke();
        ctx.save(); ctx.globalCompositeOperation = 'destination-out'; ctx.fillRect(x + 2, 0, 28, H); ctx.restore(); // erase gap ahead of the pen
        requestAnimationFrame(frame);
      }
      requestAnimationFrame(frame);
    }

    /* ----- Gauges ----- */
    function gauge(parent, cfg) {
      const wrap = document.createElement('div'); wrap.className = 'gauge';
      wrap.style.setProperty('--gc', cfg.color + '66');
      const svg = el('svg', { viewBox: '0 0 104 92', role: 'img', 'aria-label': `${cfg.label}: ${cfg.value ?? 'no data'}` }, wrap);
      const r = 40, C = 2 * Math.PI * r, arc = C * 0.75;
      const common = { cx: 52, cy: 50, r, fill: 'none', 'stroke-width': 8, 'stroke-linecap': 'round', transform: 'rotate(135 52 50)' };
      el('circle', { ...common, class: 'g-track', 'stroke-dasharray': `${arc} ${C}` }, svg);
      const has = cfg.value !== null && cfg.value !== undefined;
      const frac = has ? Math.max(0, Math.min(1, cfg.value / cfg.max)) : 0;
      const a = el('circle', { ...common, class: 'g-arc', stroke: cfg.color, 'stroke-dasharray': `${arc} ${C}`, 'stroke-dashoffset': arc }, svg);
      const v = el('text', { x: 52, y: cfg.unit ? 52 : 57, 'text-anchor': 'middle', class: 'g-val' }, svg); v.textContent = has ? Math.round(cfg.value) : '—';
      if (cfg.unit && has) { const u = el('text', { x: 52, y: 67, 'text-anchor': 'middle', class: 'g-unit' }, svg); u.textContent = cfg.unit; }
      const lab = document.createElement('div'); lab.className = 'gauge-label'; lab.textContent = cfg.label; wrap.appendChild(lab);
      const note = document.createElement('div'); note.className = 'gauge-note'; note.textContent = has ? (cfg.note || '') : 'Appears after next sync'; wrap.appendChild(note);
      parent.appendChild(wrap);
      requestAnimationFrame(() => requestAnimationFrame(() => a.setAttribute('stroke-dashoffset', arc * (1 - frac))));
    }

    function renderGauges(m) {
      const box = document.getElementById('gauges'); box.innerHTML = '';
      const sl = m.sleep || {}, hrv = m.hrv || {}, tr = m.training_readiness || {};
      const bbNote = m.body_battery_high != null ? `Peak ${m.body_battery_high}, low ${m.body_battery_low}` : 'Energy reserve';
      const slNote = sl.duration_s ? `${fmtDur(sl.duration_s)}${sl.deep_s ? `, ${fmtDur(sl.deep_s)} deep` : ''}` : 'Last night';
      let trNote = title(tr.level) || 'Ready to train?';
      if (tr.recovery_minutes) trNote = `Recover ${Math.round(tr.recovery_minutes / 60)}h more`;
      gauge(box, { label: 'Body battery', value: m.body_battery, max: 100, color: '#34d399', note: bbNote });
      gauge(box, { label: 'Sleep', value: m.sleep_score, max: 100, color: '#a78bfa', note: slNote });
      gauge(box, { label: 'HRV', value: hrv.last_night, max: Math.max(100, (hrv.baseline_high || 0) * 1.4), unit: 'ms', color: '#22d3ee', note: title(hrv.status) || 'Overnight average' });
      gauge(box, { label: 'Readiness', value: tr.score, max: 100, color: '#fbbf24', note: trNote });
    }

    /* ----- Charts (shared hover tooltip) ----- */
    function tooltip(box) { let t = box.querySelector('.vtip'); if (!t) { t = document.createElement('div'); t.className = 'vtip'; box.appendChild(t); } return t; }

    function renderHR(series, rhr) {
      const box = document.getElementById('hr-chart'); box.innerHTML = '';
      if (!series || series.length < 4) { box.innerHTML = '<div class="chart-empty">Your heart rate across the day shows here after the next sync.</div>'; document.getElementById('hr-range').textContent = ''; return; }
      const W = box.clientWidth || 320, H = 130, pl = 2, pr = 2, pt = 8, pb = 20;
      const vals = series.map(p => p[1]); const lo = Math.min(...vals), hi = Math.max(...vals);
      document.getElementById('hr-range').textContent = `${lo}–${hi} bpm`;
      const y0 = Math.max(30, lo - 6), y1 = hi + 6;
      const X = mins => pl + (mins / 1440) * (W - pl - pr), Y = v => pt + (1 - (v - y0) / (y1 - y0)) * (H - pt - pb);
      const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, height: H, role: 'img', 'aria-label': `Heart rate today, ${lo} to ${hi} bpm` }, box);
      const defs = el('defs', {}, svg); const lg = el('linearGradient', { id: 'hrfill', x1: 0, y1: 0, x2: 0, y2: 1 }, defs);
      el('stop', { offset: '0%', 'stop-color': HEART, 'stop-opacity': .28 }, lg); el('stop', { offset: '100%', 'stop-color': HEART, 'stop-opacity': 0 }, lg);
      [0, 360, 720, 1080, 1440].forEach((m, i) => {
        el('line', { x1: X(m), x2: X(m), y1: pt, y2: H - pb, stroke: 'rgba(255,255,255,0.05)' }, svg);
        const t = el('text', { x: X(m), y: H - 5, 'font-size': 10.5, fill: '#6b7587', 'text-anchor': i === 0 ? 'start' : i === 4 ? 'end' : 'middle' }, svg);
        t.textContent = ['12am', '6am', '12pm', '6pm', '12am'][i];
      });
      // break the line across gaps (watch off) longer than 30 min
      let d = '', area = '', segStart = null, prev = null;
      const closeSeg = () => { if (segStart !== null) area += `L${X(prev[0])},${H - pb}L${X(segStart)},${H - pb}Z`; };
      series.forEach(p => {
        if (!prev || p[0] - prev[0] > 30) { closeSeg(); d += `M${X(p[0])},${Y(p[1])}`; area += `M${X(p[0])},${Y(p[1])}`; segStart = p[0]; }
        else { d += `L${X(p[0])},${Y(p[1])}`; area += `L${X(p[0])},${Y(p[1])}`; }
        prev = p;
      });
      closeSeg();
      el('path', { d: area, fill: 'url(#hrfill)' }, svg);
      el('path', { d, fill: 'none', stroke: HEART, 'stroke-width': 2, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }, svg);
      if (rhr) {
        el('line', { x1: pl, x2: W - pr, y1: Y(rhr), y2: Y(rhr), stroke: 'rgba(255,255,255,0.25)', 'stroke-dasharray': '3 4' }, svg);
        const t = el('text', { x: W - pr, y: Y(rhr) - 5, 'font-size': 10.5, fill: '#8a94a6', 'text-anchor': 'end' }, svg); t.textContent = `Resting ${rhr}`;
      }
      const cross = el('line', { y1: pt, y2: H - pb, stroke: 'rgba(255,255,255,0.35)', opacity: 0 }, svg);
      const dot = el('circle', { r: 4.5, fill: HEART, stroke: '#0a0d14', 'stroke-width': 2, opacity: 0 }, svg);
      const tip = tooltip(box);
      const move = e => {
        const rect = svg.getBoundingClientRect(); const mx = (e.clientX - rect.left) * (W / rect.width);
        const mins = ((mx - pl) / (W - pl - pr)) * 1440;
        let best = series[0]; for (const p of series) if (Math.abs(p[0] - mins) < Math.abs(best[0] - mins)) best = p;
        cross.setAttribute('x1', X(best[0])); cross.setAttribute('x2', X(best[0])); cross.setAttribute('opacity', 1);
        dot.setAttribute('cx', X(best[0])); dot.setAttribute('cy', Y(best[1])); dot.setAttribute('opacity', 1);
        tip.innerHTML = `${fmtClock(best[0])} · <strong>${best[1]} bpm</strong>`;
        tip.style.left = (X(best[0]) / W) * rect.width + 'px'; tip.style.top = (Y(best[1]) / H) * rect.height + 'px'; tip.style.opacity = 1;
      };
      const leave = () => { cross.setAttribute('opacity', 0); dot.setAttribute('opacity', 0); tip.style.opacity = 0; };
      svg.addEventListener('pointermove', move); svg.addEventListener('pointerdown', move); svg.addEventListener('pointerleave', leave);
    }

    function renderTrend(id, history, key, unit, color) {
      const box = document.getElementById(id); box.innerHTML = '';
      const pts = (history || []).map((d, i) => ({ i, date: d.date, v: d[key] })).filter(p => p.v != null);
      if (pts.length < 2) { box.innerHTML = '<div class="chart-empty">Needs a sync</div>'; return; }
      const n = history.length, W = box.clientWidth || 150, H = 74, pt = 14, pb = 16, px = 8;
      const vs = pts.map(p => p.v), lo = Math.min(...vs), hi = Math.max(...vs), pad = Math.max(2, (hi - lo) * 0.25);
      const X = i => px + (i / (n - 1)) * (W - 2 * px), Y = v => pt + (1 - (v - (lo - pad)) / ((hi + pad) - (lo - pad))) * (H - pt - pb);
      const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, height: H, role: 'img', 'aria-label': `${key} over 7 days` }, box);
      el('path', { d: pts.map((p, k) => `${k ? 'L' : 'M'}${X(p.i)},${Y(p.v)}`).join(''), fill: 'none', stroke: color, 'stroke-width': 2, 'stroke-linejoin': 'round' }, svg);
      const last = pts[pts.length - 1];
      pts.forEach(p => el('circle', { cx: X(p.i), cy: Y(p.v), r: p === last ? 4.5 : 3, fill: p === last ? color : '#0a0d14', stroke: color, 'stroke-width': 2 }, svg));
      const lt = el('text', { x: X(last.i), y: Y(last.v) - 8, 'font-size': 11, 'font-weight': 700, fill: '#e8edf5', 'text-anchor': 'end' }, svg); lt.textContent = `${last.v}`;
      [[0, 'start'], [n - 1, 'end']].forEach(([i, anc]) => { const t = el('text', { x: X(i), y: H - 3, 'font-size': 10, fill: '#6b7587', 'text-anchor': anc }, svg); t.textContent = new Date(history[i].date + 'T12:00:00').toLocaleDateString('en-AU', { weekday: 'short' }); });
      const tip = tooltip(box);
      const move = e => {
        const rect = svg.getBoundingClientRect(); const mx = (e.clientX - rect.left) * (W / rect.width);
        let best = pts[0]; for (const p of pts) if (Math.abs(X(p.i) - mx) < Math.abs(X(best.i) - mx)) best = p;
        tip.innerHTML = `${dayName(best.date)} · <strong>${best.v} ${unit}</strong>`;
        tip.style.left = (X(best.i) / W) * rect.width + 'px'; tip.style.top = (Y(best.v) / H) * rect.height + 'px'; tip.style.opacity = 1;
      };
      svg.addEventListener('pointermove', move); svg.addEventListener('pointerdown', move); svg.addEventListener('pointerleave', () => tip.style.opacity = 0);
    }

    /* ----- Freshness ----- */
    function renderSync(iso) {
      const pill = document.getElementById('sync-pill'), txt = document.getElementById('sync-text'), help = document.getElementById('stale-help');
      if (!iso) { txt.textContent = 'Not synced yet'; pill.classList.add('stale'); return; }
      const t = new Date(iso), hrs = (Date.now() - t) / 36e5;
      const sameDay = t.toDateString() === new Date().toDateString();
      txt.textContent = 'Synced ' + (sameDay ? t.toLocaleTimeString('en-AU', { hour: 'numeric', minute: '2-digit' }) : t.toLocaleDateString('en-AU', { day: 'numeric', month: 'short' }));
      if (hrs > 36) {
        pill.classList.add('stale');
        const days = Math.round(hrs / 24);
        help.hidden = false;
        help.innerHTML = `These vitals are ${days} day${days === 1 ? '' : 's'} old. On your Mac, run <code>python3 sync_garmin.py --push</code>. If Garmin asks you to log in again, run <code>python3 garmin_login.py</code> first.`;
      }
    }

    export function renderVitals(d) {
      vitalsData = d; const m = d.metrics || {};
      if (m.resting_hr) bpm = m.resting_hr;
      document.getElementById('v-bpm').textContent = m.resting_hr || '--';
      const bits = ['Resting heart rate'];
      if (m.rhr_7d_avg) bits.push(`7-day average <strong>${m.rhr_7d_avg}</strong>`);
      document.getElementById('v-bpm-sub').innerHTML = bits.join(' · ');
      renderSync(d.last_synced);
      const verdict = readinessVerdict(m);
      document.getElementById('v-verdict').className = 'verdict ' + verdict.level;
      document.getElementById('v-verdict-title').textContent = verdict.title;
      document.getElementById('v-verdict-reason').textContent = verdict.reason;
      renderGauges(m);
      renderHR(d.hr_today, m.resting_hr);
      renderTrend('trend-rhr', d.history, 'rhr', 'bpm', HEART);
      renderTrend('trend-hrv', d.history, 'hrv', 'ms', '#22d3ee');
    }

    let rt; window.addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => { if (!vitalsData) return; renderHR(vitalsData.hr_today, (vitalsData.metrics || {}).resting_hr); renderTrend('trend-rhr', vitalsData.history, 'rhr', 'bpm', HEART); renderTrend('trend-hrv', vitalsData.history, 'hrv', 'ms', '#22d3ee'); }, 150); });
    setTimeout(startMonitor, 50);
