"use client";

import dynamic from "next/dynamic";
import { useSyncExternalStore } from "react";
import { StackFallback } from "./StackFallback";

// three.js only loads in the browser, after the text has painted.
const Constellation = dynamic(() => import("./Constellation"), { ssr: false, loading: () => <StackFallback /> });

const QUERY = "(prefers-reduced-motion: reduce)";
function subscribe(cb: () => void) {
  const mq = matchMedia(QUERY);
  mq.addEventListener("change", cb);
  return () => mq.removeEventListener("change", cb);
}

export function SceneLoader() {
  const still = useSyncExternalStore(subscribe, () => matchMedia(QUERY).matches, () => true);
  return <Constellation still={still} />;
}
