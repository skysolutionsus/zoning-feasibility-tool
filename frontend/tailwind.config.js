/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          navy: '#0B2545',
          blue: '#1565C0',
          sky: '#1E88E5',
          light: '#E3F2FD',
        }
      }
    },
  },
  plugins: [],
}
