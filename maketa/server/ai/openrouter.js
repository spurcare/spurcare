const BASE = () => process.env.OPENROUTER_BASE_URL || 'https://openrouter.ai/api/v1';
const IDLE_MS = 90_000;

export class AIError extends Error {
  constructor(message, { code = 'ai', retry = false } = {}) {
    super(message);
    this.code = code;
    this.retry = retry;
  }
}

function explain(status, detail = '') {
  const why = detail ? ` (OpenRouter said: ${detail.slice(0, 200)})` : '';
  if (status === 401) return new AIError('OpenRouter did not accept your API key. Check it in Settings.', { code: 'key' });
  if (status === 402) return new AIError('Your OpenRouter account is out of credit, or the key has reached its limit. Add credit, then try again.', { code: 'credit' });
  if (status === 403) return new AIError(`OpenRouter refused this request.${why}`, { code: 'refused' });
  if (status === 404) return new AIError(`OpenRouter can't find that model. Pick another one in Settings.${why}`, { code: 'model' });
  if (status === 429) return new AIError('The model is busy right now. Wait a moment, then try again.', { code: 'busy', retry: true });
  if (status === 408 || status >= 500) return new AIError('The model had a problem answering. Try again.', { code: 'down', retry: true });
  return new AIError(`OpenRouter could not run this request.${why}`, { code: 'request' });
}

const headers = (apiKey) => ({ 'content-type': 'application/json', authorization: `Bearer ${apiKey}`, 'x-title': 'Maketa' });

/** Read the text written so far for one string field of unfinished JSON arguments. */
export function partialString(json, field) {
  const m = new RegExp(`"${field}"\\s*:\\s*"`).exec(json);
  if (!m) return null;
  let raw = '';
  for (let i = m.index + m[0].length; i < json.length; i++) {
    if (json[i] === '"') break;
    if (json[i] === '\\') {
      const len = json[i + 1] === 'u' ? 6 : 2;
      if (i + len > json.length) break;
      raw += json.slice(i, i + len);
      i += len - 1;
    } else raw += json[i];
  }
  try { return JSON.parse(`"${raw.replace(/[\u0000-\u001f]/g, ' ')}"`); } catch { return null; }
}

async function attempt({ apiKey, body, signal, onText, onReasoning, onTool }) {
  const idle = new AbortController();
  let timer;
  const alive = () => { clearTimeout(timer); timer = setTimeout(() => idle.abort(), IDLE_MS); };
  alive();
  try {
    let res;
    try {
      res = await fetch(`${BASE()}/chat/completions`, {
        method: 'POST', headers: headers(apiKey), body: JSON.stringify({ ...body, stream: true }),
        signal: AbortSignal.any([signal, idle.signal]),
      });
    } catch (e) {
      if (signal.aborted) throw e;
      throw new AIError("Maketa couldn't reach OpenRouter. Check your internet connection, then try again.", { code: 'network', retry: true });
    }
    if (!res.ok) {
      const text = await res.text().catch(() => '');
      let detail = '';
      try { const j = JSON.parse(text); detail = j.error?.metadata?.raw || j.error?.message || ''; } catch {}
      throw explain(res.status, String(detail));
    }

    const out = { text: '', toolCalls: [], reasoningDetails: [], finish: null, cost: 0 };
    let buffer = '';
    try {
      for await (const chunk of res.body.pipeThrough(new TextDecoderStream())) {
        alive();
        buffer += chunk;
        let nl;
        while ((nl = buffer.indexOf('\n')) >= 0) {
          const line = buffer.slice(0, nl).trim();
          buffer = buffer.slice(nl + 1);
          if (!line.startsWith('data:')) continue; // ": OPENROUTER PROCESSING" keep-alives
          const data = line.slice(5).trim();
          if (!data || data === '[DONE]') continue;
          const event = JSON.parse(data);
          if (event.error) throw explain(Number(event.error.code) || 502, event.error.message);
          if (event.usage?.cost) out.cost = event.usage.cost;
          const choice = event.choices?.[0];
          if (!choice) continue;
          if (choice.finish_reason) out.finish = choice.finish_reason;
          const delta = choice.delta ?? {};
          if (delta.reasoning_details) out.reasoningDetails.push(...delta.reasoning_details);
          if (delta.reasoning) onReasoning?.(delta.reasoning);
          if (delta.content) { out.text += delta.content; onText?.(delta.content); }
          for (const t of delta.tool_calls ?? []) {
            const call = (out.toolCalls[t.index ?? 0] ??= { id: '', name: '', args: '' });
            if (t.id) call.id = t.id;
            if (t.function?.name) call.name = t.function.name;
            if (t.function?.arguments) call.args += t.function.arguments;
            onTool?.(call, t.index ?? 0);
          }
        }
      }
    } catch (e) {
      if (signal.aborted || e instanceof AIError) throw e;
      throw new AIError('The connection to the model dropped. Try again.', { code: 'network', retry: true });
    }
    out.toolCalls = out.toolCalls.filter(Boolean);
    if (!out.finish && !out.text && !out.toolCalls.length) {
      throw new AIError('The model sent an empty answer. Try again.', { code: 'down', retry: true });
    }
    if (out.finish === 'error') throw explain(502);
    return out;
  } finally {
    clearTimeout(timer);
  }
}

/** One model turn, streamed. Retries short outages; `onRestart` fires so half-shown output can be cleared. */
export async function streamChat(options) {
  const waits = options.waits ?? [1500, 5000];
  for (let i = 0; ; i++) {
    try {
      return await attempt(options);
    } catch (e) {
      if (options.signal.aborted || !(e instanceof AIError) || !e.retry || i >= waits.length) throw e;
      options.onRestart?.();
      await new Promise((r) => {
        const t = setTimeout(r, waits[i]);
        options.signal.addEventListener('abort', () => { clearTimeout(t); r(); }, { once: true });
      });
      options.signal.throwIfAborted();
    }
  }
}

/** Check a key and report what it may still spend. */
export async function checkKey(apiKey) {
  let res;
  try { res = await fetch(`${BASE()}/key`, { headers: headers(apiKey), signal: AbortSignal.timeout(15_000) }); }
  catch { throw new AIError("Maketa couldn't reach OpenRouter. Check your internet connection, then try again.", { code: 'network' }); }
  if (!res.ok) throw explain(res.status);
  const { data } = await res.json();
  return { remaining: data.limit_remaining ?? null, used: data.usage ?? 0 };
}
