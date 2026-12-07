# website

Static Vite and TypeScript site. `npm ci && npm run build` projects results into public/data.json and builds dist/; `npm run check` compares dist/data.json with claims.json and results/; `npm run preview` serves on 127.0.0.1. `SITE_BASE` sets the base path (default `./`). build/ holds the projection and its check, tools/check_export.py checks a downloaded case, src/ holds the page code.
