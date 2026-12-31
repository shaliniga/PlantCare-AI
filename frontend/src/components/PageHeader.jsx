// React 19 moves <title> into the document head automatically.
export default function PageHeader({ title, children }) {
  return (
    <div className="page-header">
      <title>{`${title} | PlantCare AI`}</title>
      <h1>{title}</h1>
      {children && <p>{children}</p>}
    </div>
  );
}
