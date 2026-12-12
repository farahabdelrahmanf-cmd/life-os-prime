import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readinessVerdict } from '../js/readiness.js';

test('low readiness score is red', () => {
  const v = readinessVerdict({ training_readiness: { score: 20 } });
  assert.equal(v.level, 'red');
  assert.equal(v.title, 'Recovery day');
});

test('unbalanced HRV is amber', () => {
  assert.equal(readinessVerdict({ hrv: { status: 'UNBALANCED' } }).level, 'amber');
});

test('resting HR well above 7-day average is red and says by how much', () => {
  const v = readinessVerdict({ resting_hr: 60, rhr_7d_avg: 52 });
  assert.equal(v.level, 'red');
  assert.match(v.reason, /8 above/);
});

test('resting HR modestly above average is amber', () => {
  assert.equal(readinessVerdict({ resting_hr: 56, rhr_7d_avg: 52 }).level, 'amber');
});

test('poor sleep alone is amber', () => {
  assert.equal(readinessVerdict({ sleep_score: 55 }).level, 'amber');
});

test('good signals are green', () => {
  const v = readinessVerdict({ training_readiness: { score: 80 }, hrv: { status: 'BALANCED' } });
  assert.equal(v.level, 'green');
  assert.equal(v.title, 'Train as planned');
});

test('red wins over amber when both apply', () => {
  assert.equal(readinessVerdict({ training_readiness: { score: 30 }, hrv: { status: 'LOW' } }).level, 'red');
});

test('no inputs is unknown, never a guess', () => {
  assert.equal(readinessVerdict({}).level, 'unknown');
  assert.equal(readinessVerdict(undefined).level, 'unknown');
});

test('HRV status is case-insensitive and ignores NO_STATUS', () => {
  assert.equal(readinessVerdict({ hrv: { status: 'low' } }).level, 'red');
  assert.equal(readinessVerdict({ hrv: { status: 'NO_STATUS' } }).level, 'unknown');
});

test('resting HR without a 7-day average is not compared', () => {
  assert.equal(readinessVerdict({ resting_hr: 70 }).level, 'unknown');
});
