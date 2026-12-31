// The 10 categories the model will support.
// className is the exact PlantVillage folder name used for training.
export const CLASSES = [
  { className: 'Tomato___healthy', plant: 'Tomato', name: 'Healthy', isHealthy: true },
  { className: 'Tomato___Early_blight', plant: 'Tomato', name: 'Early Blight', isHealthy: false },
  { className: 'Tomato___Late_blight', plant: 'Tomato', name: 'Late Blight', isHealthy: false },
  { className: 'Tomato___Leaf_Mold', plant: 'Tomato', name: 'Leaf Mold', isHealthy: false },
  { className: 'Tomato___Bacterial_spot', plant: 'Tomato', name: 'Bacterial Spot', isHealthy: false },
  { className: 'Potato___healthy', plant: 'Potato', name: 'Healthy', isHealthy: true },
  { className: 'Potato___Early_blight', plant: 'Potato', name: 'Early Blight', isHealthy: false },
  { className: 'Potato___Late_blight', plant: 'Potato', name: 'Late Blight', isHealthy: false },
  { className: 'Pepper,_bell___healthy', plant: 'Bell Pepper', name: 'Healthy', isHealthy: true },
  { className: 'Pepper,_bell___Bacterial_spot', plant: 'Bell Pepper', name: 'Bacterial Spot', isHealthy: false },
];

export const PLANTS = ['Tomato', 'Potato', 'Bell Pepper'];
