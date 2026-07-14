import { useState, useRef, type FormEvent, type KeyboardEvent } from "react";
import { Send, Square } from "lucide-react";
import { cn } from "@/lib/utils";

interface InputFormProps {
  onSend: (message: string) => void;
  onStop: () => void;
  isStreaming: boolean;
}

export function InputForm({ onSend, onStop, isStreaming }: InputFormProps) {
  const [input, setInput] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    const trimmed = input.trim();
    if (!trimmed || isStreaming) return;
    onSend(trimmed);
    setInput("");
    if (textareaRef.current) textareaRef.current.style.height = "auto";
  }

  function handleKeyDown(e: KeyboardEvent) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  }

  function handleInput() {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, 200) + "px";
  }

  return (
    <form onSubmit={handleSubmit} className="flex items-end gap-3">
      <textarea
        ref={textareaRef}
        value={input}
        onChange={(e) => setInput(e.target.value)}
        onKeyDown={handleKeyDown}
        onInput={handleInput}
        placeholder="Ask about your brand, content strategy..."
        rows={1}
        className="flex-1 resize-none rounded-xl border border-slate-600 bg-slate-800 px-4 py-3 text-slate-100 placeholder-slate-500 outline-none transition focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500"
      />
      {isStreaming ? (
        <button
          type="button"
          onClick={onStop}
          className="flex h-11 w-11 items-center justify-center rounded-xl bg-red-600 text-white transition hover:bg-red-500"
        >
          <Square className="h-4 w-4" />
        </button>
      ) : (
        <button
          type="submit"
          disabled={!input.trim()}
          className={cn(
            "flex h-11 w-11 items-center justify-center rounded-xl transition",
            input.trim()
              ? "bg-cyan-600 text-white hover:bg-cyan-500"
              : "bg-slate-700 text-slate-500 cursor-not-allowed"
          )}
        >
          <Send className="h-4 w-4" />
        </button>
      )}
    </form>
  );
}
