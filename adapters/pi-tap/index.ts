// starx pi adapter: registers an OpenAI-compatible provider that points at the
// local provider-tap (http://127.0.0.1:8787/v1). The tap injects the OpenCode-Go
// session header and records telemetry, so pi can use the same Go models.
export default function (pi) {
  pi.registerProvider("tap", {
    name: "starx-tap",
    baseUrl: "http://127.0.0.1:8787/v1",
    apiKey: "dummy",
    authHeader: true,
    api: "openai-completions",
    models: [
      {
        id: "deepseek-v4-pro",
        name: "deepseek-v4-pro",
        reasoning: true,
        input: ["text"],
        cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 },
        contextWindow: 131072,
        maxTokens: 8192,
      },
      {
        id: "glm-5.3-flash",
        name: "glm-5.3-flash",
        reasoning: true,
        input: ["text"],
        cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 },
        contextWindow: 131072,
        maxTokens: 8192,
      },
    ],
  });
}
