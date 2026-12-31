import PageHeader from '../components/PageHeader.jsx';
import { PLANTS } from '../data/classes.js';

const STACK = [
  ['Frontend', 'React, JavaScript, HTML5, CSS3, Chart.js'],
  ['Backend', 'Python, Flask, REST API'],
  ['Database', 'SQLite'],
  ['Machine learning', 'TensorFlow, Keras, MobileNetV2, scikit-learn'],
];

export default function About() {
  return (
    <div className="container page page-narrow">
      <PageHeader title="About the project" />

      <section className="prose">
        <h2>Objective</h2>
        <p>
          Leaf diseases can look alike, and expert advice is not always close by. PlantCare AI
          gives growers and students a quick first opinion from a leaf photo, with general
          information about what to do next.
        </p>

        <h2>Supported plants</h2>
        <p>{PLANTS.join(', ')}. The model is designed for 10 categories across these plants.</p>

        <h2>Machine learning method</h2>
        <ol>
          <li>Select 10 categories from the public PlantVillage image dataset.</li>
          <li>Split the images into 70% training, 15% validation and 15% testing. Photos known to show the same leaf stay together.</li>
          <li>Start from MobileNetV2, a network already trained on ImageNet, and train a small new classifier on top. This is called transfer learning.</li>
          <li>Train a second small classifier that rejects photos that are not a leaf of a supported plant.</li>
          <li>Measure the finished model on test images it has never seen.</li>
        </ol>

        <h2>Technology</h2>
        <dl className="definition-list">
          {STACK.map(([area, tools]) => (
            <div key={area}><dt>{area}</dt><dd>{tools}</dd></div>
          ))}
        </dl>

        <h2>Limitations</h2>
        <ul>
          <li>A check rejects photos that are not a supported leaf, but leaves of similar plants can still pass and get a wrong result.</li>
          <li>The model learned from single leaves on plain backgrounds. On photos taken in gardens it is often wrong: only about 1 in 4 was correct in our test.</li>
          <li>A high confidence value does not guarantee a correct answer.</li>
          <li>Recommendations are general. Ask a local agricultural expert before using chemicals.</li>
        </ul>
      </section>
    </div>
  );
}
