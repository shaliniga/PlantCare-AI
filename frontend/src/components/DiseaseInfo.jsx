function Section({ title, items }) {
  if (items.length === 0) return null; // a healthy plant has no causes
  return (
    <section>
      <h3>{title}</h3>
      <ul>{items.map((item) => <li key={item}>{item}</li>)}</ul>
    </section>
  );
}

// Used on the result page and in the disease library.
export default function DiseaseInfo({ disease }) {
  const { is_healthy: isHealthy } = disease;
  return (
    <div className="disease-info">
      <p>{disease.description}</p>
      <div className="grid grid-2">
        <Section title={isHealthy ? 'Signs of a healthy leaf' : 'Symptoms'} items={disease.symptoms} />
        <Section title="Possible causes" items={disease.causes} />
        <Section title={isHealthy ? 'What to do now' : 'General treatment'} items={disease.treatment} />
        <Section title="Prevention" items={disease.prevention} />
      </div>
      <p className="alert alert-info">
        This is general information. Products and rules differ between countries. Ask a local
        agricultural expert, and follow the product label, before using any chemical.
      </p>
      <h3>Sources</h3>
      <ul>
        {disease.references.map((link) => (
          <li key={link.url}><a href={link.url} target="_blank" rel="noreferrer">{link.title}</a></li>
        ))}
      </ul>
    </div>
  );
}
