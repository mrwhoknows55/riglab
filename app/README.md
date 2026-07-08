# riglab — app (frontend)

Framework-free **Preact + TypeScript** frontend, bundled and served by **Bun's
native dev server** ([HTML imports](https://bun.com/docs/bundler/fullstack) +
HMR). No Vite, Webpack, or CRA.

## Requirements

- [Bun](https://bun.com) `>= 1.2` (developed on 1.3.14)

## Getting started

```bash
bun install
bun dev
```

The dev server starts at <http://localhost:3000> with hot module reloading —
edit any file under `src/` and the browser updates instantly.

## Scripts

| Command         | What it does                                          |
| --------------- | ----------------------------------------------------- |
| `bun dev`       | Dev server with HMR at http://localhost:3000          |
| `bun run build` | Minified static bundle → `dist/`                      |

## Project structure

```
app/
  index.html        # entry — Bun bundles the <script>/<link> it references
  tsconfig.json     # jsx: react-jsx, jsxImportSource: preact
  package.json
  src/
    main.tsx        # mounts <App/> into #app
    app.tsx         # root component
    style.css       # global styles
```

## How it works

Bun reads `index.html`, finds the `<script>` and `<link>` tags, transpiles the
TypeScript/JSX, downlevels the CSS, and serves the bundled result. There's no
separate build step in development.

## Talking to the backend

The FastAPI backend lives in [`../api`](../api). `src/api.ts` defines an
`API_BASE` constant, read from the `PUBLIC_API_BASE_URL` env var with a
`http://localhost:8000` fallback.

> **Note:** The dev server defaults to port **3000** and ignores `--port` when
> given an HTML entry directly. To pin a port or proxy `/api` to the backend,
> replace the `dev` script with a small `Bun.serve({ routes, port })` script.
> Cross-origin calls to the backend require CORS enabled on the FastAPI side.

### Configuring `API_BASE`

Bun's HTML-entry dev server (`bun ./index.html`, i.e. `bun dev`) **does not**
inline env vars into the client bundle — that's a `bun build`-only feature.
So:

- **Local dev** always falls back to `http://localhost:8000` — no env setup
  needed. `.env.local` exists as a reference for the day the dev script moves
  to `Bun.serve` (see the note above).
- **Production build** reads `PUBLIC_API_BASE_URL` from `.env.production` and
  bakes it into the bundle at build time (see below).

Both files are committed — they only hold a public URL, no secrets. Edit
`.env.production`'s `PUBLIC_API_BASE_URL` to match your deployed backend
before building.

## Production build

```bash
bun run build
```

`bun run build` runs `bun --env-file=.env.production build ...`. The bundler
CLI (`bun build`, as opposed to `bun run`/`bun <file>`) doesn't auto-load
`.env.*` files on its own, so `--env-file` loads `.env.production` explicitly
into the build's environment, and `--env 'PUBLIC_*'` tells `bun build` to
inline any `PUBLIC_`-prefixed var (currently just `PUBLIC_API_BASE_URL`) into
the bundle as a string literal. Only `PUBLIC_*` vars are eligible — this is
deliberate so secrets never end up in a client bundle.

Outputs a static, minified bundle to `dist/`:

```
dist/
  index.html
  *.js, *.css, and any other bundled assets
```

### Publishing `dist/`

`dist/` is a plain static site — serve it with any static host or web
server (Nginx, Caddy, S3+CloudFront, Vercel/Netlify static hosting, etc.).
There's no server-side rendering or routing to configure. A quick local
sanity check before publishing:

```bash
bunx serve dist   # or any other static file server
```

Make sure `PUBLIC_API_BASE_URL` in `.env.production` points at the publicly
reachable backend URL (see [`../api/README.md`](../api/README.md#docker) for
deploying the API via Docker), and that the API's `RIGLAB_CORS_ORIGINS`
includes the frontend's production origin.
