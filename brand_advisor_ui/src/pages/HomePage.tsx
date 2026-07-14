import { useNavigate } from "react-router";
import { useChat } from "@/context/ChatContext";
import { useDataStream } from "@/hooks/useDataStream";
import { InputForm } from "@/components/InputForm";
import { QuickActions } from "@/components/QuickActions";
import { ChatMessagesView } from "@/components/ChatMessagesView";
import { Sparkles } from "lucide-react";

export function HomePage() {
  const { state } = useChat();
  const { send, stop, isStreaming } = useDataStream();
  const navigate = useNavigate();

  function handleSend(message: string) {
    send(message);
  }

  if (state.messages.length > 0) {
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

  return (
    <div className="flex flex-1 flex-col items-center justify-center px-6">
      <div className="mb-8 text-center">
        <div className="mb-4 inline-flex h-14 w-14 items-center justify-center rounded-2xl bg-cyan-900/50 text-cyan-400">
          <Sparkles className="h-7 w-7" />
        </div>
        <h2 className="text-2xl font-bold text-white">Brand Advisor</h2>
        <p className="mt-2 text-sm text-slate-400">
          Your AI-powered personal brand strategist. Analyze content, get insights, and grow your audience.
        </p>
      </div>

      <div className="w-full max-w-2xl">
        <QuickActions onSelect={handleSend} />
        <div className="mt-6">
          <InputForm onSend={handleSend} onStop={stop} isStreaming={isStreaming} />
        </div>
      </div>
    </div>
  );
}
