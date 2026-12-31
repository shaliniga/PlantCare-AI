export default function Loading({ children }) {
  return (
    <p className="loading">
      <span className="spinner" aria-hidden="true" />
      {children}
    </p>
  );
}
