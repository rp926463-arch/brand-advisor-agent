export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  toolCalls?: ToolCall[];
  timestamp: string;
}

export interface ToolCall {
  id: string;
  name: string;
  args: Record<string, unknown>;
  result?: string;
  status: "pending" | "complete" | "error";
}

export interface Thread {
  thread_id: string;
  title: string;
  created_at: string;
  user_id: string;
}

export interface StreamEvent {
  type: "token" | "message" | "error";
  content: string | ToolCallEvent | ToolResultEvent | ErrorEvent;
  chunk_id: number;
  thread_id: string;
}

export interface ToolCallEvent {
  type: "tool_call";
  tool_call_id: string;
  name: string;
  args: Record<string, unknown>;
}

export interface ToolResultEvent {
  type: "tool_result";
  tool_call_id: string;
  name: string;
  content: string;
}

export interface ErrorEvent {
  message: string;
}

export interface ChatState {
  threads: Thread[];
  messages: Message[];
  isStreaming: boolean;
  currentThreadId: string | null;
}

export type ChatAction =
  | { type: "SET_THREADS"; threads: Thread[] }
  | { type: "SET_MESSAGES"; messages: Message[] }
  | { type: "ADD_MESSAGE"; message: Message }
  | { type: "APPEND_TOKEN"; content: string }
  | { type: "ADD_TOOL_CALL"; toolCall: ToolCall }
  | { type: "UPDATE_TOOL_RESULT"; callId: string; result: string }
  | { type: "SET_STREAMING"; isStreaming: boolean }
  | { type: "SET_THREAD_ID"; threadId: string }
  | { type: "NEW_CHAT" };
