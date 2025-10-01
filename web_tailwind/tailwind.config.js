/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './static/src/**/*.{js,xml}',
    './views/**/*.xml',
    '../**/static/src/**/*.{js,xml}',
    '../**/views/**/*.xml',
  ],
  theme: {
    extend: {},
  },
  plugins: [],
  important: true,
  corePlugins: {
    preflight: false,
  },
}