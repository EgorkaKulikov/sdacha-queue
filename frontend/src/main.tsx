import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
// Дизайн-система — единственный источник стилей. Импортируем прямо из design/, без копий:
// правка токена у дизайнера сразу видна в приложении (design/DESIGN.md).
import "../../design/tokens.css";
import "../../design/components.css";
import "./app.css";
import { App } from "./App";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
