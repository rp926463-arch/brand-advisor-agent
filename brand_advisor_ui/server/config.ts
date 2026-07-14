export const config = {
  port: parseInt(process.env.PORT ?? "8080", 10),
  host: process.env.HOST ?? "0.0.0.0",
  agentHost: process.env.AGENT_HOST ?? "http://localhost:8081",
};
