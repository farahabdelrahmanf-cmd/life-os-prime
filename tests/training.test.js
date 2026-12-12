import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { defaultSettings } from '../js/settings.js';
import { blockForDate, sessionsForDate, weekOf, adjustForVerdict, conflicts, weightTrend } from '../js/training.js';
import { weekdayIndex, addDays, todaySydney } from '../js/dates.js';

const program = JSON.parse(readFileSync(new URL('../data/program.json', import.meta.url), 'utf8'));
const S = defaultSettings();
const sessions = d => sessionsForDate(d, program, S);

test('blocks follow the calendar and Ramadan dates from settings', () => {
  assert.equal(blockForDate('2027-01-10', program, S).id, 'reentry');
  assert.equal(blockForDate('2027-02-20', program, S).id, 'ramadan');
  assert.equal(blockForDate('2027-03-10', program, S).id, 'eid');
  assert.equal(blockForDate('2027-03-13', program, S).id, 'build');
  assert.equal(blockForDate('2027-02-08', program, { ...S, ramadanStart: '2027-02-09' }).id, 'reentry');
});

test('no block before the start or after the end', () => {
  assert.equal(blockForDate('2027-01-03', program, S), null);
  assert.equal(blockForDate('2027-07-05', program, S), null);
  assert.deepEqual(sessions('2027-07-05'), []);
});

test('Ramadan Wednesday has one late lift and no boxing', () => {
  const s = sessions('2027-02-17');
  assert.equal(s.some(x => x.type === 'boxing'), false);
  const lifts = s.filter(x => x.type === 'lift');
  assert.equal(lifts.length, 1);
  assert.equal(lifts[0].time, '20:30');
});

test('5K time trial replaces the Saturday run on 19 June 2027', () => {
  const s = sessions('2027-06-19');
  assert.equal(weekdayIndex('2027-06-19'), 5);
  assert.ok(s.some(x => x.type === 'test' && x.title === '5K time trial'));
  assert.equal(s.filter(x => x.type === 'run').length, 0);
});

test('Sunday 4 April 2027 (clocks go back) is still the Sunday rest day', () => {
  const s = sessions('2027-04-04');
  assert.equal(s.length, 1);
  assert.equal(s[0].type, 'mobility');
});

test('build block adds an upper set; deload week removes one and eases effort', () => {
  const normal = sessions('2027-03-24').find(x => x.title === 'Upper A');
  assert.equal(normal.exercises[0].sets, 4);
  assert.equal(normal.rir, '1–2');
  const deload = sessions('2027-04-07').find(x => x.title === 'Upper A');
  assert.equal(deload.exercises[0].sets, 2);
  assert.equal(deload.rir, '4');
});

test('deload Saturday has no quality run', () => {
  const sat = sessions('2027-04-10');
  assert.equal(sat.some(x => x.quality), false);
  assert.ok(sat[0].title.startsWith('Easy run'));
});

test('Saturday quality run alternates by week in the hypertrophy block', () => {
  assert.equal(sessions('2027-04-17').find(x => x.type === 'run').title, '10-20-30 intervals');
  assert.equal(sessions('2027-04-24').find(x => x.type === 'run').title, 'Threshold 3 × 8 min');
});

test('every session carries its weekday and a rir for lifts', () => {
  const s = sessions('2027-01-06'); // Wednesday
  assert.ok(s.every(x => x.day === 2));
  assert.equal(s.find(x => x.type === 'lift').rir, '3');
});

test('weekOf returns Monday to Sunday', () => {
  const w = weekOf('2027-01-06', program, S);
  assert.equal(w.weekStart, '2027-01-04');
  assert.equal(w.days.length, 7);
  assert.ok(w.days[0].some(x => x.type === 'boxing'));
});

test('amber turns the quality run easy and trims lifts', () => {
  const quality = sessions('2027-04-17').find(x => x.quality);
  assert.equal(adjustForVerdict(quality, 'amber').title, 'Easy run 30 min');
  const lift = sessions('2027-03-24').find(x => x.title === 'Upper A');
  const a = adjustForVerdict(lift, 'amber');
  assert.equal(a.exercises[0].sets, 3);
  assert.equal(a.rir, '2–3');
  assert.equal(a.planned.title, 'Upper A');
});

test('red turns everything into rest, green and unknown change nothing', () => {
  const lift = sessions('2027-03-24').find(x => x.title === 'Upper A');
  const r = adjustForVerdict(lift, 'red');
  assert.equal(r.type, 'mobility');
  assert.equal(r.planned.title, 'Upper A');
  assert.equal(adjustForVerdict(lift, 'green'), lift);
  assert.equal(adjustForVerdict(lift, 'unknown'), lift);
});

test('study clash is reported, a clear evening is not', () => {
  const lift = { day: 0, time: '18:00', durationMin: 75, title: 'Upper A' };
  assert.match(conflicts(lift, { ...S, studyBlocks: [{ day: 0, start: '17:45', end: '19:00' }] }), /study/i);
  assert.equal(conflicts(lift, { ...S, studyBlocks: [{ day: 0, start: '20:00', end: '21:00' }] }), null);
  assert.equal(conflicts(lift, { ...S, studyBlocks: [{ day: 1, start: '18:00', end: '19:00' }] }), null);
});

test('weight trend is about 0.3 kg a week when 75 becomes 75.3 a week later', () => {
  const t = weightTrend([{ date: '2027-01-01', kg: 75 }, { date: '2027-01-08', kg: 75.3 }]);
  assert.ok(Math.abs(t.perWeek - 0.3) < 0.01);
  assert.ok(Math.abs(t.avg7 - 75.3) < 0.01); // only the 8 Jan reading is within 7 days of the latest
  assert.equal(weightTrend([{ date: '2027-01-01', kg: 75 }]).perWeek, null);
  assert.deepEqual(weightTrend([]), { avg7: null, perWeek: null });
});

test('date helpers', () => {
  assert.equal(addDays('2027-02-28', 1), '2027-03-01');
  assert.match(todaySydney(), /^\d{4}-\d{2}-\d{2}$/);
});
