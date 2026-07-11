// Talks to the FastAPI backend (see ../api). generateBuild() always
// resolves — on a real, valid /generate response it returns a "ready"
// result; on any error, non-OK response, or malformed body it falls back
// to a friendly local "coming soon" stub. Never throws.

// PUBLIC_API_BASE_URL is inlined at build time by `bun build --env 'PUBLIC_*'`
// (see package.json's `build` script). Bun's HTML-entry dev server (`bun
// ./index.html`) doesn't support env inlining at all, so `process.env.*` is
// always undefined in `bun dev` and this falls back to localhost.
export const API_BASE = process.env.PUBLIC_API_BASE_URL ?? "http://localhost:8000";

// Public, rate-limited API key sent as `x-api-key`. Like API_BASE it's only
// inlined by `bun run build`; under `bun dev` it's undefined, so dev calls go
// unauthenticated and (with a keyed backend) degrade to the local stub below.
export const API_KEY = process.env.PUBLIC_API_KEY ?? "";

export interface GenerateRequest {
  prompt: string;
  budget?: string;
}

export interface Part {
  category: string;
  name: string;
  price: number;
  specs: Record<string, string | number>;
}

export interface Swap {
  category: string;
  reason: string;
}

export interface RealBuildResult {
  status: "ready";
  summary: string;
  totalPrice: number;
  parts: Part[];
  swaps: Swap[];
}

export interface StubBuildResult {
  status: "coming_soon";
  message: string;
  received: GenerateRequest;
  queuePosition: number;
  eta: string;
}

export type BuildResult = RealBuildResult | StubBuildResult;

const FLAVOR = [
  "Spec received. Our silicon oracle is still warming up its fans.",
  "Build queued. The AI is currently negotiating with the GPU cartel.",
  "Locked in. Compatibility matrix is compiling — no bent pins, we promise.",
  "Benchmark goblins are crunching your numbers as we speak.",
];

function localResult(req: GenerateRequest): StubBuildResult {
  return {
    status: "coming_soon",
    message: FLAVOR[Math.floor(Math.random() * FLAVOR.length)]!,
    received: req,
    queuePosition: 42 + Math.floor(Math.random() * 1295),
    eta: "soon™",
  };
}

function isRealResponse(data: any): boolean {
  return (
    typeof data === "object" &&
    data !== null &&
    typeof data.summary === "string" &&
    typeof data.total_price === "number" &&
    Array.isArray(data.parts)
  );
}

export async function generateBuild(req: GenerateRequest): Promise<BuildResult> {
  try {
    const res = await fetch(`${API_BASE}/generate`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(API_KEY ? { "x-api-key": API_KEY } : {}),
      },
      body: JSON.stringify(req),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    if (!isRealResponse(data)) throw new Error("Malformed /generate response");
    return {
      status: "ready",
      summary: data.summary,
      totalPrice: data.total_price,
      parts: data.parts,
      swaps: data.swaps ?? [],
    };
  } catch {
    // Backend not wired up, offline, or returned something unusable —
    // keep the experience alive client-side.
    return localResult(req);
  }
}
