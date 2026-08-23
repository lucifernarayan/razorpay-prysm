/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "#090D16",
        surface: "#111827",
        panel: "#1F2937",
        border: "#374151",
        accent: "#3B82F6",
        emerald: {
          500: "#10B981",
          600: "#059669"
        }
      },
    },
  },
  plugins: [],
};
