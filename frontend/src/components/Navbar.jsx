import { useState } from 'react';
import { Link, NavLink } from 'react-router-dom';
import Icon from './Icon.jsx';

const LINKS = [
  { to: '/', label: 'Home' },
  { to: '/detect', label: 'Detect' },
  { to: '/history', label: 'History' },
  { to: '/dashboard', label: 'Dashboard' },
  { to: '/library', label: 'Disease Library' },
  { to: '/about', label: 'About' },
];

export default function Navbar() {
  const [open, setOpen] = useState(false);
  const close = () => setOpen(false);

  return (
    <header className="navbar">
      <div className="container navbar-inner">
        <Link to="/" className="brand" onClick={close}>
          <img src="/favicon.svg" alt="" width="32" height="32" />
          PlantCare AI
        </Link>
        <button
          type="button"
          className="nav-toggle"
          aria-expanded={open}
          aria-controls="main-nav"
          aria-label={open ? 'Close menu' : 'Open menu'}
          onClick={() => setOpen(!open)}
        >
          <Icon name={open ? 'close' : 'menu'} />
        </button>
        {/* NavLink adds the "active" class and aria-current to the current page. */}
        <nav id="main-nav" className={open ? 'nav-links open' : 'nav-links'} aria-label="Main">
          {LINKS.map((link) => (
            <NavLink key={link.to} to={link.to} end onClick={close}>
              {link.label}
            </NavLink>
          ))}
        </nav>
      </div>
    </header>
  );
}
