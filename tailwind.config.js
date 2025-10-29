/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './templates/**/*.html',
    './juegos/templates/**/*.html',
    './usuarios/templates/**/*.html',
    './carrito/templates/**/*.html',
    './pedidos/templates/**/*.html',
    './pagos/templates/**/*.html',
    './reviews/templates/**/*.html',
    './static/js/**/*.js',
  ],
  theme: {
    extend: {
      colors: {
        'game-dark': '#0f172a',
        'game-darker': '#020617',
        'game-card': '#1e293b',
        'game-primary': '#6366f1',
        'game-accent': '#8b5cf6',
      },
      fontFamily: {
        'gaming': ['Orbitron', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
