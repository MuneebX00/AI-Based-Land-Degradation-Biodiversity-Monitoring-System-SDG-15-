import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        healthy: {
          DEFAULT: "#2ECC71",
          dark: "#27AE60",
          muted: "rgba(46,204,113,0.15)",
        },
        "at-risk": {
          DEFAULT: "#F39C12",
          dark: "#D68910",
          muted: "rgba(243,156,18,0.15)",
        },
        degraded: {
          DEFAULT: "#E74C3C",
          dark: "#C0392B",
          muted: "rgba(231,76,60,0.15)",
        },
        surface: {
          DEFAULT: "#0f0f1a",
          card: "#1a1a2e",
          elevated: "#1e1e3a",
          border: "#2a2a4a",
          hover: "#252545",
        },
        primary: "#2ECC71",
        accent: "#3498DB",
      },
      fontFamily: {
        sans: ["Inter", "-apple-system", "BlinkMacSystemFont", "sans-serif"],
      },
      boxShadow: {
        card: "0 2px 12px rgba(0,0,0,0.4)",
        glow: "0 0 20px rgba(46,204,113,0.15)",
        "glow-orange": "0 0 20px rgba(243,156,18,0.15)",
        "glow-red": "0 0 20px rgba(231,76,60,0.15)",
      },
      borderRadius: {
        xl: "12px",
        "2xl": "16px",
      },
      animation: {
        "fade-in": "fadeIn 0.4s ease-out",
        "slide-up": "slideUp 0.4s ease-out",
        "count-up": "countUp 0.8s ease-out",
        pulse: "pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite",
      },
      keyframes: {
        fadeIn: {
          "0%": { opacity: "0" },
          "100%": { opacity: "1" },
        },
        slideUp: {
          "0%": { opacity: "0", transform: "translateY(12px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
      },
      backgroundImage: {
        "hero-gradient": "linear-gradient(135deg, #1e5631 0%, #27ae60 50%, #2ecc71 100%)",
        "card-gradient": "linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)",
      },
    },
  },
  plugins: [],
};

export default config;
