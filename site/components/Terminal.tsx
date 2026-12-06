"use client";

import { useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from "react";

type Line = { text: string; kind: "cmd" | "out" | "dim" | "err" };

const ANILIST = `query{User(name:"03s9"){statistics{anime{count episodesWatched minutesWatched}manga{count chaptersRead}}favourites{anime(perPage:5){nodes{title{romaji}}}manga(perPage:5){nodes{title{romaji}}}}}
a:Page(perPage:5){mediaList(userName:"03s9",status:CURRENT,type:ANIME){progress media{title{romaji}}}}}`;

type AniList = {
  User: {
    statistics: { anime: { count: number; episodesWatched: number; minutesWatched: number }; manga: { count: number; chaptersRead: number } };
    favourites: { anime: { nodes: { title: { romaji: string } }[] }; manga: { nodes: { title: { romaji: string } }[] } };
  };
  a: { mediaList: { progress: number; media: { title: { romaji: string } } }[] };
};

async function anilist(): Promise<AniList> {
  const res = await fetch("https://graphql.anilist.co", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query: ANILIST }),
  });
  if (!res.ok) throw new Error(String(res.status));
  return ((await res.json()) as { data: AniList }).data;
}

const COMMANDS: Record<string, () => string[] | Promise<string[]>> = {
  help: () => [
    "comandos:",
    "  whoami        quem sou eu",
    "  stack         ferramentas por área",
    "  cat gostos    anime/mangá (AniList)",
    "  now           o que estou assistindo",
    "  contact       onde me achar",
    "  clear         limpa a tela",
  ],
  whoami: () => ["Vitor Góngora (03s9)", "dados · backend · IA · DevOps"],
  stack: () => [
    "dados    Python · SQL · Polars · Pandas · DuckDB",
    "backend  Rust · Java · TypeScript · FastAPI · Spring Boot",
    "ia       LangChain · LangGraph · RAG · Claude Code",
    "devops   Docker · Cloudflare · DNS · Git CI/CD · Shell",
  ],
  contact: () => ["linkedin: https://www.linkedin.com/in/vitor-g%C3%B3ngora-29243a386", "github:   https://github.com/03s9"],
  "cat gostos": async () => {
    const { User } = await anilist();
    const s = User.statistics;
    return [
      `anime: ${s.anime.count} títulos · ${s.anime.episodesWatched} episódios · ${Math.round(s.anime.minutesWatched / 60)} h`,
      `mangá: ${s.manga.count} títulos · ${s.manga.chaptersRead} capítulos`,
      "favoritos: " + [...User.favourites.anime.nodes, ...User.favourites.manga.nodes].map((n) => n.title.romaji).join(", "),
    ];
  },
  now: async () => {
    const { a } = await anilist();
    return a.mediaList.length ? a.mediaList.map((e) => `assistindo: ${e.media.title.romaji} (ep ${e.progress})`) : ["nada no momento"];
  },
};

export function Terminal() {
  const [lines, setLines] = useState<Line[]>([{ text: 'digite "help" para ver os comandos', kind: "dim" }]);
  const [value, setValue] = useState("");
  const history = useRef<string[]>([]);
  const cursor = useRef(0);
  const out = useRef<HTMLDivElement>(null);
  const push = (...l: Line[]) => setLines((prev) => [...prev, ...l]);

  useEffect(() => {
    out.current?.scrollTo({ top: out.current.scrollHeight });
  }, [lines]);

  async function run(e: FormEvent) {
    e.preventDefault();
    const cmd = value.trim().toLowerCase();
    setValue("");
    if (!cmd) return;
    history.current.push(cmd);
    cursor.current = history.current.length;
    if (cmd === "clear") return setLines([]);
    push({ text: `$ ${cmd}`, kind: "cmd" });
    const fn = COMMANDS[cmd];
    if (!fn) return push({ text: `comando não encontrado: ${cmd} (tente help)`, kind: "err" });
    try {
      push(...(await fn()).map((text): Line => ({ text, kind: "out" })));
    } catch {
      push({ text: "erro ao buscar dados (limite da API?)", kind: "err" });
    }
  }

  function onKey(e: KeyboardEvent<HTMLInputElement>) {
    const h = history.current;
    if (e.key === "ArrowUp" && cursor.current > 0) {
      e.preventDefault();
      setValue(h[--cursor.current]);
    } else if (e.key === "ArrowDown" && cursor.current < h.length) {
      e.preventDefault();
      setValue(h[++cursor.current] ?? "");
    }
  }

  return (
    <div className="term">
      <div ref={out} className="term-out" role="log" aria-live="polite" aria-label="Saída do terminal">
        {lines.map((l, i) => (
          <div key={i} className={l.kind}>
            {l.text}
          </div>
        ))}
      </div>
      <form onSubmit={run} className="term-form">
        <label htmlFor="term-input">$</label>
        <input
          id="term-input"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={onKey}
          autoComplete="off"
          spellCheck={false}
          placeholder="help"
        />
      </form>
    </div>
  );
}
