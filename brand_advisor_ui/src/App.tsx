import { BrowserRouter, Routes, Route } from "react-router";
import { ChatProvider } from "@/context/ChatContext";
import { AppLayout } from "@/components/AppLayout";
import { HomePage } from "@/pages/HomePage";
import { ChatPage } from "@/pages/ChatPage";

export default function App() {
  return (
    <BrowserRouter>
      <ChatProvider>
        <Routes>
          <Route element={<AppLayout />}>
            <Route index element={<HomePage />} />
            <Route path="chat/:threadId" element={<ChatPage />} />
          </Route>
        </Routes>
      </ChatProvider>
    </BrowserRouter>
  );
}
