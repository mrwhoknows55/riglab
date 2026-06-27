// Talks to the FastAPI backend (see ../api). For this MVP the /generate
// endpoint may not exist yet, so we always resolve to a friendly "coming soon"
// result — whether the request succeeds, fails, or the backend is offline.

export const API_BASE = "http://localhost:8000";

export interface GenerateRequest {
  prompt: string;
  budget?: string;
}

export interface BuildResult {
  status: "coming_soon";
  message: string;
  received: GenerateRequest;
  queuePosition: number;
  eta: string;
}

const FLAVOR = [
  "Spec received. Our silicon oracle is still warming up its fans.",
  "Build queued. The AI is currently negotiating with the GPU cartel.",
  "Locked in. Compatibility matrix is compiling — no bent pins, we promise.",
  "Benchmark goblins are crunching your numbers as we speak.",
];

function localResult(req: GenerateRequest): BuildResult {
  return {
    status: "coming_soon",
    message: FLAVOR[Math.floor(Math.random() * FLAVOR.length)]!,
    received: req,
    queuePosition: 42 + Math.floor(Math.random() * 1295),
    eta: "soon™",
  };
}

export async function generateBuild(req: GenerateRequest): Promise<BuildResult> {
  try {
    const res = await fetch(`${API_BASE}/generate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(req),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    // Normalize whatever the backend returns into BuildResult shape.
    return {
      status: "coming_soon",
      message: data.message ?? localResult(req).message,
      received: data.received ?? req,
      queuePosition: data.queue_position ?? localResult(req).queuePosition,
      eta: data.eta ?? "soon™",
    };
  } catch {
    // Backend not wired up yet — keep the experience alive client-side.
    return localResult(req);
  }
}
