"use client";

import { Grid, Line, Stars } from "@react-three/drei";
import { Canvas, useFrame } from "@react-three/fiber";
import { useMemo, useRef, useState, type RefObject } from "react";
import { MathUtils, Vector3, type Group } from "three";
import type { Repo } from "@/lib/github";
import { FRAME, LANG_COLOR, SPACING, START_Z, constellation, frameSpot } from "@/lib/hall";

const OUTLINE: [number, number, number][] = [
  [-FRAME.w / 2, -FRAME.h / 2, 0], [FRAME.w / 2, -FRAME.h / 2, 0],
  [FRAME.w / 2, FRAME.h / 2, 0], [-FRAME.w / 2, FRAME.h / 2, 0], [-FRAME.w / 2, -FRAME.h / 2, 0],
];

function Frame({ repo, index, active }: { repo: Repo; index: number; active: boolean }) {
  const { pos, side } = frameSpot(index);
  const stars = useMemo(() => constellation(repo.name), [repo.name]);
  const color = LANG_COLOR[repo.language ?? ""] ?? "#FEF1CF";
  const group = useRef<Group>(null);
  const [hover, setHover] = useState(false);
  const lit = active || hover;

  useFrame((_, dt) => {
    const g = group.current;
    if (!g) return;
    const s = MathUtils.damp(g.scale.x, lit ? 1.08 : 1, 6, dt);
    g.scale.setScalar(s);
  });

  return (
    <group position={pos} rotation={[0, -side * 0.55, 0]}>
      <group ref={group}>
        <mesh
          onClick={() => window.open(repo.url, "_blank", "noopener")}
          onPointerOver={() => { setHover(true); document.body.style.cursor = "pointer"; }}
          onPointerOut={() => { setHover(false); document.body.style.cursor = ""; }}
        >
          <planeGeometry args={[FRAME.w, FRAME.h]} />
          <meshBasicMaterial color="#030f3d" />
        </mesh>
        <Line points={OUTLINE} color={color} lineWidth={lit ? 3 : 1.5} transparent opacity={lit ? 1 : 0.5} />
        <Line points={stars} color="#FEF1CF" lineWidth={1} transparent opacity={lit ? 0.8 : 0.3} />
        {stars.map((p, i) => (
          <mesh key={i} position={p}>
            <sphereGeometry args={[i === 0 ? 0.075 : 0.05, 16, 16]} />
            <meshBasicMaterial color={i === 0 ? color : "#FEF1CF"} transparent opacity={lit ? 1 : 0.55} />
          </mesh>
        ))}
      </group>
    </group>
  );
}

// Pillars on both walls between frames, so the space reads as a corridor.
function Pillars({ count }: { count: number }) {
  const zs = Array.from({ length: count + 1 }, (_, i) => -i * SPACING + SPACING / 2);
  return (
    <>
      {zs.flatMap((z) =>
        ([-1, 1] as const).map((side) => (
          <group key={`${z}${side}`} position={[side * 3.6, 2, z]}>
            <mesh>
              <boxGeometry args={[0.35, 4, 0.35]} />
              <meshBasicMaterial color="#0a2380" />
            </mesh>
            <mesh position={[0, 2.02, 0]}>
              <boxGeometry args={[0.37, 0.04, 0.37]} />
              <meshBasicMaterial color="#FC3B7F" />
            </mesh>
          </group>
        )),
      )}
    </>
  );
}

// Camera walks down the hall with scroll and turns toward the frame it is passing.
function Walker({ progress, count }: { progress: RefObject<number>; count: number }) {
  const look = useRef(new Vector3(0, 1.6, START_Z - 6));
  const target = useRef(new Vector3());
  useFrame(({ camera, pointer, size }, dt) => {
    const p = progress.current * (count - 1);
    const i = Math.round(p);
    const { pos } = frameSpot(i);
    const backoff = Math.max(0, 1.3 - size.width / size.height) * 3; // narrow screens stand further back
    const z = START_Z - 2 - p * SPACING + backoff;
    camera.position.x = MathUtils.damp(camera.position.x, pos[0] * -0.25, 3, dt);
    camera.position.y = MathUtils.damp(camera.position.y, 1.6 + Math.sin(z * 1.4) * 0.03, 3, dt);
    camera.position.z = MathUtils.damp(camera.position.z, z, 4, dt);
    target.current.set(pos[0] * 0.7 + pointer.x * 0.8, pos[1] + pointer.y * 0.3, pos[2] + 0.5);
    look.current.lerp(target.current, 1 - Math.exp(-3 * dt));
    camera.lookAt(look.current);
  });
  return null;
}

export default function HallScene({ repos, progress, active }: { repos: Repo[]; progress: RefObject<number>; active: number }) {
  const depth = repos.length * SPACING + 20;
  return (
    <Canvas
      camera={{ position: [0, 1.6, START_Z], fov: 60 }}
      dpr={[1, 2]}
      aria-label="Hall 3D dos projetos: cada repositório é uma constelação na parede; role a página para caminhar"
      role="img"
    >
      <color attach="background" args={["#061A63"]} />
      <fog attach="fog" args={["#061A63", 6, 26]} />
      <Stars radius={40} depth={20} count={1200} factor={2.5} fade speed={0.4} />
      <Grid
        position={[0, 0, -depth / 2 + START_Z]}
        args={[12, depth]}
        cellSize={0.6}
        cellThickness={0.6}
        cellColor="#2a3f9a"
        sectionSize={SPACING}
        sectionThickness={1.2}
        sectionColor="#FC3B7F"
        fadeDistance={30}
      />
      {repos.map((r, i) => (
        <Frame key={r.name} repo={r} index={i} active={i === active} />
      ))}
      <Pillars count={repos.length} />
      <Walker progress={progress} count={repos.length} />
    </Canvas>
  );
}
