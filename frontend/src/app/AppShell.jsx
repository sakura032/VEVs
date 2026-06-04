import { Suspense, useEffect, useMemo, useState } from "react";

import { appRoutes } from "./routes";
import LoadingState from "../shared/components/common/LoadingState";

function resolveRouteIdFromHash() {
  const rawHash = window.location.hash.replace(/^#/, "").trim();
  return appRoutes.some((route) => route.id === rawHash) ? rawHash : appRoutes[0].id;
}

export default function AppShell() {
  const [activeRouteId, setActiveRouteId] = useState(() => resolveRouteIdFromHash());

  useEffect(() => {
    const handleHashChange = () => {
      setActiveRouteId(resolveRouteIdFromHash());
    };
    window.addEventListener("hashchange", handleHashChange);
    return () => {
      window.removeEventListener("hashchange", handleHashChange);
    };
  }, []);

  const activeRoute = useMemo(
    () => appRoutes.find((route) => route.id === activeRouteId) ?? appRoutes[0],
    [activeRouteId],
  );
  const ActivePage = activeRoute.element;

  return (
    <div className="showcase-stage">
      <nav className="showcase-nav" aria-label="应用页面导航">
        <div className="showcase-nav__intro">
          <div className="showcase-nav__copy">
            <h1 className="showcase-nav__title">外泌体膜表面配体与靶细胞受体的特异性结合预测与可视化系统</h1>
          </div>
        </div>

        <div className="showcase-nav__routes">
          {appRoutes.map((route) => (
            <a
              key={route.id}
              href={`#${route.id}`}
              className={[
                "showcase-route-card",
                route.id === activeRoute.id ? "is-active" : "",
              ]
                .filter(Boolean)
                .join(" ")}
              aria-current={route.id === activeRoute.id ? "page" : undefined}
            >
              <span className="showcase-route-card__eyebrow">{route.eyebrow}</span>
              <strong className="showcase-route-card__title">{route.label}</strong>
              <span className="showcase-route-card__description">{route.description}</span>
            </a>
          ))}
        </div>
      </nav>

      <div className="showcase-stage__page">
        <Suspense
          fallback={
            <div className="app-shell">
              <LoadingState message="正在加载所选模块..." />
            </div>
          }
        >
          <ActivePage />
        </Suspense>
      </div>
    </div>
  );
}
