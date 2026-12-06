"use client";

import dynamic from "next/dynamic";
import { useEffect, useRef, useState, type ReactNode } from "react";
import type { Repo } from "@/lib/github";
import { useReducedMotion } from "@/lib/useReducedMotion";

const HallScene = dynamic(() => import("./HallScene"), { ssr: false });
const date = new Intl.DateTimeFormat("pt-BR", { dateStyle: "medium", timeZone: "UTC" });

function hasWebGL(): boolean {
  try {
    return !!document.createElement("canvas").getContext("webgl2");
  } catch {
    return false;
  }
}

// Scroll through a tall section; a sticky 3D hall walks past one project per step.
// Reduced motion or no WebGL gets the plain card grid (children) instead.
export function ProjectHall({ repos, children }: { repos: Repo[]; children: ReactNode }) {
  const still = useReducedMotion();
  const [gl, setGl] = useState(false);
  const section = useRef<HTMLDivElement>(null);
  const progress = useRef(0);
  const [active, setActive] = useState(0);

  useEffect(() => setGl(hasWebGL()), []);

  useEffect(() => {
    if (still || !gl) return;
    const onScroll = () => {
      const el = section.current;
      if (!el) return;
      const r = el.getBoundingClientRect();
      const p = Math.min(1, Math.max(0, -r.top / (r.height - innerHeight)));
      progress.current = p;
      setActive(Math.round(p * (repos.length - 1)));
    };
    onScroll();
    addEventListener("scroll", onScroll, { passive: true });
    return () => removeEventListener("scroll", onScroll);
  }, [still, gl, repos.length]);

  if (still || !gl) return <>{children}</>;

  const repo = repos[active];
  return (
    <div ref={section} className="hall" style={{ height: `${repos.length * 70 + 60}vh` }}>
      <div className="hall-stage">
        <HallScene repos={repos} progress={progress} active={active} />
        <div className="hall-card" aria-live="polite">
          <p className="hall-count">
            {active + 1} / {repos.length}
          </p>
          <h3>{repo.name}</h3>
          <p>{repo.description ?? "Sem descrição."}</p>
          <small>
            {repo.language ?? "—"} · ★ {repo.stars} · {date.format(new Date(repo.pushedAt))}
          </small>
          <a className="btn" href={repo.url}>
            Abrir repositório ↗
          </a>
        </div>
        <ol className="hall-dots" aria-label="Projetos">
          {repos.map((r, i) => (
            <li key={r.name} className={i === active ? "on" : undefined}>
              <a href={r.url}>{r.name}</a>
            </li>
          ))}
        </ol>
        <p className="hall-hint">role para caminhar pelo hall · clique numa constelação para abrir</p>
      </div>
    </div>
  );
}
