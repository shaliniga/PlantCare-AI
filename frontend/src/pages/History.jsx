import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { clearHistory, deleteDetection, getHistory } from '../api.js';
import ConfirmDialog from '../components/ConfirmDialog.jsx';
import EmptyState from '../components/EmptyState.jsx';
import Loading from '../components/Loading.jsx';
import PageHeader from '../components/PageHeader.jsx';
import { PLANTS } from '../data/classes.js';
import { formatDate, formatPercent } from '../utils/format.js';

const NO_FILTERS = { search: '', plant: '', status: '' };

export default function History() {
  const [filters, setFilters] = useState(NO_FILTERS);
  const [data, setData] = useState(null); // { items, total }, or null before loading
  const [error, setError] = useState('');
  const [reload, setReload] = useState(0); // changing this number loads the list again
  const [toDelete, setToDelete] = useState(null); // a record, 'all' or null

  // Load the list when a filter changes. The short delay avoids one request
  // for every letter, and the abort ignores answers to older searches.
  useEffect(() => {
    const controller = new AbortController();
    const timer = setTimeout(async () => {
      try {
        setData(await getHistory(filters, controller.signal));
        setError('');
      } catch (problem) {
        if (!controller.signal.aborted) setError(problem.message);
      }
    }, 200);
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [filters, reload]);

  function changeFilter(event) {
    const { name, value } = event.target;
    setFilters((current) => ({ ...current, [name]: value }));
  }

  async function confirmDelete() {
    const target = toDelete;
    setToDelete(null);
    try {
      if (target === 'all') {
        await clearHistory();
        setFilters(NO_FILTERS);
      } else {
        await deleteDetection(target.id);
      }
      setError('');
    } catch (problem) {
      setError(problem.message);
      return;
    }
    setReload((number) => number + 1);
  }

  const isEmpty = data?.total === 0;

  let content;
  if (!data) {
    content = !error && <Loading>Loading history…</Loading>;
  } else if (isEmpty) {
    content = (
      <EmptyState
        icon="history"
        title="No detections saved"
        text="Results will appear here after you check a leaf."
      >
        <Link to="/detect" className="btn btn-primary">Start detection</Link>
      </EmptyState>
    );
  } else if (data.items.length === 0) {
    content = (
      <EmptyState title="No matches" text="No saved detection matches your search and filters.">
        <button type="button" className="btn btn-secondary" onClick={() => setFilters(NO_FILTERS)}>
          Reset filters
        </button>
      </EmptyState>
    );
  } else {
    content = (
      <ul className="history-list">
        {data.items.map((item) => (
          <li className="card history-item" key={item.id}>
            <img src={item.image_url} alt={`${item.plant} leaf`} width="88" height="88" loading="lazy" />
            <div className="history-main">
              <h2>{item.is_healthy ? 'No disease detected' : item.disease}</h2>
              <p>{item.plant}</p>
            </div>
            <span className={item.is_healthy ? 'tag tag-healthy' : 'tag tag-disease'}>
              {item.is_healthy ? 'Healthy' : 'Diseased'}
            </span>
            <p>{formatPercent(item.confidence)} <span className="muted">confidence</span></p>
            <p className="muted"><time dateTime={item.created_at}>{formatDate(item.created_at)}</time></p>
            <button
              type="button"
              className="btn btn-danger"
              aria-label={`Delete ${item.plant}, ${item.disease}, ${formatDate(item.created_at)}`}
              onClick={() => setToDelete(item)}
            >
              Delete
            </button>
          </li>
        ))}
      </ul>
    );
  }

  return (
    <div className="container page">
      <PageHeader title="Detection history">
        Your saved results, newest first. Uncertain results are not saved.
      </PageHeader>

      <fieldset className="toolbar" disabled={!data || isEmpty}>
        <legend className="visually-hidden">Search and filter records</legend>
        <label className="field field-grow">
          Search
          <input
            type="search"
            name="search"
            placeholder="Plant or disease"
            value={filters.search}
            onChange={changeFilter}
          />
        </label>
        <label className="field">
          Plant
          <select name="plant" value={filters.plant} onChange={changeFilter}>
            <option value="">All plants</option>
            {PLANTS.map((plant) => <option key={plant}>{plant}</option>)}
          </select>
        </label>
        <label className="field">
          Status
          <select name="status" value={filters.status} onChange={changeFilter}>
            <option value="">All results</option>
            <option value="healthy">Healthy</option>
            <option value="diseased">Diseased</option>
          </select>
        </label>
        <button type="button" className="btn btn-danger" onClick={() => setToDelete('all')}>
          Clear history
        </button>
      </fieldset>

      {error && <p className="alert alert-error" role="alert">{error}</p>}
      <p className="result-count" role="status">
        {data && !isEmpty && `Showing ${data.items.length} of ${data.total}`}
      </p>
      {content}

      {toDelete && (
        <ConfirmDialog
          title={toDelete === 'all' ? 'Clear the whole history?' : 'Delete this record?'}
          text={toDelete === 'all'
            ? `All ${data.total} saved records and their photos will be deleted. This cannot be undone.`
            : 'The record and its photo will be deleted. This cannot be undone.'}
          confirmLabel={toDelete === 'all' ? 'Clear history' : 'Delete'}
          onConfirm={confirmDelete}
          onCancel={() => setToDelete(null)}
        />
      )}
    </div>
  );
}
