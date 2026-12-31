// 0.9967 -> "99.6%". Rounded down, so the page never claims 100% by rounding.
export function formatPercent(value) {
  return `${(Math.floor(value * 1000) / 10).toFixed(1)}%`;
}

// The server stores UTC. This shows the date and time of the user's own computer.
export function formatDate(utcText) {
  return new Date(utcText).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' });
}
