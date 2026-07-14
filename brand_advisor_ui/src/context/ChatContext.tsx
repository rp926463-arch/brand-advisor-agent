import {
  createContext,
  useContext,
  useReducer,
  type Dispatch,
  type ReactNode,
} from "react";
import type { ChatState, ChatAction } from "@/types";

const initialState: ChatState = {
  threads: [],
  messages: [],
  isStreaming: false,
  currentThreadId: null,
};

function chatReducer(state: ChatState, action: ChatAction): ChatState {
  switch (action.type) {
    case "SET_THREADS":
      return { ...state, threads: action.threads };

    case "SET_MESSAGES":
      return { ...state, messages: action.messages };

    case "ADD_MESSAGE":
      return { ...state, messages: [...state.messages, action.message] };

    case "APPEND_TOKEN": {
      const msgs = [...state.messages];
      const last = msgs[msgs.length - 1];
      if (last && last.role === "assistant") {
        msgs[msgs.length - 1] = { ...last, content: last.content + action.content };
      }
      return { ...state, messages: msgs };
    }

    case "ADD_TOOL_CALL": {
      const msgs = [...state.messages];
      const last = msgs[msgs.length - 1];
      if (last && last.role === "assistant") {
        const toolCalls = [...(last.toolCalls ?? []), action.toolCall];
        msgs[msgs.length - 1] = { ...last, toolCalls };
      }
      return { ...state, messages: msgs };
    }

    case "UPDATE_TOOL_RESULT": {
      const msgs = [...state.messages];
      const last = msgs[msgs.length - 1];
      if (last && last.role === "assistant" && last.toolCalls) {
        const toolCalls = last.toolCalls.map((tc) =>
          tc.id === action.callId
            ? { ...tc, result: action.result, status: "complete" as const }
            : tc
        );
        msgs[msgs.length - 1] = { ...last, toolCalls };
      }
      return { ...state, messages: msgs };
    }

    case "SET_STREAMING":
      return { ...state, isStreaming: action.isStreaming };

    case "SET_THREAD_ID":
      return { ...state, currentThreadId: action.threadId };

    case "NEW_CHAT":
      return { ...state, messages: [], currentThreadId: null };

    default:
      return state;
  }
}

const ChatContext = createContext<{
  state: ChatState;
  dispatch: Dispatch<ChatAction>;
} | null>(null);

export function ChatProvider({ children }: { children: ReactNode }) {
  const [state, dispatch] = useReducer(chatReducer, initialState);
  return (
    <ChatContext.Provider value={{ state, dispatch }}>
      {children}
    </ChatContext.Provider>
  );
}

export function useChat() {
  const ctx = useContext(ChatContext);
  if (!ctx) throw new Error("useChat must be inside ChatProvider");
  return ctx;
}
