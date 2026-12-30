# Contributing to WattWise

1. Branch from `main` using `feature/<topic>`, `fix/<topic>`, `test/<topic>`, `docs/<topic>`, or `chore/<topic>`.
2. Keep changes focused and include real automated tests (`pytest` or `vitest`).
3. Use conventional commits (`feat:`, `fix:`, `test:`, `refactor:`, `perf:`, `docs:`, `chore:`).
4. Never commit `.env`, SQLite DBs, `node_modules`, `.venv`, or synthetic data misrepresented as real measurements.
5. Run backend (`pytest`) and frontend (`npm test && npm run build`) checks before merging.
