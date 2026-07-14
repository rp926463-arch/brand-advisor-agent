import { useEffect, useRef } from "react";
import { useChat } from "@/context/ChatContext";
import { MessageBubble } from "./MessageBubble";
import { Loader2 } from "lucide-react";

export function ChatMessagesView() {
  const { state } = useChat();
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [state.messages, state.isStreaming]);

  if (state.messages.length === 0) {
    return (
      <div className="flex flex-1 items-center justify-center text-slate-500">
        <p>Start a conversation to get brand insights.</p>
      </div>
    );
  }

  return (
    <div className="flex-1 overflow-y-auto px-4 py-6">
      <div className="mx-auto flex max-w-3xl flex-col gap-4">
        {state.messages.map((msg) => (
          <MessageBubble key={msg.id} message={msg} />
        ))}
        {state.isStreaming && state.messages[state.messages.length - 1]?.content === "" && (
          <div className="flex items-center gap-2 text-sm text-slate-400">
            <Loader2 className="h-4 w-4 animate-spin" />
            <span>Thinking...</span>
          </div>
        )}
        <div ref={bottomRef} />
      </div>
    </div>
  );
}
