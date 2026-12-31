import { Link } from 'react-router-dom';
import Icon from '../components/Icon.jsx';
import { CLASSES, PLANTS } from '../data/classes.js';

const STEPS = [
  { title: 'Add a photo', text: 'Upload a clear photo of one leaf, or take one with your camera.' },
  { title: 'The model checks it', text: 'A trained image model compares the leaf with the 10 categories it knows.' },
  { title: 'Read the result', text: 'See the likely disease, the confidence and what you can do next.' },
];

const FEATURES = [
  { icon: 'camera', title: 'Upload or capture', text: 'Drag in a file, browse for one or use your camera.' },
  { icon: 'leaf', title: 'Clear guidance', text: 'Symptoms, causes, treatment and prevention for each disease.' },
  { icon: 'history', title: 'Detection history', text: 'Search, filter and manage your previous results.' },
  { icon: 'chart', title: 'Dashboard', text: 'See patterns across your saved detections.' },
];

export default function Home() {
  return (
    <>
      <title>PlantCare AI | Plant disease detection</title>

      <section className="hero">
        <div className="container hero-inner">
          <div>
            <h1>Find out what is wrong with your plant’s leaf</h1>
            <p>
              PlantCare AI uses machine learning to recognise common leaf diseases in
              tomato, potato and bell pepper plants from a single photo.
            </p>
            <div className="button-row">
              <Link to="/detect" className="btn btn-light">Start detection</Link>
              <Link to="/library" className="btn btn-outline-light">Browse diseases</Link>
            </div>
          </div>
          <svg className="hero-art" viewBox="0 0 320 300" aria-hidden="true">
            <path className="leaf-shape" d="M264 40C140 38 58 92 58 176c0 52 38 84 82 84 86 0 128-96 124-220Z" />
            <path className="leaf-vein" d="M46 282C84 206 146 140 222 84M104 201l-6-58M147 154l-4-56M112 193l64 14M158 143l66 8" />
            <circle className="leaf-spot" cx="186" cy="182" r="15" />
            <circle className="leaf-spot" cx="122" cy="226" r="10" />
            <circle className="leaf-spot" cx="206" cy="118" r="8" />
            <path className="scan-corner" d="M22 62V22h40M258 22h40v40M298 238v40h-40M62 278H22v-40" />
          </svg>
        </div>
      </section>

      <section className="section container">
        <h2>Supported plants</h2>
        <div className="grid grid-3">
          {PLANTS.map((plant) => (
            <article className="card" key={plant}>
              <h3>{plant}</h3>
              <ul className="tag-list">
                {CLASSES.filter((item) => item.plant === plant).map((item) => (
                  <li key={item.className} className={item.isHealthy ? 'tag tag-healthy' : 'tag'}>
                    {item.name}
                  </li>
                ))}
              </ul>
            </article>
          ))}
        </div>
      </section>

      <section className="section section-tint">
        <div className="container">
          <h2>How it works</h2>
          <ol className="steps">
            {STEPS.map((step) => (
              <li key={step.title}>
                <h3>{step.title}</h3>
                <p>{step.text}</p>
              </li>
            ))}
          </ol>
        </div>
      </section>

      <section className="section container">
        <h2>Features</h2>
        <div className="grid grid-4">
          {FEATURES.map((feature) => (
            <article className="feature" key={feature.title}>
              <Icon name={feature.icon} />
              <h3>{feature.title}</h3>
              <p>{feature.text}</p>
            </article>
          ))}
        </div>
      </section>
    </>
  );
}
