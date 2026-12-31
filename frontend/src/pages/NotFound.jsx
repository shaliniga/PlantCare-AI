import { Link } from 'react-router-dom';
import PageHeader from '../components/PageHeader.jsx';

export default function NotFound() {
  return (
    <div className="container page">
      <PageHeader title="Page not found">The address may be wrong, or the page may have moved.</PageHeader>
      <Link to="/" className="btn btn-primary">Go to the home page</Link>
    </div>
  );
}
