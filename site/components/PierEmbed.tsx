"use client";

import { useEffect, useRef, useState, useSyncExternalStore } from "react";

type Props = { src: string; poster: string; fullUrl: string };

const QUERY = "(min-width: 801px) and (prefers-reduced-motion: no-preference)";

function subscribe(cb: () => void) {
  const mq = matchMedia(QUERY);
  mq.addEventListener("change", cb);
  return () => mq.removeEventListener("change", cb);
}

function saveData(): boolean {
  if (!("connection" in navigator)) return false;
  const c = navigator.connection;
  return typeof c === "object" && c !== null && "saveData" in c && c.saveData === true;
}

function snapshot() {
  return matchMedia(QUERY).matches && !saveData();
}

export function PierEmbed({ src, poster, fullUrl }: Props) {
  const [inView, setInView] = useState(false);
  const [requested, setRequested] = useState(false);
  const [loaded, setLoaded] = useState(false);
  const [interactive, setInteractive] = useState(false);
  const autoload = useSyncExternalStore(subscribe, snapshot, () => false);
  const mounted = inView && (autoload || requested);
  const wrapRef = useRef<HTMLDivElement>(null);
  const frameRef = useRef<HTMLIFrameElement>(null);

  if (!mounted && (loaded || interactive)) {
    setLoaded(false);
    setInteractive(false);
  }

  useEffect(() => {
    const el = wrapRef.current;
    if (!el) return;
    const io = new IntersectionObserver(
      ([e]) => setInView((prev) => (e.intersectionRatio >= 0.25 ? true : !e.isIntersecting ? false : prev)),
      { threshold: [0, 0.25] },
    );
    io.observe(el);
    return () => io.disconnect();
  }, []);

  useEffect(() => {
    if (!interactive) return;
    const release = (e: KeyboardEvent) => {
      if (e.key === "Escape") setInteractive(false);
    };
    const inner = loaded ? frameRef.current?.contentWindow : null;
    window.addEventListener("keydown", release);
    inner?.addEventListener("keydown", release);
    return () => {
      window.removeEventListener("keydown", release);
      inner?.removeEventListener("keydown", release);
    };
  }, [interactive, loaded]);

  const label = !mounted ? "Carregar cena (~12 MB)" : interactive ? "Soltar" : "Interagir";
  const onClick = () => {
    if (!mounted) setRequested(true);
    else setInteractive((v) => !v);
  };

  return (
    <div ref={wrapRef} className="pier-embed" onPointerLeave={(e) => e.pointerType === "mouse" && setInteractive(false)}>
      {!loaded && <img className="pier-poster" src={poster} alt="" loading="lazy" />}
      {mounted && (
        <iframe
          ref={frameRef}
          className="pier-frame"
          title="Cena 3D: píer lo-fi com uma garota animada"
          src={src}
          style={{ pointerEvents: interactive ? "auto" : "none" }}
          onLoad={() => setLoaded(true)}
        />
      )}
      <button type="button" className={interactive ? "pier-btn small" : "pier-btn"} onClick={onClick}>
        {label}
      </button>
      <a className="pier-full" href={fullUrl}>tela cheia ↗</a>
    </div>
  );
}
