# Maketa

Describe a website or app, watch it get built, and keep changing it by chatting. Maketa runs on your own computer and uses DeepSeek V4.1 Flash through your OpenRouter key.

## Start it

You need [Node.js](https://nodejs.org) 22 or newer. In this folder, install once:

```bash
npm install
```

Then, each time you want to use it:

```bash
npm start
```

Your browser opens Maketa at `http://localhost:5180`. The first time, open **Settings** and paste an API key from [openrouter.ai/keys](https://openrouter.ai/keys).

## Use it

- **Build:** describe the idea: what it's for, who uses it, what they should be able to do. A first version takes one to three minutes; most changes take seconds.
- **Change:** ask in the chat. Press **Point** and click something in the preview to say exactly what you mean. Use **Picture** to add your own photos or show an example.
- **Go back:** every version that worked is kept under **Versions**.
- **Data and logins:** without a database, an app saves data only in the browser it runs in. Press **Connect data** to use a Supabase project of yours, ask for what you need, then press **Run** on each database step.
- **Publish:** puts the site on a public address through your own Netlify account. You can also download the finished site, or the code as a normal Vite project.

## Where things are

| What | Where |
| --- | --- |
| Projects, chats and versions | `Maketa` in your home folder (change it with `MAKETA_DIR`) |
| Keys | `settings.json` in the same folder, readable only by you |

Maketa accepts connections only from your own computer. Your keys go only to the service they belong to. Your descriptions, pictures and project files go to OpenRouter and the company running the model. Apps you build run on a separate address, so they can't read your keys or other projects. Safari may put all previews on one shared address, so there they can see each other's saved browser data.

## Limits

- Apps can use React, Tailwind and the libraries listed in `server/builder.js`, not any npm package.
- They run in the browser. Anything needing a private server, such as taking card payments or sending email, isn't covered yet.
- One person, one computer: there are no accounts for Maketa itself.

## Work on it

```bash
npm test
```

`docs/design.md` explains the decisions. `server/ai/prompt.js` holds the instructions the model follows, which is the best place to change its taste or habits.
