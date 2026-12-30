/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        forest: {
          DEFAULT: "#0D261D",
          950: "#071611",
          900: "#0D261D",
          800: "#123529",
          700: "#194737",
          600: "#245E4A",
        },
        ivory: {
          DEFAULT: "#F6F4EC",
          50: "#FCFBF7",
          100: "#F6F4EC",
          200: "#ECE8DC",
        },
        charcoal: {
          DEFAULT: "#151A17",
          900: "#151A17",
          800: "#232A26",
          700: "#353E38",
        },
        sage: {
          DEFAULT: "#5E7766",
          100: "#EDF2EE",
          200: "#D9E3DA",
          300: "#B8C9BB",
          400: "#8CA391",
          500: "#5E7766",
          600: "#475B4E",
        },
        limeaccent: {
          DEFAULT: "#B8F25A",
          300: "#D3FA91",
          400: "#B8F25A",
          500: "#9BE02F",
          600: "#78B51A",
        },
      },
      fontFamily: {
        sans: [
          '"Plus Jakarta Sans"',
          '"Inter"',
          "system-ui",
          "-apple-system",
          "BlinkMacSystemFont",
          '"Segoe UI"',
          "sans-serif",
        ],
        display: [
          '"Space Grotesk"',
          '"Plus Jakarta Sans"',
          "system-ui",
          "sans-serif",
        ],
      },
      boxShadow: {
        soft: "0 4px 24px -6px rgba(13, 38, 29, 0.08)",
        elevated: "0 12px 40px -12px rgba(13, 38, 29, 0.16)",
        lime: "0 8px 28px -6px rgba(184, 242, 90, 0.4)",
      },
    },
  },
  plugins: [],
};
