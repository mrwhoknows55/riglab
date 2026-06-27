const STEPS = [
  {
    n: "1",
    title: "Describe",
    body: "Type what you want in plain English. Games, budget, size, noise — whatever matters.",
  },
  {
    n: "2",
    title: "Generate",
    body: "riglab reasons through thousands of part combos and assembles a balanced build.",
  },
  {
    n: "3",
    title: "Build",
    body: "Get a full parts list with prices and a step order. Add to cart, screw it together.",
  },
];

export function HowItWorks() {
  return (
    <section class="section" id="how">
      <header class="section-head">
        <span class="section-tag mono">// how it works</span>
        <h2 class="section-title">Three steps. Zero spreadsheets.</h2>
      </header>

      <ol class="steps">
        {STEPS.map((s) => (
          <li class="step" key={s.n}>
            <span class="step-n mono">{s.n}</span>
            <div>
              <h3 class="step-title">{s.title}</h3>
              <p class="step-body">{s.body}</p>
            </div>
          </li>
        ))}
      </ol>
    </section>
  );
}
