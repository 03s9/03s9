import { PierEmbed } from "@/components/PierEmbed";
import { SceneLoader } from "@/components/SceneLoader";
import { Terminal } from "@/components/Terminal";
import { getRepos, type Repo } from "@/lib/github";
import { AREAS, TOOLS, type Area } from "@/lib/stack";

const BASE = process.env.NEXT_PUBLIC_BASE_PATH ?? "";
const LINKEDIN = "https://www.linkedin.com/in/vitor-g%C3%B3ngora-29243a386";
const REPOS_URL = "https://github.com/03s9?tab=repositories";
const date = new Intl.DateTimeFormat("pt-BR", { dateStyle: "medium", timeZone: "UTC" });

function Projects({ repos }: { repos: Repo[] | null }) {
  if (repos === null)
    return (
      <p className="note">
        Não consegui buscar os repositórios no último build. <a href={REPOS_URL}>Ver direto no GitHub ↗</a>
      </p>
    );
  if (repos.length === 0) return <p className="note">Nenhum repositório público ainda.</p>;
  return (
    <div className="grid">
      {repos.map((r) => (
        <a key={r.name} className="card" href={r.url}>
          <h3>{r.name}</h3>
          <p>{r.description ?? "Sem descrição."}</p>
          <small>
            {r.language ?? "—"} · ★ {r.stars} · {date.format(new Date(r.pushedAt))}
          </small>
        </a>
      ))}
    </div>
  );
}

export default async function Page() {
  const repos = await getRepos();
  return (
    <>
      <header className="hero">
        <div className="hero-text">
          <p className="kicker">03S9</p>
          <h1>Vitor Góngora</h1>
          <p className="role">Dados · Backend · IA · DevOps</p>
          <p className="lede">
            Pipelines de dados, APIs, agentes com RAG e, cada vez mais, a infra que coloca tudo isso no ar: Docker,
            Cloudflare, DNS e CI/CD.
          </p>
          <a className="btn" href={REPOS_URL}>Repositórios</a>
          <a className="btn alt" href={LINKEDIN}>LinkedIn</a>
        </div>
        <div className="hero-scene">
          <SceneLoader />
          <p className="hint">arraste para girar · passe o mouse num nó para ver as conexões</p>
        </div>
      </header>

      <nav className="nav" aria-label="Seções">
        <a href="#stack">Stack</a>
        <a href="#projetos">Projetos</a>
        <a href="#terminal">Terminal</a>
        <a href="#numeros">Números</a>
        <a href="#pier">Píer</a>
      </nav>

      <main>
        <section id="stack" className="about">
          <div className="hermes">
            <img src={`${BASE}/hermes.png`} alt="Ilustração de uma garota de fones segurando algo na mão" width={498} height={615} />
          </div>
          <div>
            <h2>Stack</h2>
            <p>
              Trabalho com engenharia de dados, backend e ferramentas de IA, e hoje subo minha própria infra numa VPS com
              Docker Compose, Postgres e Cloudflare Tunnel. Fora do código: anime, mangá e música.
            </p>
            <div className="areas">
              {(Object.keys(AREAS) as Area[]).map((area) => (
                <div key={area} className="area" style={{ borderTopColor: AREAS[area].color }}>
                  <h3>{AREAS[area].title}</h3>
                  <ul>
                    {TOOLS.filter((t) => t.area === area).map((t) => (
                      <li key={t.id}>{t.label}</li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>
          </div>
        </section>

        <section id="projetos">
          <h2>Projetos</h2>
          <Projects repos={repos} />
        </section>

        <section id="terminal">
          <h2>Terminal</h2>
          <Terminal />
        </section>

        <section id="numeros">
          <h2>Números</h2>
          <img
            className="dash"
            src="https://raw.githubusercontent.com/03s9/03s9/main/assets/generated/dashboard.svg"
            alt="Dashboard: linguagens mais usadas, números do GitHub e repositórios salvos"
          />
        </section>
      </main>

      <section id="pier" className="pier">
        <div className="pier-title">
          <p className="kicker">lo-fi · 3D</p>
          <h2>Píer</h2>
        </div>
        <PierEmbed src={`${BASE}/pier/`} poster={`${BASE}/pier-poster.jpg`} fullUrl={`${BASE}/pier/`} />
      </section>

      <footer className="foot">
        <a href="https://github.com/03s9/03s9">código do site</a> · Next.js + React Three Fiber
      </footer>
    </>
  );
}
