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

The FastAPI backend lives in [`../api`](../api). `src/app.tsx` defines an
`API_BASE` constant (default `http://localhost:8000`) for API calls.

> **Note:** The dev server defaults to port **3000** and ignores `--port` when
> given an HTML entry directly. To pin a port or proxy `/api` to the backend,
> replace the `dev` script with a small `Bun.serve({ routes, port })` script.
> Cross-origin calls to the backend require CORS enabled on the FastAPI side.

## Production build

```bash
bun run build
```

Outputs a static, minified bundle to `dist/` that can be served by any static
host or wired into the backend.
