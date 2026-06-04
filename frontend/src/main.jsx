import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

import "./shared/styles/index.css";
import AppShell from "./app/AppShell.jsx";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <AppShell />
  </StrictMode>,
);
