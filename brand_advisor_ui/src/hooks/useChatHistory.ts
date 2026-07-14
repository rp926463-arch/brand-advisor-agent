import { useCallback } from "react";
import { useChat } from "@/context/ChatContext";
import type { Thread, Message } from "@/types";

const API_URL = "/api";

export function useChatHistory() {
  const { dispatch } = useChat();

  const loadThreads = useCallback(
    async (userId: string) => {
      try {
        const resp = await fetch(`${API_URL}/threads/${userId}`);
        if (!resp.ok) return;
        const data: { threads: Thread[] } = await resp.json();
        dispatch({ type: "SET_THREADS", threads: data.threads ?? [] });
      } catch {
        // silently ignore — sidebar just stays empty
      }
    },
    [dispatch]
  );

  const loadHistory = useCallback(
    async (threadId: string) => {
      try {
        const resp = await fetch(`${API_URL}/history/${threadId}`);
        if (!resp.ok) return;
        const data: { messages: Message[] } = await resp.json();
        dispatch({ type: "SET_MESSAGES", messages: data.messages ?? [] });
        dispatch({ type: "SET_THREAD_ID", threadId });
      } catch {
        // silently ignore
      }
    },
    [dispatch]
  );

  return { loadThreads, loadHistory };
}
