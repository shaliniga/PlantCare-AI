// Small line icons, drawn in the current text colour. They are decorative,
// so screen readers skip them and nearby text carries the meaning.
const PATHS = {
  menu: 'M4 7h16M4 12h16M4 17h16',
  close: 'M6 6l12 12M18 6L6 18',
  upload: 'M12 16V4M7 9l5-5 5 5M4 16v4h16v-4',
  camera: 'M4 8h4l2-3h4l2 3h4v11H4zM12 16.5a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7z',
  leaf: 'M20 4C10 4 4 8 4 14c0 4 3 6 6 6 7 0 10-7 10-16zM4 21c2-5 6-9 10-11',
  history: 'M12 7v5l3 2M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z',
  chart: 'M4 20h16M7 16v-5M12 16V6M17 16v-8',
};

export default function Icon({ name }) {
  return (
    <svg className="icon" viewBox="0 0 24 24" aria-hidden="true">
      <path d={PATHS[name]} />
    </svg>
  );
}
