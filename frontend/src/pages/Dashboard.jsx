import { useMemo } from 'react';
import { Link } from 'react-router-dom';
import { getStatistics } from '../api.js';
import BarChart from '../components/BarChart.jsx';
import EmptyState from '../components/EmptyState.jsx';
import Loading from '../components/Loading.jsx';
import PageHeader from '../components/PageHeader.jsx';
import { formatDate, formatPercent } from '../utils/format.js';
import { useApi } from '../utils/useApi.js';

// This pair can also be told apart by people with colour blindness.
const HEALTHY_COLOR = '#2f7d46';
const DISEASED_COLOR = '#e58e26';

function Charts({ byPlant, byDisease }) {
  // useMemo keeps the same objects between renders, so charts are not redrawn.
  const plantChart = useMemo(() => ({
    labels: byPlant.map((item) => item.plant),
    series: [
      { label: 'Healthy', color: HEALTHY_COLOR, values: byPlant.map((item) => item.healthy) },
      { label: 'Diseased', color: DISEASED_COLOR, values: byPlant.map((item) => item.diseased) },
    ],
    summary: `Detections by plant. ${byPlant
      .map((item) => `${item.plant}: ${item.healthy} healthy, ${item.diseased} diseased`).join('. ')}.`,
  }), [byPlant]);

  const diseaseChart = useMemo(() => ({
    // A list makes Chart.js write the plant on a second line, which fits on phones.
    labels: byDisease.map((item) => [item.disease, item.plant]),
    series: [{ label: 'Detections', color: DISEASED_COLOR, values: byDisease.map((item) => item.count) }],
    summary: `Disease distribution. ${byDisease
      .map((item) => `${item.disease} on ${item.plant}: ${item.count}`).join('. ')}.`,
  }), [byDisease]);

  return (
    <div className="grid grid-2">
      <section className="card">
        <h2>Detections by plant</h2>
        <BarChart {...plantChart} />
      </section>
      <section className="card">
        <h2>Disease distribution</h2>
        {byDisease.length > 0
          ? <BarChart {...diseaseChart} />
          : <p className="muted">No diseased leaves in your history.</p>}
      </section>
    </div>
  );
}

export default function Dashboard() {
  const { data, error } = useApi(getStatistics);

  let content = null;
  if (!data) {
    content = !error && <Loading>Loading statistics…</Loading>;
  } else if (data.total === 0) {
    content = (
      <EmptyState icon="chart" title="No statistics yet" text="Charts will appear here after you check a leaf.">
        <Link to="/detect" className="btn btn-primary">Start detection</Link>
      </EmptyState>
    );
  } else {
    content = (
      <>
        <dl className="grid grid-3">
          {[['Total detections', data.total], ['Healthy plants', data.healthy], ['Diseased plants', data.diseased]]
            .map(([label, value]) => (
              <div className="card stat" key={label}><dt>{label}</dt><dd>{value}</dd></div>
            ))}
        </dl>
        <Charts byPlant={data.by_plant} byDisease={data.by_disease} />
        <section className="card">
          <h2>Recent detections</h2>
          <ul className="recent-list">
            {data.recent.map((item) => (
              <li key={item.id}>
                <img src={item.image_url} alt="" width="48" height="48" />
                <span>
                  <strong>{item.is_healthy ? 'No disease detected' : item.disease}</strong>
                  <br />{item.plant}
                </span>
                <span>{formatPercent(item.confidence)}</span>
                <time className="muted" dateTime={item.created_at}>{formatDate(item.created_at)}</time>
              </li>
            ))}
          </ul>
          <Link to="/history">See the full history</Link>
        </section>
      </>
    );
  }

  return (
    <div className="container page">
      <PageHeader title="Dashboard">A summary of your saved detections.</PageHeader>
      {error && <p className="alert alert-error" role="alert">{error}</p>}
      {content}
    </div>
  );
}
