export type Area = "dados" | "backend" | "ia" | "devops";

export type Tool = { id: string; label: string; area: Area };

export const AREAS: Record<Area, { title: string; color: string }> = {
  dados: { title: "Dados", color: "#FC3B7F" },
  backend: { title: "Backend", color: "#FEF1CF" },
  ia: { title: "IA", color: "#7FD4FF" },
  devops: { title: "DevOps", color: "#FFC24B" },
};

export const TOOLS: readonly Tool[] = [
  { id: "python", label: "Python", area: "dados" },
  { id: "sql", label: "SQL", area: "dados" },
  { id: "polars", label: "Polars", area: "dados" },
  { id: "pandas", label: "Pandas", area: "dados" },
  { id: "duckdb", label: "DuckDB", area: "dados" },
  { id: "rust", label: "Rust", area: "backend" },
  { id: "java", label: "Java", area: "backend" },
  { id: "typescript", label: "TypeScript", area: "backend" },
  { id: "fastapi", label: "FastAPI", area: "backend" },
  { id: "spring-boot", label: "Spring Boot", area: "backend" },
  { id: "langchain", label: "LangChain", area: "ia" },
  { id: "langgraph", label: "LangGraph", area: "ia" },
  { id: "rag", label: "RAG", area: "ia" },
  { id: "claude-code", label: "Claude Code", area: "ia" },
  { id: "docker", label: "Docker", area: "devops" },
  { id: "cloudflare", label: "Cloudflare", area: "devops" },
  { id: "dns", label: "DNS", area: "devops" },
  { id: "cicd", label: "Git CI/CD", area: "devops" },
  { id: "shell", label: "Shell", area: "devops" },
];

// Which tools meet in day-to-day work (same idea as the README constellation).
export const EDGES: readonly (readonly [string, string])[] = [
  ["python", "pandas"], ["python", "polars"], ["python", "fastapi"], ["python", "sql"], ["pandas", "polars"],
  ["duckdb", "polars"], ["duckdb", "sql"], ["polars", "rust"], ["fastapi", "sql"], ["java", "spring-boot"],
  ["spring-boot", "sql"], ["typescript", "fastapi"], ["python", "langchain"], ["langchain", "langgraph"],
  ["langchain", "rag"], ["rag", "duckdb"], ["langgraph", "claude-code"], ["claude-code", "cicd"],
  ["docker", "fastapi"], ["docker", "cloudflare"], ["cloudflare", "dns"], ["docker", "cicd"],
  ["shell", "cicd"], ["cicd", "rust"], ["cicd", "spring-boot"],
];

export type Vec3 = [number, number, number];

const CENTERS: Record<Area, Vec3> = {
  dados: [-1.8, 1.45, 0.5],
  backend: [1.8, 1.45, -0.5],
  ia: [-1.6, -1.45, -0.6],
  devops: [1.7, -1.45, 0.6],
};

// Deterministic layout: each area is a small ring around its center.
export const POSITIONS: Readonly<Record<string, Vec3>> = Object.fromEntries(
  (Object.keys(CENTERS) as Area[]).flatMap((area) => {
    const group = TOOLS.filter((t) => t.area === area);
    const [cx, cy, cz] = CENTERS[area];
    return group.map((t, i) => {
      const a = (i / group.length) * Math.PI * 2;
      return [t.id, [cx + Math.cos(a) * 1.05, cy + Math.sin(a) * 0.85, cz + Math.sin(a * 2) * 0.7] as Vec3];
    });
  }),
);
