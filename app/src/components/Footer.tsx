export function Footer() {
  return (
    <footer class="footer">
      <div class="footer-brand">
        <span class="wordmark">rig<span class="accent">lab</span></span>
        <span class="mono dim">AI-built PCs · {new Date().getFullYear()}</span>
      </div>
      <p class="mono dim footer-note">
        hacky mvp · built for tinkerers · more silicon soon™
      </p>
    </footer>
  );
}
