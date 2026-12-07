"use client";

import { Float, Html, Line, OrbitControls, Stars } from "@react-three/drei";
import { Canvas, useThree } from "@react-three/fiber";
import { useEffect, useMemo, useState } from "react";
import { AREAS, EDGES, POSITIONS, TOOLS, type Tool, type Vec3 } from "@/lib/stack";
import { StackFallback } from "./StackFallback";

function neighbours(id: string): Set<string> {
  const out = new Set([id]);
  for (const [a, b] of EDGES) {
    if (a === id) out.add(b);
    if (b === id) out.add(a);
  }
  return out;
}

function Node({ tool, dim, labels, onHover }: { tool: Tool; dim: boolean; labels: boolean; onHover: (id: string | null) => void }) {
  const color = AREAS[tool.area].color;
  return (
    <group position={POSITIONS[tool.id]}>
      <mesh onPointerOver={() => onHover(tool.id)} onPointerOut={() => onHover(null)}>
        <sphereGeometry args={[0.11, 24, 24]} />
        <meshStandardMaterial color={color} emissive={color} emissiveIntensity={dim ? 0.1 : 0.7} transparent opacity={dim ? 0.35 : 1} />
      </mesh>
      {labels && (
        <Html center position={[0, -0.24, 0]} zIndexRange={[20, 0]}>
          <span
            className="node-label"
            style={{ borderColor: color, opacity: dim ? 0.35 : 1 }}
            onPointerEnter={() => onHover(tool.id)}
            onPointerLeave={() => onHover(null)}
          >
            {tool.label}
          </span>
        </Html>
      )}
    </group>
  );
}

const FOV = 50;
const HALF_WIDTH = 3.4; // layout half-width (~3.1 units, see lib/stack.ts CENTERS) plus label room

// Back the camera off until the layout's width fits the canvas; 6.8 fits the height, nodes up to 1.3 units nearer the camera included.
function FitCamera() {
  const camera = useThree((s) => s.camera);
  const aspect = useThree((s) => s.size.width / s.size.height);
  useEffect(() => {
    const halfFov = Math.tan(((FOV / 2) * Math.PI) / 180);
    camera.position.setLength(Math.max(6.8, HALF_WIDTH / (halfFov * aspect)));
  }, [camera, aspect]);
  return null;
}

function Scene({ still }: { still: boolean }) {
  const [hovered, setHovered] = useState<string | null>(null);
  // shortcut: drei <Html> mounted in the Canvas' first commit loses its content (seen with drei 10.7.9 +
  // React 19.3; likely its root is re-created and the old root's deferred unmount wipes it). Mount labels one commit later; drop when drei fixes it.
  const [labels, setLabels] = useState(false);
  useEffect(() => setLabels(true), []);
  const lit = useMemo(() => (hovered ? neighbours(hovered) : null), [hovered]);

  const [base, hot] = useMemo(() => {
    const all: Vec3[] = [];
    const active: Vec3[] = [];
    for (const [a, b] of EDGES) {
      const pair = [POSITIONS[a], POSITIONS[b]];
      all.push(...pair);
      if (hovered && (a === hovered || b === hovered)) active.push(...pair);
    }
    return [all, active];
  }, [hovered]);

  return (
    <>
      <FitCamera />
      <ambientLight intensity={0.6} />
      <pointLight position={[4, 4, 6]} intensity={40} />
      <Stars radius={60} depth={30} count={1500} factor={3} fade speed={still ? 0 : 0.6} />
      <Float enabled={!still} speed={1.2} rotationIntensity={0.4} floatIntensity={0.6}>
        <Line points={base} segments color="#FEF1CF" lineWidth={1} transparent opacity={lit ? 0.12 : 0.35} />
        {hot.length > 0 && <Line points={hot} segments color="#FEF1CF" lineWidth={2.5} />}
        {TOOLS.map((t) => (
          <Node key={t.id} tool={t} dim={lit !== null && !lit.has(t.id)} labels={labels} onHover={setHovered} />
        ))}
      </Float>
      <OrbitControls enableZoom={false} enablePan={false} autoRotate={!still && hovered === null} autoRotateSpeed={0.6} />
    </>
  );
}

export default function Constellation({ still }: { still: boolean }) {
  return (
    <Canvas
      camera={{ position: [0, 0, 6.2], fov: FOV }}
      dpr={[1, 2]}
      frameloop={still ? "demand" : "always"}
      fallback={<StackFallback />}
      aria-label="Constelação 3D da stack: ferramentas agrupadas em dados, backend, IA e DevOps, ligadas pelo uso no dia a dia"
    >
      <Scene still={still} />
    </Canvas>
  );
}
