import { useEffect } from "react";
import { useNavigate } from "react-router";
import { useChat } from "@/context/ChatContext";
import { useChatHistory } from "@/hooks/useChatHistory";
import { Plus, MessageSquare } from "lucide-react";
import { cn } from "@/lib/utils";

export function Sidebar() {
  const { state, dispatch } = useChat();
  const { loadThreads } = useChatHistory();
  const navigate = useNavigate();

  useEffect(() => {
    loadThreads("roshan");
  }, [loadThreads]);

  function handleNewChat() {
    dispatch({ type: "NEW_CHAT" });
    navigate("/");
  }

  function handleSelectThread(threadId: string) {
    navigate(`/chat/${threadId}`);
  }

  return (
    <aside className="flex h-full w-64 flex-col border-r border-slate-700 bg-slate-900">
      <div className="flex items-center justify-between border-b border-slate-700 px-4 py-3">
        <h1 className="text-sm font-bold text-cyan-400">Brand Advisor</h1>
        <button
          onClick={handleNewChat}
          className="rounded-lg p-1.5 text-slate-400 transition hover:bg-slate-800 hover:text-white"
          title="New chat"
        >
          <Plus className="h-4 w-4" />
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto p-2">
        {state.threads.length === 0 ? (
          <p className="px-2 py-4 text-center text-xs text-slate-500">
            No conversations yet
          </p>
        ) : (
          state.threads.map((thread) => (
            <button
              key={thread.thread_id}
              onClick={() => handleSelectThread(thread.thread_id)}
              className={cn(
                "flex w-full items-center gap-2 rounded-lg px-3 py-2 text-left text-sm transition",
                state.currentThreadId === thread.thread_id
                  ? "bg-slate-800 text-white"
                  : "text-slate-400 hover:bg-slate-800/50 hover:text-slate-200"
              )}
            >
              <MessageSquare className="h-3.5 w-3.5 shrink-0" />
              <span className="truncate">{thread.title || "Untitled"}</span>
            </button>
          ))
        )}
      </nav>

      <div className="border-t border-slate-700 px-4 py-3">
        <div className="flex items-center gap-2">
          <div className="flex h-7 w-7 items-center justify-center rounded-full bg-cyan-800 text-xs font-bold text-cyan-200">
            RP
          </div>
          <span className="text-sm text-slate-300">Roshan Patil</span>
        </div>
      </div>
    </aside>
  );
}
