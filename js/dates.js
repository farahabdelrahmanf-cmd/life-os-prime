/* Calendar-date helpers. ISO dates ('2027-01-04') are treated as plain calendar days, never as
   instants, so daylight-saving changes cannot shift a session to the wrong day. */

const DAY_MS = 86400000;
export const DAY_KEYS = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'];

export const toDays = iso => Math.floor(Date.parse(iso + 'T00:00:00Z') / DAY_MS);
export const fromDays = n => new Date(n * DAY_MS).toISOString().slice(0, 10);
export const addDays = (iso, n) => fromDays(toDays(iso) + n);
/** 0 = Monday ... 6 = Sunday (1970-01-01 was a Thursday). */
export const weekdayIndex = iso => (((toDays(iso) + 3) % 7) + 7) % 7;
export const mondayOf = iso => addDays(iso, -weekdayIndex(iso));
export const todaySydney = (now = new Date()) =>
  new Intl.DateTimeFormat('en-CA', { timeZone: 'Australia/Sydney' }).format(now);
export const nowMinutesSydney = (now = new Date()) => {
  const p = new Intl.DateTimeFormat('en-GB', { timeZone: 'Australia/Sydney', hour: '2-digit', minute: '2-digit', hour12: false }).formatToParts(now);
  return Number(p.find(x => x.type === 'hour').value) % 24 * 60 + Number(p.find(x => x.type === 'minute').value);
};
export const formatShort = iso =>
  new Date(iso + 'T12:00:00Z').toLocaleDateString('en-AU', { weekday: 'short', day: 'numeric', month: 'short', timeZone: 'UTC' });
export const toMinutes = hhmm => { const [h, m] = hhmm.split(':').map(Number); return h * 60 + m; };
