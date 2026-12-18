/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: ["class"],
  content: [
    "./pages/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./app/**/*.{ts,tsx}",
    "./src/**/*.{ts,tsx,html}",
    "./dashboard/**/*.{html,js}"
  ],
  theme: {
    extend: {
      colors: {
        background: "var(--bg-0)",
        foreground: "var(--text-100)",
        bg: {
          0: "var(--bg-0)",
          100: "var(--bg-100)",
          200: "var(--bg-200)",
          300: "var(--bg-300)",
        },
        text: {
          100: "var(--text-100)",
          200: "var(--text-200)",
          300: "var(--text-300)",
          400: "var(--text-400)",
        }
      },
      fontFamily: {
        serif: ["Instrument Serif", "Georgia", "serif"],
        sans: ["Inter", "system-ui", "sans-serif"],
      },
      keyframes: {
        fadeSlideIn: {
          "0%": { opacity: "0", transform: "translateY(20px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
      },
      animation: {
        "fade-slide-in-1": "fadeSlideIn 0.6s ease-out forwards",
        "fade-slide-in-2": "fadeSlideIn 0.8s ease-out forwards",
        "fade-slide-in-3": "fadeSlideIn 1.0s ease-out forwards",
        "fade-slide-in-4": "fadeSlideIn 1.2s ease-out forwards",
      },
      borderRadius: {
        DEFAULT: "var(--radius)",
      }
    },
  },
  plugins: [],
}
