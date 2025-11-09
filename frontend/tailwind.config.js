/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Claude-inspired color palette
        'claude-cream': '#F4EFE6',
        'claude-cream-light': '#FAF7F2',
        'claude-tan': '#E8DCC8',
        'claude-brown': '#2C2416',
        'claude-charcoal': '#1F1F1F',
        'claude-orange': '#D97706',
        'claude-orange-light': '#F59E0B',
        'claude-orange-dark': '#B45309',
      },
      fontFamily: {
        'serif': ['Georgia', 'Cambria', 'Times New Roman', 'serif'],
        'sans': ['system-ui', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
