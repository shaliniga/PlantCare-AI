import { Link } from 'react-router-dom';

export default function Footer() {
  return (
    <footer className="footer">
      <div className="container footer-inner">
        <div>
          <strong>PlantCare AI</strong>
          <p>Final-year BSc Computer Science project.</p>
        </div>
        <p className="footer-note">
          Results are general guidance, not professional agricultural advice.{' '}
          <Link to="/about">Read about the limitations</Link>
        </p>
      </div>
    </footer>
  );
}
