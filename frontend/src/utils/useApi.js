import { useEffect, useState } from 'react';

// Loads data when a page opens. load is a function from api.js that takes an
// abort signal. key is the value the data depends on, such as an ID.
export function useApi(load, key = '') {
  const [state, setState] = useState({ data: null, error: '' });

  useEffect(() => {
    const controller = new AbortController();
    setState({ data: null, error: '' });
    load(controller.signal)
      .then((data) => setState({ data, error: '' }))
      .catch((problem) => {
        if (!controller.signal.aborted) setState({ data: null, error: problem.message });
      });
    return () => controller.abort(); // leaving the page cancels the request
  }, [key]);

  return state;
}
