/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        studio: {
          bg: "#070B14",
          surface: "#0D1323",
          card: "#111A2E",
          border: "#1E293B",
          violet: "#7C3AED",
          cyan: "#06B6D4",
        },
      },
      fontFamily: {
        sans: ["Inter", "Nirmala UI", "Segoe UI", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
