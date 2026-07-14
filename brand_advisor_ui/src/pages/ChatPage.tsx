import { useEffect } from "react";
import { useParams } from "react-router";
import { useDataStream } from "@/hooks/useDataStream";
import { useChatHistory } from "@/hooks/useChatHistory";
import { ChatMessagesView } from "@/components/ChatMessagesView";
import { InputForm } from "@/components/InputForm";

export function ChatPage() {
  const { threadId } = useParams<{ threadId: string }>();
  const { send, stop, isStreaming } = useDataStream();
  const { loadHistory } = useChatHistory();

  useEffect(() => {
    if (threadId) {
      loadHistory(threadId);
    }
  }, [threadId, loadHistory]);

  function handleSend(message: string) {
    send(message, threadId);
  }

  return (
    <>
      <ChatMessagesView />
      <div className="border-t border-slate-800 px-4 py-3">
        <div className="mx-auto max-w-3xl">
          <InputForm onSend={handleSend} onStop={stop} isStreaming={isStreaming} />
        </div>
      </div>
    </>
  );
}
