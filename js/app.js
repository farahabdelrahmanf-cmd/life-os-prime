import { renderVitals } from './vitals.js';
import { readinessVerdict } from './readiness.js';
import { mountTraining, setVerdict } from './training-ui.js';

/* ---------- click / input / submit wiring (no inline handlers: CSP forbids them) ---------- */
const ACTIONS = { switchTab, openCheckInModal, closeCheckInModal, resetHabits, addWater, addCustomTask, updateGarminMetrics, toggleHabit };
document.addEventListener('click', e => {
  const el = e.target.closest('[data-action]');
  if (!el) return;
  const fn = ACTIONS[el.dataset.action];
  if (!fn) return;
  const arg = el.dataset.arg;
  fn(arg === undefined ? undefined : (isNaN(Number(arg)) ? arg : Number(arg)));
});
document.addEventListener('input', e => {
  if (e.target.id === 'checkin-energy') document.getElementById('energy-val').innerText = e.target.value;
});
document.addEventListener('submit', e => {
  if (e.target.id === 'checkin-form') submitCheckIn(e);
});

    // CORE HABITS DEFINITION
    const DEFAULT_HABITS = [
      { id: 1, text: "5:00 AM Rise & Fajr (Mosque / Dawn Anchor)", category: "Spiritual & Bio", domain: "P0", done: false },
      { id: 2, text: "Morning Athletic Engine (Gym / Boxing / Sub-20 Run)", category: "Physical 80kg", domain: "P0", done: false },
      { id: 3, text: "Cold Plunge or Contrast Reset", category: "Recovery", domain: "P1", done: false },
      { id: 4, text: "4L Hydration Protocol (Water + Himalayan Salt)", category: "Energy / Fog", domain: "P0", done: false },
      { id: 5, text: "Qantas Deep Work Core (9:00 - 12:00 AI & Analytics)", category: "AI Roll-Off", domain: "P0", done: false },
      { id: 6, text: "Swinburne 60-min HD Sprint or Live Lecture", category: "Academic HD", domain: "P1", done: false },
      { id: 7, text: "Dhuhr & Asr Prayers (Cognitive Resets)", category: "Spiritual", domain: "P0", done: false },
      { id: 8, text: "Post-Work Firewall (Zero Couch Procrastination)", category: "Time Firewall", domain: "P0", done: false },
      { id: 9, text: "Isha Prayer, Night Quran & Book Reading", category: "Downregulation", domain: "P0", done: false },
      { id: 10, text: "9:30 PM Sleep Lockdown (7.5h Circadian Restoration)", category: "Circadian", domain: "P0", done: false }
    ];

    let habits = JSON.parse(localStorage.getItem('life_os_habits')) || DEFAULT_HABITS;
    let waterLevel = parseFloat(localStorage.getItem('life_os_water')) || 2.0;

    // INITIALIZATION
    mountTraining(document.getElementById('view-training'));
    renderHabits();
    updateTelemetry();
    startClocks();
    startCountdowns();
    fetchGarminData();

    function fetchGarminData() {
      fetch('garmin_data.json', { cache: 'no-store' })
        .then(res => res.json())
        .then(d => {
          if (!d) return;
          renderVitals(d);
          setVerdict(readinessVerdict(d.metrics));
          applyGarminExtras(d);
          if (d.metrics) {
            if (d.metrics.vo2_max) document.getElementById('garmin-vo2max').innerText = d.metrics.vo2_max;
            if (d.metrics.body_battery) document.getElementById('garmin-battery').innerText = d.metrics.body_battery;
            if (d.metrics.resting_hr) document.getElementById('garmin-rhr').innerText = d.metrics.resting_hr;
            if (d.metrics.sleep_score) document.getElementById('garmin-sleep-score').innerText = d.metrics.sleep_score;
          }
          if (d.last_synced) {
            const dt = new Date(d.last_synced);
            const timeStr = dt.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
            const badge = document.getElementById('garmin-sync-badge');
            if (badge) badge.innerText = `AUTO-SYNCED: ${timeStr}`;
          }
        })
        .catch(e => console.log('Using local telemetry'));
    }

    function applyGarminExtras(d) {
      const m = d.metrics || {};
      const set = (id, fn) => { const n = document.getElementById(id); if (n) fn(n); };
      if (m.stress_avg != null) {
        const s = m.stress_avg;
        const [label, cls] = s <= 25 ? ['RESTING', 'bg-emerald-500/20 text-emerald-300'] : s <= 50 ? ['LOW', 'bg-cyan-500/20 text-cyan-300'] : s <= 75 ? ['MEDIUM', 'bg-amber-500/20 text-amber-300'] : ['HIGH', 'bg-rose-500/20 text-rose-300'];
        set('stress-val', n => n.innerText = s);
        set('stress-scale', n => n.innerText = '/ 100 Garmin');
        set('stress-bar', n => n.style.width = Math.min(100, s) + '%');
        set('stress-badge', n => { n.innerText = label; n.className = `text-[10px] px-2 py-0.5 rounded font-bold mono ${cls}`; });
        set('stress-note', n => n.innerText = m.stress_max != null ? `Today's average. Peak ${m.stress_max}.` : "Today's average");
      }
      if (m.rhr_7d_avg) set('garmin-rhr7', n => n.innerText = m.rhr_7d_avg + ' BPM');
      if (m.body_battery != null) set('garmin-battery-bar', n => n.style.width = m.body_battery + '%');
      if (m.sleep_score != null) set('garmin-sleep-bar', n => n.style.width = m.sleep_score + '%');
      const sl = m.sleep || {};
      if (sl.deep_s && sl.duration_s) {
        const h = Math.floor(sl.deep_s / 3600), mm = Math.round((sl.deep_s % 3600) / 60);
        set('garmin-deep', n => n.innerText = `${h}h ${mm}m (${Math.round(100 * sl.deep_s / sl.duration_s)}%)`);
      }
    }

    // RENDER HABITS
    function renderHabits() {
      const container = document.getElementById('habits-list');
      container.innerHTML = '';
      
      habits.forEach((h, idx) => {
        const item = document.createElement('div');
        item.className = `p-3.5 rounded-xl border transition flex items-center justify-between ${h.done ? 'bg-cyan-500/[0.06] border-cyan-500/30' : 'bg-white/[0.02] border-white/5 hover:border-white/10'}`;
        item.innerHTML = `
          <div class="flex items-center space-x-3.5">
            <button data-action="toggleHabit" data-arg="${h.id}" class="w-5 h-5 rounded border flex items-center justify-center transition ${h.done ? 'bg-cyan-400 border-cyan-400 text-black' : 'border-slate-600 hover:border-cyan-400'}">
              ${h.done ? '<svg class="w-3.5 h-3.5 fill-current" viewBox="0 0 20 20"><path d="M0 11l2-2 5 5L18 3l2 2L7 18z"/></svg>' : ''}
            </button>
            <div>
              <div class="text-xs font-semibold ${h.done ? 'line-through text-slate-500' : 'text-white'}">${h.text}</div>
              <div class="text-[10px] text-slate-500 mono">${h.category} • Priority: ${h.domain}</div>
            </div>
          </div>
          <span class="text-[10px] px-2 py-0.5 rounded mono ${h.done ? 'bg-cyan-500/20 text-cyan-300' : 'bg-slate-800 text-slate-500'}">
            ${h.done ? 'COMPLETE' : 'PENDING'}
          </span>
        `;
        container.appendChild(item);
      });

      saveState();
    }

    function toggleHabit(id) {
      habits = habits.map(h => h.id === id ? { ...h, done: !h.done } : h);
      renderHabits();
      updateTelemetry();
    }

    function resetHabits() {
      if (confirm("Reset habits for a new day?")) {
        habits = habits.map(h => ({ ...h, done: false }));
        waterLevel = 0.5;
        renderHabits();
        updateTelemetry();
      }
    }

    function addWater(amount) {
      waterLevel = Math.max(0, Math.min(6.0, waterLevel + amount));
      updateTelemetry();
      saveState();
    }

    function updateTelemetry() {
      const completedCount = habits.filter(h => h.done).length;
      const total = habits.length;
      
      // Dynamic Discipline Score: Baseline 30% + up to 70% based on habits completed
      const score = Math.round(30 + (completedCount / total) * 70);
      
      document.getElementById('kpi-discipline').innerText = score + '%';
      document.getElementById('bar-discipline').style.width = score + '%';
      document.getElementById('habits-done-fraction').innerText = `${completedCount} / ${total}`;

      const badge = document.getElementById('discipline-status-badge');
      if (score < 50) {
        badge.innerText = 'CRITICAL DEFICIT';
        badge.className = 'text-[10px] px-2 py-0.5 rounded bg-rose-500/20 text-rose-300 font-bold mono';
      } else if (score < 80) {
        badge.innerText = 'CALIBRATING';
        badge.className = 'text-[10px] px-2 py-0.5 rounded bg-amber-500/20 text-amber-300 font-bold mono';
      } else {
        badge.innerText = 'ELITE CONSISTENCY';
        badge.className = 'text-[10px] px-2 py-0.5 rounded bg-cyan-500/20 text-cyan-300 font-bold mono';
      }

      // Water telemetry
      document.getElementById('water-intake').innerText = waterLevel.toFixed(1) + 'L';
      const waterPct = Math.min(100, Math.round((waterLevel / 5.0) * 100));
      document.getElementById('water-bar').style.width = waterPct + '%';
    }

    function saveState() {
      localStorage.setItem('life_os_habits', JSON.stringify(habits));
      localStorage.setItem('life_os_water', waterLevel.toString());
    }

    // CLOCKS & COUNTDOWNS
    function startClocks() {
      function update() {
        const now = new Date();
        const timeStr = now.toLocaleTimeString('en-AU', { timeZone: 'Australia/Sydney', hour12: false }) + ' AEDT';
        const el = document.getElementById('live-clock');
        if (el) el.innerText = timeStr;
      }
      update();
      setInterval(update, 1000);
    }

    function startCountdowns() {
      function updateCountdown() {
        const now = new Date();
        
        // Tonight's 7PM Lecture
        const lectureTarget = new Date();
        lectureTarget.setHours(19, 0, 0, 0);
        let diffMs = lectureTarget - now;
        
        const countdownEl = document.getElementById('session-countdown');
        if (diffMs > 0) {
          const mins = Math.floor(diffMs / 60000);
          const secs = Math.floor((diffMs % 60000) / 1000);
          countdownEl.innerText = `${mins}m ${secs}s`;
        } else if (diffMs > -3600000) {
          countdownEl.innerText = `IN PROGRESS NOW`;
        } else {
          countdownEl.innerText = `SESSION CONCLUDED`;
        }
      }
      updateCountdown();
      setInterval(updateCountdown, 1000);
    }

    // TAB SWITCHING
    function switchTab(tabId) {
      document.querySelectorAll('.tab-view').forEach(v => v.classList.add('hidden'));
      document.getElementById(`view-${tabId}`).classList.remove('hidden');

      document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('text-cyan-400', 'bg-white/5', 'border', 'border-cyan-500/30');
        btn.classList.add('text-slate-400');
      });

      const activeBtn = document.getElementById(`tab-${tabId}`);
      activeBtn.classList.add('text-cyan-400', 'bg-white/5', 'border', 'border-cyan-500/30');
      activeBtn.classList.remove('text-slate-400');
    }

    // MODAL
    function openCheckInModal() {
      document.getElementById('checkin-modal').classList.remove('hidden');
    }
    function closeCheckInModal() {
      document.getElementById('checkin-modal').classList.add('hidden');
    }
    function submitCheckIn(e) {
      e.preventDefault();
      const win = document.getElementById('checkin-win').value;
      const tomorrow = document.getElementById('checkin-tomorrow').value;
      alert(`Telemetry Locked!\nTomorrow's Standard: "${tomorrow || 'Execute 5AM Protocol'}"\nSleep by 21:30 to guarantee success.`);
      closeCheckInModal();
    }

    function addCustomTask() {
      const unit = document.getElementById('input-unit').value;
      const task = document.getElementById('input-task').value;
      const date = document.getElementById('input-date').value;
      if (!task) return alert('Please enter an assessment title.');
      alert(`Added: ${unit || 'MGT10009'} - ${task} (Due: ${date || 'TBD'}) to telemetry!`);
    }

    function updateGarminMetrics() {
      const v = document.getElementById('input-vo2max').value;
      const b = document.getElementById('input-battery').value;
      if (v) {
        document.getElementById('garmin-vo2max').innerText = v;
        localStorage.setItem('life_os_vo2max', v);
      }
      if (b) {
        document.getElementById('garmin-battery').innerText = b;
        localStorage.setItem('life_os_battery', b);
      }
      alert('Garmin Biometrics saved to telemetry!');
    }

    // Load saved garmin data if present
    const savedVo2 = localStorage.getItem('life_os_vo2max');
    if (savedVo2) document.getElementById('garmin-vo2max').innerText = savedVo2;
    const savedBat = localStorage.getItem('life_os_battery');
    if (savedBat) document.getElementById('garmin-battery').innerText = savedBat;
  