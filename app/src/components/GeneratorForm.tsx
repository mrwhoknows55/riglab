import { useState } from "preact/hooks";
import { generateBuild, type BuildResult } from "../api";

type Status = "idle" | "loading" | "done";

const PRESETS = [
  "1440p gaming, quiet, under $1500",
  "4K editing + AI workloads, no budget cap",
  "Smallest possible SFF emulation box",
  "First build, esports titles, ~$800",
];

export function GeneratorForm() {
  const [prompt, setPrompt] = useState("");
  const [budget, setBudget] = useState("");
  const [status, setStatus] = useState<Status>("idle");
  const [result, setResult] = useState<BuildResult | null>(null);

  async function onSubmit(e: Event) {
    e.preventDefault();
    if (!prompt.trim() || status === "loading") return;
    setStatus("loading");
    setResult(null);
    // Tiny artificial beat so the "scanning" state is actually felt.
    const [res] = await Promise.all([
      generateBuild({ prompt: prompt.trim(), budget: budget.trim() || undefined }),
      new Promise((r) => setTimeout(r, 1100)),
    ]);
    setResult(res);
    setStatus("done");
  }

  return (
    <div class="generator">
      <form class="gen-form" onSubmit={onSubmit}>
        <label class="gen-label" for="gen-prompt">
          <span class="gen-label-tag">// describe your rig</span>
        </label>
        <textarea
          id="gen-prompt"
          class="gen-prompt"
          rows={3}
          placeholder="e.g. 1440p gaming, whisper quiet, room for a second GPU later…"
          value={prompt}
          onInput={(e) => setPrompt((e.target as HTMLTextAreaElement).value)}
        />

        <div class="gen-row">
          <input
            class="gen-budget"
            type="text"
            placeholder="budget (optional) — $1500"
            value={budget}
            onInput={(e) => setBudget((e.target as HTMLInputElement).value)}
          />
          <button
            class="gen-submit"
            type="submit"
            disabled={status === "loading" || !prompt.trim()}
          >
            {status === "loading" ? (
              <span class="gen-scanning">scanning the silicon…</span>
            ) : (
              <span>generate build ⚡</span>
            )}
          </button>
        </div>

        <div class="gen-presets">
          {PRESETS.map((p) => (
            <button
              key={p}
              type="button"
              class="gen-chip"
              onClick={() => setPrompt(p)}
            >
              {p}
            </button>
          ))}
        </div>
      </form>

      {status === "loading" && (
        <div class="gen-loading">
          <div class="scanbar" />
          <p class="mono dim">probing PCIe lanes · checking socket · balancing wattage…</p>
        </div>
      )}

      {status === "done" && result && result.status === "ready" && (
        <div class="result-card">
          <div class="result-head">
            <span class="result-badge">ready</span>
            <span class="mono dim">${result.totalPrice.toFixed(2)}</span>
          </div>
          <p class="result-msg">{result.summary}</p>
          <dl class="result-meta">
            {result.parts.map((part) => (
              <div key={part.category}>
                <dt>{part.category}</dt>
                <dd>
                  {part.name} <span class="accent">${part.price.toFixed(2)}</span>
                </dd>
              </div>
            ))}
          </dl>
          {result.swaps.length > 0 && (
            <ul class="result-swaps">
              {result.swaps.map((swap) => (
                <li key={swap.category} class="mono dim">
                  {swap.reason}
                </li>
              ))}
            </ul>
          )}
        </div>
      )}

      {status === "done" && result && result.status === "coming_soon" && (
        <div class="result-card">
          <div class="result-head">
            <span class="result-badge">coming soon</span>
            <span class="mono dim">eta: {result.eta}</span>
          </div>
          <p class="result-msg">{result.message}</p>
          <dl class="result-meta">
            <div>
              <dt>request</dt>
              <dd>“{result.received.prompt}”</dd>
            </div>
            {result.received.budget && (
              <div>
                <dt>budget</dt>
                <dd>{result.received.budget}</dd>
              </div>
            )}
            <div>
              <dt>queue position</dt>
              <dd class="accent">#{result.queuePosition}</dd>
            </div>
          </dl>
          <p class="result-foot mono dim">
            full AI builds are still in the oven — we'll ping the first rigs out the door.
          </p>
        </div>
      )}
    </div>
  );
}
