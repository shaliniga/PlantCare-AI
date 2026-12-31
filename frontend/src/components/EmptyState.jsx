import Icon from './Icon.jsx';

// Shown wherever there is no data yet. children is an optional button or link.
export default function EmptyState({ icon = 'leaf', title, text, children }) {
  return (
    <div className="empty-state">
      <Icon name={icon} />
      <h2>{title}</h2>
      <p>{text}</p>
      {children}
    </div>
  );
}
