import { useState } from "react";
import { ChevronDown, ChevronRight, Wrench, Loader2, CheckCircle2 } from "lucide-react";
import type { ToolCall } from "@/types";
import { cn } from "@/lib/utils";

export function ToolCallCard({ toolCall }: { toolCall: ToolCall }) {
  const [expanded, setExpanded] = useState(false);
  const isPending = toolCall.status === "pending";

  return (
    <div className="my-2 rounded-lg border border-slate-700 bg-slate-850 overflow-hidden">
      <button
        onClick={() => setExpanded(!expanded)}
        className="flex w-full items-center gap-2 px-3 py-2 text-sm text-slate-300 hover:bg-slate-800 transition"
      >
        {isPending ? (
          <Loader2 className="h-4 w-4 animate-spin text-cyan-400" />
        ) : (
          <CheckCircle2 className="h-4 w-4 text-emerald-400" />
        )}
        <Wrench className="h-3.5 w-3.5 text-slate-500" />
        <span className="font-medium text-slate-200">{toolCall.name}</span>
        <span className="ml-auto">
          {expanded ? (
            <ChevronDown className="h-4 w-4" />
          ) : (
            <ChevronRight className="h-4 w-4" />
          )}
        </span>
      </button>

      {expanded && (
        <div className="border-t border-slate-700 px-3 py-2 text-xs">
          {Object.keys(toolCall.args).length > 0 && (
            <div className="mb-2">
              <span className="font-semibold text-slate-400">Args:</span>
              <pre className="mt-1 overflow-x-auto rounded bg-slate-900 p-2 text-slate-300">
                {JSON.stringify(toolCall.args, null, 2)}
              </pre>
            </div>
          )}
          {toolCall.result && (
            <div>
              <span className="font-semibold text-slate-400">Result:</span>
              <pre
                className={cn(
                  "mt-1 overflow-x-auto rounded bg-slate-900 p-2 text-slate-300",
                  "max-h-60 overflow-y-auto"
                )}
              >
                {toolCall.result}
              </pre>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
