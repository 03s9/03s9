import { AREAS, TOOLS, type Area } from "@/lib/stack";

// Static stand-in for the 3D scene (no WebGL, or while it loads).
export function StackFallback() {
  return (
    <div className="scene-fallback">
      {(Object.keys(AREAS) as Area[]).map((area) => (
        <p key={area}>
          <b style={{ color: AREAS[area].color }}>{AREAS[area].title}</b>{" "}
          {TOOLS.filter((t) => t.area === area).map((t) => t.label).join(" · ")}
        </p>
      ))}
    </div>
  );
}
