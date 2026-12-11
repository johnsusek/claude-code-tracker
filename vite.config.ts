import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import strings from "./src/strings.json";

export default defineConfig({
  base: "./",
  plugins: [
    vue(),
    {
      name: "page-strings",
      transformIndexHtml: (html) => html.replace("%PAGE_TITLE%", strings.page.title).replace("%PAGE_DESCRIPTION%", strings.page.description),
    },
  ],
  build: { modulePreload: false },
});
