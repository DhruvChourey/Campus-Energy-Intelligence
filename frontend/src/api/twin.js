const API = 'http://localhost:5000/api/twin';

export async function fetchSnapshot() {
  const res = await fetch(`${API}/snapshot`);
  if (!res.ok) throw new Error('snapshot failed');
  return res.json();
}

export async function fetchDaily() {
  const res = await fetch(`${API}/daily`);
  if (!res.ok) throw new Error('daily failed');
  return res.json();
}

export async function fetchBuildings() {
  const res = await fetch(`${API}/buildings`);
  if (!res.ok) throw new Error('buildings failed');
  return res.json();
}

export async function fetchScenario(overrides) {
  const res = await fetch(`${API}/scenario`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(overrides),
  });
  if (!res.ok) throw new Error('scenario failed');
  return res.json();
}

export async function fetchMonthly() {
  const res = await fetch(`${API}/monthly`);
  if (!res.ok) throw new Error('monthly failed');
  return res.json();
}

export async function fetchMeta() {
  const res = await fetch(`${API}/meta`);
  if (!res.ok) throw new Error('meta failed');
  return res.json();
}
