import { useState } from 'react';
import { Link } from 'react-router-dom';
import { getDiseases } from '../api.js';
import EmptyState from '../components/EmptyState.jsx';
import Loading from '../components/Loading.jsx';
import PageHeader from '../components/PageHeader.jsx';
import { PLANTS } from '../data/classes.js';
import { useApi } from '../utils/useApi.js';

export default function Library() {
  const { data: diseases, error } = useApi(getDiseases);
  const [search, setSearch] = useState('');
  const [plant, setPlant] = useState('All');

  const query = search.trim().toLowerCase();
  const results = (diseases ?? []).filter(
    (item) =>
      (plant === 'All' || item.plant === plant) && item.name.toLowerCase().includes(query)
  );

  return (
    <div className="container page">
      <PageHeader title="Disease library">The 10 categories PlantCare AI is trained to recognise.</PageHeader>

      <div className="toolbar">
        <label className="field field-grow">
          Search by disease name
          <input
            type="search"
            value={search}
            placeholder="For example, blight"
            onChange={(event) => setSearch(event.target.value)}
          />
        </label>
        <label className="field">
          Plant
          <select value={plant} onChange={(event) => setPlant(event.target.value)}>
            <option value="All">All plants</option>
            {PLANTS.map((name) => <option key={name}>{name}</option>)}
          </select>
        </label>
      </div>

      {error && <p className="alert alert-error" role="alert">{error}</p>}
      {!diseases && !error && <Loading>Loading the library…</Loading>}
      <p className="result-count" role="status">
        {diseases && `${results.length} ${results.length === 1 ? 'category' : 'categories'}`}
      </p>

      {diseases && results.length === 0 && (
        <EmptyState title="No matches" text="Try another disease name or choose all plants." />
      )}
      <div className="grid grid-3">
        {results.map((item) => (
          <article className="card disease-card" key={item.id}>
            <span className={item.is_healthy ? 'tag tag-healthy' : 'tag tag-disease'}>
              {item.is_healthy ? 'Healthy' : 'Disease'}
            </span>
            <h2>{item.is_healthy ? `Healthy ${item.plant}` : item.name}</h2>
            <p className="muted">{item.plant}</p>
            <p>{item.description}</p>
            <Link to={`/library/${item.id}`}>
              {item.is_healthy ? 'Signs and care' : 'Symptoms and treatment'}
              <span className="visually-hidden">: {item.plant}, {item.name}</span>
            </Link>
          </article>
        ))}
      </div>
    </div>
  );
}
