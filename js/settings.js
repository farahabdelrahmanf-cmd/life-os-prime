/* User settings, stored on this device only. */
const KEY = 'lifeos_settings';

export function defaultSettings() {
  return {
    ramadanStart: '2027-02-08',   // moon-sighting dependent: edit if it moves
    ramadanEnd: '2027-03-09',
    studyBlocks: [],              // [{day: 0-6 (0 = Monday), start: '19:00', end: '21:00'}]
    gym: '',
    proteinTarget: 150,
    targetWeightKg: 80,
  };
}

export function getSettings() {
  try {
    const saved = JSON.parse(localStorage.getItem(KEY) || '{}');
    return { ...defaultSettings(), ...saved };
  } catch {
    return defaultSettings();
  }
}

export function saveSettings(s) {
  localStorage.setItem(KEY, JSON.stringify(s));
}
