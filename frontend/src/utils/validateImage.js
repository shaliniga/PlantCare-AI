export const MAX_SIZE_MB = 5;
const ALLOWED_TYPES = ['image/jpeg', 'image/png'];
const ALLOWED_EXTENSIONS = /\.(jpe?g|png)$/i;

// Returns an error message, or null when the file is acceptable.
// This gives quick feedback only. The server repeats the checks,
// because browser checks can be bypassed.
export function validateImage(file) {
  if (!ALLOWED_TYPES.includes(file.type) || !ALLOWED_EXTENSIONS.test(file.name)) {
    return 'This file type is not supported. Choose a JPG, JPEG or PNG image.';
  }
  if (file.size === 0) {
    return 'This file is empty. Choose another image.';
  }
  if (file.size > MAX_SIZE_MB * 1024 * 1024) {
    return `This image is larger than ${MAX_SIZE_MB} MB. Choose a smaller image.`;
  }
  return null;
}
