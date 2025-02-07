/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./src/**/*.{js,jsx,ts,tsx}", "./node_modules/flowbite/**/*.js"],
  theme: {
    extend: {
      colors: {
        primary: '#001f3f', // Moonblue primary color
        secondary: '#0074D9', // Moonblue secondary color
        accent: '#7FDBFF', // Moonblue accent color
        // Add more custom colors here if needed
      },
      fontFamily: {
        poppins: ["Poppins", "sans-serif"],
        rationale: ["Rationale", "sans-serif"],
      },
    },
  },
  plugins: [require("flowbite/plugin")],
};
