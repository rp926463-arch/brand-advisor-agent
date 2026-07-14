import { BarChart3, Lightbulb, PenLine, CalendarClock, TrendingUp } from "lucide-react";

const actions = [
  {
    label: "Performance Review",
    prompt: "Give me a comprehensive performance review of my Medium articles. Include metrics like views, reads, and engagement rates.",
    icon: BarChart3,
  },
  {
    label: "Content Ideas",
    prompt: "Based on my existing content and current data engineering trends, suggest 5 article ideas that would grow my audience.",
    icon: Lightbulb,
  },
  {
    label: "Draft LinkedIn Post",
    prompt: "Draft a LinkedIn post promoting my latest Medium article. Make it engaging and include relevant hashtags.",
    icon: PenLine,
  },
  {
    label: "Weekly Strategy",
    prompt: "Create a weekly content strategy plan for building my personal brand as a data engineer. Include posting schedule and topics.",
    icon: CalendarClock,
  },
  {
    label: "Analyze Top Content",
    prompt: "Analyze my top-performing articles and identify patterns — what topics, formats, and styles resonate most with my audience?",
    icon: TrendingUp,
  },
];

interface QuickActionsProps {
  onSelect: (prompt: string) => void;
}

export function QuickActions({ onSelect }: QuickActionsProps) {
  return (
    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
      {actions.map((action) => (
        <button
          key={action.label}
          onClick={() => onSelect(action.prompt)}
          className="group flex items-start gap-3 rounded-xl border border-slate-700 bg-slate-800/50 p-4 text-left transition hover:border-cyan-600 hover:bg-slate-800"
        >
          <action.icon className="mt-0.5 h-5 w-5 shrink-0 text-cyan-400 transition group-hover:text-cyan-300" />
          <span className="text-sm font-medium text-slate-200 group-hover:text-white">
            {action.label}
          </span>
        </button>
      ))}
    </div>
  );
}
