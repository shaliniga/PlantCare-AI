import { Link, useParams } from 'react-router-dom';
import { getDisease } from '../api.js';
import DiseaseInfo from '../components/DiseaseInfo.jsx';
import Loading from '../components/Loading.jsx';
import PageHeader from '../components/PageHeader.jsx';
import { useApi } from '../utils/useApi.js';

export default function DiseaseDetail() {
  const { id } = useParams(); // from the address /library/:id
  const { data: disease, error } = useApi((signal) => getDisease(id, signal), id);

  let title = 'Disease library';
  if (disease) title = disease.is_healthy ? `Healthy ${disease.plant}` : `${disease.plant}: ${disease.name}`;

  return (
    <div className="container page">
      <p><Link to="/library">Back to the disease library</Link></p>
      <PageHeader title={title} />
      {error && <p className="alert alert-error" role="alert">{error}</p>}
      {!disease && !error && <Loading>Loading…</Loading>}
      {disease && (
        <section className="card">
          <h2>Overview</h2>
          <DiseaseInfo disease={disease} />
        </section>
      )}
    </div>
  );
}
