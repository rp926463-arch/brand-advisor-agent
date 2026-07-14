import type { FastifyInstance } from "fastify";
import { config } from "../config.js";

export async function apiRoutes(app: FastifyInstance) {
  app.post("/api/stream", async (request, reply) => {
    const upstream = await fetch(`${config.agentHost}/v1/stream`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request.body),
    });

    if (!upstream.ok) {
      return reply.status(upstream.status).send({ error: await upstream.text() });
    }

    reply.raw.writeHead(200, {
      "Content-Type": "text/event-stream",
      "Cache-Control": "no-cache",
      Connection: "keep-alive",
    });

    const reader = upstream.body?.getReader();
    if (!reader) {
      reply.raw.end();
      return reply;
    }

    const decoder = new TextDecoder();
    try {
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        reply.raw.write(decoder.decode(value, { stream: true }));
      }
    } catch {
      // client disconnected
    } finally {
      reply.raw.end();
    }
    return reply;
  });

  app.get<{ Params: { userId: string } }>(
    "/api/threads/:userId",
    async (request, reply) => {
      const resp = await fetch(
        `${config.agentHost}/v1/threads/${request.params.userId}`
      );
      reply.status(resp.status).send(await resp.json());
    }
  );

  app.get<{ Params: { threadId: string } }>(
    "/api/history/:threadId",
    async (request, reply) => {
      const resp = await fetch(
        `${config.agentHost}/v1/history/${request.params.threadId}`
      );
      reply.status(resp.status).send(await resp.json());
    }
  );
}
