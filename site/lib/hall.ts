import type { Vec3 } from "./stack";

export const SPACING = 7; // distance between frames along the hall
export const START_Z = 6; // camera z before the first frame
export const FRAME = { w: 2.8, h: 1.9 };

export const LANG_COLOR: Readonly<Record<string, string>> = {
  Python: "#FC3B7F",
  Rust: "#FFC24B",
  TypeScript: "#7FD4FF",
  JavaScript: "#7FD4FF",
  Java: "#FEF1CF",
};

export function frameSpot(i: number): { pos: Vec3; side: 1 | -1 } {
  const side = i % 2 === 0 ? -1 : 1;
  return { pos: [side * 2.4, 1.6, -i * SPACING], side };
}

function rng(seed: string) {
  let h = 2166136261;
  for (const c of seed) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
  return () => {
    h = Math.imul(h ^ (h >>> 15), 2246822507);
    h = Math.imul(h ^ (h >>> 13), 3266489909);
    return ((h ^= h >>> 16) >>> 0) / 4294967296;
  };
}

// Each repo gets its own constellation, stable across builds: 5-7 stars chained nearest-first.
export function constellation(name: string): Vec3[] {
  const r = rng(name);
  const want = 5 + Math.floor(r() * 3);
  const pts: Vec3[] = [];
  // rejection sampling keeps stars apart so no constellation collapses into a clump
  for (let tries = 0; pts.length < want && tries < 200; tries++) {
    const x = (r() - 0.5) * (FRAME.w - 0.5);
    const y = (r() - 0.5) * (FRAME.h - 0.5);
    if (pts.every(([px, py]) => Math.hypot(px - x, py - y) > 0.5)) pts.push([x, y, 0.02]);
  }
  const path = [pts.shift()!];
  while (pts.length) {
    const [lx, ly] = path[path.length - 1];
    let best = 0;
    pts.forEach(([x, y], i) => {
      const [bx, by] = pts[best];
      if (Math.hypot(x - lx, y - ly) < Math.hypot(bx - lx, by - ly)) best = i;
    });
    path.push(pts.splice(best, 1)[0]);
  }
  return path;
}
