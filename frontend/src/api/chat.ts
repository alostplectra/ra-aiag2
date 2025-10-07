import axios from "axios";

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

export interface SourceChunk {
  title?: string | null;
  content: string;
}

export interface ChatResponse {
  answer: string;
  source_chunks: SourceChunk[];
}

export async function sendChat(message: string, history: ChatMessage[]) {
  const response = await axios.post<ChatResponse>("/api/chat", {
    message,
    history,
  });
  return response.data;
}
