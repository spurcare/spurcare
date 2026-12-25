# Maketa implementation plan

**Goal:** the app in `design.md`, started with `npm start`.
**Stack:** Node 22+ (plain ESM), esbuild, Tailwind v4, React 19 UI, `node:test`.
**Method:** built in one session, test first for server behaviour, then checked in a real browser with real model builds.

## Constraints

- Default model `deepseek/deepseek-v4.1-flash-1214`; endpoint `https://openrouter.ai/api/v1/chat/completions`.
- Servers bind to 127.0.0.1: app on 5180, previews on 5181.
- Generated apps use `HashRouter`, so they work on any static host.
- A version is saved only when the project builds.

## Files

| File | Responsibility |
| --- | --- |
| `server/store.js` | Projects, versions, settings on disk |
| `server/builder.js` | Bundle, Tailwind, undefined-name check |
| `server/ai/openrouter.js` | Streaming client, readable errors |
| `server/ai/tools.js` | File tools and path rules |
| `server/ai/prompt.js` | System prompt and project context |
| `server/ai/agent.js` | Tool loop, build, repair |
| `server/runs.js` | Active runs, replayable state for the UI |
| `server/preview.js` + `runtime/` | Preview origin, error reporting, element picker |
| `server/exporter.js`, `publish.js`, `supabase.js` | Zip, Netlify, SQL |
| `server/app.js`, `index.js` | API, origin guard, startup |
| `template/`, `ui/` | Starter project; Maketa's own interface |

## Tasks

1. Store, path rules, builder
2. OpenRouter client, agent loop, runs
3. Preview origin, runtime, API and guard
4. Interface
5. Export, publish, Supabase
6. Real builds in a browser, fixes, README

## Review focus (each has a test)

1. The reply is cut off in the middle of a file: the file is not saved half-written, and the model is told to retry.
2. Bad key, no credit, rate limit or no network: a plain message, and the last working version stays up.
3. The page is reloaded, or Stop is pressed, in the middle of a build: progress reappears, nothing is lost.
4. The model tries to write outside the project or overwrite a protected file: refused.
5. Another website, or a generated app, calls the Maketa API: refused.
