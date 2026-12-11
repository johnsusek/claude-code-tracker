import { createApp } from "vue";
import App from "./App.vue";
import { load } from "./data";
import { format, strings } from "./strings";
import "./style.css";

try {
  await load();
  createApp(App).mount("#app");
} catch (error) {
  let report = document.createElement("p");
  report.className = "load-error";
  report.textContent = format(strings.site.loadError, { error: String(error) });
  document.getElementById("app")?.replaceChildren(report);
}
