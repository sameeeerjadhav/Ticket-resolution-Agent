/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: {
          950: "#0b1220",
          900: "#132033",
          700: "#334155",
          500: "#64748b",
          300: "#cbd5e1",
          100: "#e8eef7",
          50: "#f5f8fc",
        },
        brand: {
          50: "#eef5ff",
          100: "#d9e8ff",
          200: "#bcd6ff",
          400: "#5b8def",
          500: "#3b72e8",
          600: "#245fe0",
          700: "#1a4fc4",
          800: "#183f98",
          900: "#1a356f",
        },
        soft: {
          mint: "#e8f7f1",
          amber: "#fff6e8",
          rose: "#fff1f2",
        },
      },
      fontFamily: {
        sans: ['"Source Sans 3"', "Segoe UI", "sans-serif"],
        display: ['"Sora"', "Segoe UI", "sans-serif"],
      },
      boxShadow: {
        panel: "0 1px 2px rgba(15, 23, 42, 0.04), 0 8px 24px rgba(36, 95, 224, 0.06)",
        lift: "0 10px 30px rgba(26, 79, 196, 0.12)",
      },
      keyframes: {
        "fade-up": {
          "0%": { opacity: "0", transform: "translateY(10px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        "fade-in": {
          "0%": { opacity: "0" },
          "100%": { opacity: "1" },
        },
        "soft-pulse": {
          "0%, 100%": { opacity: "0.45" },
          "50%": { opacity: "1" },
        },
      },
      animation: {
        "fade-up": "fade-up 0.45s ease-out both",
        "fade-in": "fade-in 0.35s ease-out both",
        "soft-pulse": "soft-pulse 1.4s ease-in-out infinite",
      },
    },
  },
  plugins: [],
};
