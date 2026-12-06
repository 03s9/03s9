"use client";

import dynamic from "next/dynamic";
import { useReducedMotion } from "@/lib/useReducedMotion";
import { StackFallback } from "./StackFallback";

// three.js only loads in the browser, after the text has painted.
const Constellation = dynamic(() => import("./Constellation"), { ssr: false, loading: () => <StackFallback /> });

export function SceneLoader() {
  return <Constellation still={useReducedMotion()} />;
}
