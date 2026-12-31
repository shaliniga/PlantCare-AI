// All calls to the Flask API go through this file.

// Returns the "data" part of a response, or throws an Error whose message
// can be shown to the user.
async function request(path, options) {
  let response;
  try {
    response = await fetch(path, options);
  } catch (error) {
    if (error.name === 'AbortError') throw error; // cancelled on purpose
    throw new Error('The server could not be reached. Check that it is running and try again.');
  }

  // If the server is stopped, the reply may not be JSON.
  const body = await response.json().catch(() => null);
  if (!body?.success) {
    throw new Error(body?.error?.message ?? 'Something went wrong. Please try again.');
  }
  return body.data;
}

// signal lets the page cancel the request.
export function predictDisease(file, signal) {
  const form = new FormData();
  form.append('image', file);
  return request('/api/predict', { method: 'POST', body: form, signal });
}

export function getHistory(filters, signal) {
  return request(`/api/history?${new URLSearchParams(filters)}`, { signal });
}

export function deleteDetection(id) {
  return request(`/api/history/${id}`, { method: 'DELETE' });
}

export function clearHistory() {
  return request('/api/history', { method: 'DELETE' });
}

export function getStatistics(signal) {
  return request('/api/statistics', { signal });
}

export function getDiseases(signal) {
  return request('/api/diseases', { signal });
}

export function getDisease(id, signal) {
  return request(`/api/diseases/${encodeURIComponent(id)}`, { signal });
}
