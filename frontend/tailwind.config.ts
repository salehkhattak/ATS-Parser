import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: ["class"],
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        slate: {
          50: "#29251F",
          100: "#302A22",
          200: "#3D3429",
          300: "#514437",
          400: "#655748",
          500: "#746657",
          600: "#A99781",
          700: "#C5B399",
          800: "#D8C8AF",
          900: "#F2E5CF",
          950: "#FAF0DC",
        },
        navy: {
          950: "#F8EED9",
          900: "#FFF6E4",
          850: "#F2E3C8",
          800: "#EDDCBD",
          700: "#E2CBA5",
        },
        sky: {
          300: "#A52D1D",
          400: "#D7482D",
          500: "#C83A24",
          600: "#A52D1D",
          950: "#642619",
        },
        emerald: {
          300: "#17615B",
          400: "#24786D",
          500: "#24786D",
        },
        amber: {
          300: "#825313",
          400: "#B87512",
          500: "#B87512",
        },
        rose: {
          300: "#A52D36",
          400: "#BC3542",
          500: "#BC3542",
        },
        accent: {
          DEFAULT: "#C83A24",
          cobalt: "#2563EB",
        },
      },
      fontFamily: {
        sans: ["var(--font-sans)", "Arial", "system-ui", "sans-serif"],
        mono: ["var(--font-mono)", "JetBrains Mono", "monospace"],
      },
    },
  },
  plugins: [],
};

export default config;
