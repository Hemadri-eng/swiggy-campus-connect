/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#FFF4EB',
          100: '#FFE5CF',
          200: '#FFC89B',
          300: '#FFA45B',
          400: '#FF8A2B',
          500: '#FC8019',
          600: '#E46A07',
          700: '#BC5104',
        },
        ivory: '#FFFBF7',
        cream: '#F7F2EC',
        charcoal: '#1C1C1E',
        ink: '#282C3F',
        muted: '#686B78',
      },
      fontFamily: {
        sans: ['"Plus Jakarta Sans"', 'Inter', 'system-ui', '-apple-system', 'sans-serif'],
      },
      boxShadow: {
        card: '0 4px 20px -4px rgba(28, 28, 30, 0.06), 0 1px 3px rgba(28, 28, 30, 0.04)',
        cardHover: '0 14px 32px -8px rgba(252, 128, 25, 0.16), 0 4px 12px rgba(28, 28, 30, 0.06)',
        floating: '0 12px 32px -4px rgba(28, 28, 30, 0.18)',
      },
    },
  },
  plugins: [],
};
