# Maketa: design

Maketa turns a description of an idea into a working website or app, and keeps changing it by chat.
It is an original product with its own name, look and code.

**Why:** the owner wants to make their own sites and apps without depending on a hosted builder or its credits.

**Who:** one person, on their own computer. No accounts, no billing.

## What it does

| Part | Behaviour |
| --- | --- |
| Start | One box for the idea, example ideas, past projects below with live thumbnails |
| Workspace | Chat on one side, live preview on the other, phone / tablet / desktop widths, files shown as they are written |
| Change | Ask in chat, attach pictures, or click something in the preview and describe the change |
| Recover | Build errors and crashes go back to the model to fix. Every working version is saved and can be restored |
| Real apps | Logins and saved data through a Supabase project the owner connects |
| Keep | Read the code, download source or a ready-to-host site, publish to a public link on the owner's Netlify account |

**Not in this version:** team accounts, billing, custom domains, phone app stores, image generation.

**It has failed if:** a broken build replaces a working one, work is lost on reload, or a generated app can read the owner's keys or files.

## Decisions

- **Model:** DeepSeek V4.1 Flash through OpenRouter (the owner's choice), default revision `deepseek/deepseek-v4.1-flash-1214` with quick thinking: in side-by-side builds it looked as good as careful thinking and was faster. Changeable in Settings.
- **Generated apps:** React, TypeScript and Tailwind from a fixed set of libraries. They export as an ordinary Vite project, so nothing ties them to Maketa.
- **Where it runs:** Node on the owner's computer, listening on 127.0.0.1 only. Projects live in `~/Maketa`.

## Approaches considered

1. **Bundle in Maketa, run only in the browser (chosen).** esbuild bundles the project in well under a second, and generated code never runs on the computer itself, only in a sandboxed frame on its own address. Trade-off: apps are limited to the supplied libraries.
2. **A full dev server per project.** Any library, but slower, and runs model-written code and install scripts on the owner's computer.
3. **One HTML file per app.** Simplest, but falls apart once an app has several pages, logins or data.

## Safety rules

- The API key, Netlify token and Supabase token stay on the server side. The browser only learns whether each is set.
- Previews are served from a different origin than Maketa. The Maketa API refuses requests from any other origin or host name.
- The model can write only inside `src/`, `public/`, `supabase/migrations/` and `index.html`.
- Supabase secret / service-role keys are refused. SQL runs only when the owner presses the button.
