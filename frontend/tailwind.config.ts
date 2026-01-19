import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        infrastructure: '#8B4513',
        green: '#00FF00',
        road: '#787878',
        land: '#FFFF00',
        water: '#0000FF',
      },
    },
  },
  plugins: [],
};
export default config;
