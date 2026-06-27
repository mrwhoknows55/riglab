import { GeneratorForm } from "./GeneratorForm";

export function Hero() {
  return (
    <section class="hero">
      <div class="hero-status mono">
        <span class="dot" /> system online · build engine v0.1 · mvp
      </div>

      <h1 class="hero-title">
        <span class="hero-line">DESCRIBE YOUR</span>
        <span class="hero-line hero-accent">DREAM RIG.</span>
        <span class="hero-line">AI BUILDS IT.</span>
      </h1>

      <p class="hero-sub">
        Skip the spec-sheet rabbit hole. Tell riglab what you want — budget,
        games, vibe — and get a compatible, bottleneck-free parts list.
      </p>

      <GeneratorForm />
    </section>
  );
}
