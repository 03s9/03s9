export type Repo = {
  name: string;
  description: string | null;
  language: string | null;
  url: string;
  stars: number;
  pushedAt: string;
};

type ApiRepo = {
  name: string;
  description: string | null;
  language: string | null;
  html_url: string;
  stargazers_count: number;
  pushed_at: string;
  fork: boolean;
  archived: boolean;
};

const USER = "03s9";

// Runs during `next build`. A failed fetch yields null so the page still builds.
export async function getRepos(): Promise<Repo[] | null> {
  const token = process.env.GH_TOKEN;
  try {
    const res = await fetch(`https://api.github.com/users/${USER}/repos?per_page=100&sort=pushed`, {
      headers: { Accept: "application/vnd.github+json", ...(token ? { Authorization: `Bearer ${token}` } : {}) },
    });
    if (!res.ok) throw new Error(`GitHub API ${res.status}`);
    const data = (await res.json()) as ApiRepo[];
    return data
      .filter((r) => !r.fork && !r.archived && r.name !== USER)
      .map((r) => ({
        name: r.name,
        description: r.description,
        language: r.language,
        url: r.html_url,
        stars: r.stargazers_count,
        pushedAt: r.pushed_at,
      }));
  } catch (err) {
    console.warn("getRepos failed, rendering fallback:", err);
    return null;
  }
}
