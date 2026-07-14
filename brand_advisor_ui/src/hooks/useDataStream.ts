import { useRef, useCallback } from "react";
import { useChat } from "@/context/ChatContext";
import type { StreamEvent, ToolCallEvent, ToolResultEvent } from "@/types";

const API_URL = "/api";

export function useDataStream() {
  const { state, dispatch } = useChat();
  const abortRef = useRef<AbortController | null>(null);

  const send = useCallback(
    async (message: string, threadId?: string | null) => {
      abortRef.current?.abort();
      const controller = new AbortController();
      abortRef.current = controller;

      const userMsg = {
        id: crypto.randomUUID(),
        role: "user" as const,
        content: message,
        timestamp: new Date().toISOString(),
      };
      dispatch({ type: "ADD_MESSAGE", message: userMsg });
      dispatch({ type: "SET_STREAMING", isStreaming: true });

      const assistantMsg = {
        id: crypto.randomUUID(),
        role: "assistant" as const,
        content: "",
        toolCalls: [],
        timestamp: new Date().toISOString(),
      };
      dispatch({ type: "ADD_MESSAGE", message: assistantMsg });

      try {
        const resp = await fetch(`${API_URL}/stream`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            message,
            thread_id: threadId ?? undefined,
            user_id: "roshan",
            stream_tokens: true,
          }),
          signal: controller.signal,
        });

        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        const reader = resp.body?.getReader();
        if (!reader) throw new Error("No response body");

        const decoder = new TextDecoder();
        let buffer = "";

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split("\n\n");
          buffer = lines.pop() ?? "";

          for (const line of lines) {
            const trimmed = line.trim();
            if (!trimmed) continue;

            const raw = trimmed.startsWith("data: ")
              ? trimmed.slice(6)
              : trimmed;

            if (raw === "[DONE]") {
              dispatch({ type: "SET_STREAMING", isStreaming: false });
              return;
            }

            try {
              const event: StreamEvent = JSON.parse(raw);

              if (!state.currentThreadId && event.thread_id) {
                dispatch({ type: "SET_THREAD_ID", threadId: event.thread_id });
              }

              if (event.type === "token" && typeof event.content === "string") {
                dispatch({ type: "APPEND_TOKEN", content: event.content });
              } else if (event.type === "message") {
                const content = event.content as ToolCallEvent | ToolResultEvent;
                if (content.type === "tool_call") {
                  dispatch({
                    type: "ADD_TOOL_CALL",
                    toolCall: {
                      id: content.tool_call_id,
                      name: content.name,
                      args: content.args,
                      status: "pending",
                    },
                  });
                } else if (content.type === "tool_result") {
                  dispatch({
                    type: "UPDATE_TOOL_RESULT",
                    callId: content.tool_call_id,
                    result: content.content,
                  });
                }
              }
            } catch {
              // skip unparseable chunks
            }
          }
        }
      } catch (err) {
        if ((err as Error).name !== "AbortError") {
          console.error("Stream error:", err);
        }
      } finally {
        dispatch({ type: "SET_STREAMING", isStreaming: false });
      }
    },
    [dispatch, state.currentThreadId]
  );

  const stop = useCallback(() => {
    abortRef.current?.abort();
    dispatch({ type: "SET_STREAMING", isStreaming: false });
  }, [dispatch]);

  return { send, stop, isStreaming: state.isStreaming };
}
