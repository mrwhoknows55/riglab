import { Hero } from "./components/Hero";
import { Features } from "./components/Features";
import { HowItWorks } from "./components/HowItWorks";
import { Footer } from "./components/Footer";

export function App() {
  return (
    <>
      <div class="grid-bg" aria-hidden="true" />
      <div class="glow glow-1" aria-hidden="true" />
      <div class="glow glow-2" aria-hidden="true" />

      <header class="nav">
        <a class="wordmark" href="#top">
          rig<span class="accent">lab</span>
        </a>
        <nav class="nav-links mono">
          <a href="#features">features</a>
          <a href="#how">how it works</a>
          <span class="nav-badge">v0.1</span>
        </nav>
      </header>

      <main id="top">
        <Hero />
        <Features />
        <HowItWorks />
      </main>

      <Footer />
    </>
  );
}
