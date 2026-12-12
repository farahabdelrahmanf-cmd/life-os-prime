/* Daily training verdict from Garmin vitals. First matching rule wins; rules whose
   inputs are missing are skipped, and with no inputs at all the answer is 'unknown'. */

const TITLES = { green: 'Train as planned', amber: 'Ease off today', red: 'Recovery day', unknown: 'No recovery data yet' };

export function readinessVerdict(m) {
  m = m || {};
  const score = m.training_readiness && Number.isFinite(m.training_readiness.score) ? m.training_readiness.score : null;
  const status = m.hrv && m.hrv.status ? String(m.hrv.status).toUpperCase() : null;
  const hrvKnown = status && ['LOW', 'POOR', 'UNBALANCED', 'BALANCED'].includes(status);
  const rhrDelta = Number.isFinite(m.resting_hr) && Number.isFinite(m.rhr_7d_avg) ? m.resting_hr - m.rhr_7d_avg : null;
  const sleep = Number.isFinite(m.sleep_score) ? m.sleep_score : null;

  if (score === null && !hrvKnown && rhrDelta === null && sleep === null) {
    return { level: 'unknown', title: TITLES.unknown, reason: 'Sync your Garmin to get today’s recommendation.' };
  }

  const red = [];
  if (score !== null && score < 25) red.push(`Garmin readiness is ${score}.`);
  if (status === 'LOW' || status === 'POOR') red.push('Overnight HRV is low.');
  if (rhrDelta !== null && rhrDelta >= 7) red.push(`Resting HR is ${rhrDelta} above your 7-day average.`);
  if (red.length) return { level: 'red', title: TITLES.red, reason: red[0] };

  const amber = [];
  if (score !== null && score < 50) amber.push(`Garmin readiness is ${score}.`);
  if (status === 'UNBALANCED') amber.push('Overnight HRV is outside your normal range.');
  if (rhrDelta !== null && rhrDelta >= 4) amber.push(`Resting HR is ${rhrDelta} above your 7-day average.`);
  if (sleep !== null && sleep < 60) amber.push(`Sleep score was ${sleep}.`);
  if (amber.length) return { level: 'amber', title: TITLES.amber, reason: amber[0] };

  return { level: 'green', title: TITLES.green, reason: 'Your recovery signals look normal.' };
}
