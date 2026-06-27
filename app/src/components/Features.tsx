const FEATURES = [
  {
    no: "01",
    title: "AI-tailored parts",
    body: "Every component picked for your exact use case — not a copy-pasted tier list.",
  },
  {
    no: "02",
    title: "Budget-aware",
    body: "Name your number. riglab spends it where the frames (or renders) actually live.",
  },
  {
    no: "03",
    title: "Compatibility-checked",
    body: "Socket, wattage, clearance, RAM speed — validated before it ever reaches your cart.",
  },
  {
    no: "04",
    title: "No-nonsense picks",
    body: "Real reasoning for every part. No affiliate-bait, no mystery PSUs, no bent pins.",
  },
];

export function Features() {
  return (
    <section class="section" id="features">
      <header class="section-head">
        <span class="section-tag mono">// why riglab</span>
        <h2 class="section-title">Built like you'd build it — only faster.</h2>
      </header>

      <div class="feature-grid">
        {FEATURES.map((f) => (
          <article class="feature-card" key={f.no}>
            <span class="feature-no mono">{f.no}</span>
            <h3 class="feature-title">{f.title}</h3>
            <p class="feature-body">{f.body}</p>
          </article>
        ))}
      </div>
    </section>
  );
}
