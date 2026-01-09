import { useState, useEffect, useRef } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { api } from "@/lib/api";
import { ChatMessage } from "@/types";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Markdown } from "@/components/Markdown";
import {
  MessageCircle,
  Send,
  Bot,
  User,
  Sparkles,
  Loader2,
  X,
  Trash2,
  Lightbulb,
  Minimize2,
} from "lucide-react";

type LocalMessage = {
  role: "user" | "bot";
  text: string;
  timestamp: Date;
};

export function ChatBubble() {
  const queryClient = useQueryClient();
  const scrollRef = useRef<HTMLDivElement>(null);
  const [isOpen, setIsOpen] = useState(false);
  const [inputMessage, setInputMessage] = useState("");
  const [messages, setMessages] = useState<LocalMessage[]>([]);

  // Fetch chat history
  const { data: historyData } = useQuery({
    queryKey: ["chat-history"],
    queryFn: () => api.getChatHistory({ limit: 50 }),
    enabled: isOpen,
  });

  // Fetch suggestions
  const { data: suggestionsData } = useQuery({
    queryKey: ["chat-suggestions"],
    queryFn: api.getChatSuggestions,
    enabled: isOpen,
  });

  // Load history into messages on mount
  useEffect(() => {
    if (historyData?.messages) {
      const loadedMessages: LocalMessage[] = historyData.messages.map(
        (m: ChatMessage) => ({
          role: m.role === "user" ? "user" : "bot",
          text: m.message,
          timestamp: new Date(m.created_at),
        })
      );
      setMessages(loadedMessages);
    }
  }, [historyData]);

  // Auto scroll to bottom
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  // Chat mutation
  const chatMutation = useMutation({
    mutationFn: (message: string) =>
      api.chatAsk({
        message,
      }),
    onSuccess: (res) => {
      const botMessage: LocalMessage = {
        role: "bot",
        text: res.answer,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, botMessage]);
      queryClient.invalidateQueries({ queryKey: ["chat-history"] });
    },
    onError: (err: Error) => {
      toast.error(err.message || "Có lỗi xảy ra khi gửi tin nhắn");
    },
  });

  // Clear history mutation
  const clearMutation = useMutation({
    mutationFn: api.clearChatHistory,
    onSuccess: (res) => {
      toast.success(`Đã xóa ${res.deleted_count} tin nhắn`);
      setMessages([]);
      queryClient.invalidateQueries({ queryKey: ["chat-history"] });
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const handleSend = () => {
    if (!inputMessage.trim()) return;

    const userMessage: LocalMessage = {
      role: "user",
      text: inputMessage,
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, userMessage]);
    chatMutation.mutate(inputMessage);
    setInputMessage("");
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleSuggestionClick = (suggestion: string) => {
    setInputMessage(suggestion);
  };

  return (
    <>
      {/* Floating Chat Window */}
      {isOpen && (
        <div className="fixed bottom-24 right-6 z-50 w-[380px] max-w-[calc(100vw-3rem)] animate-in slide-in-from-bottom-5 fade-in duration-300">
          <div className="bg-background border rounded-2xl shadow-2xl flex flex-col h-[520px] max-h-[calc(100vh-8rem)] overflow-hidden">
            {/* Header */}
            <div className="border-b bg-gradient-to-r from-violet-500/10 to-primary/10 p-3 flex items-center justify-between shrink-0">
              <div className="flex items-center gap-2">
                <div className="p-1.5 rounded-lg bg-gradient-to-br from-violet-500 to-primary text-white">
                  <Sparkles className="h-4 w-4" />
                </div>
                <div>
                  <h3 className="font-semibold text-sm">Trợ lý AI</h3>
                  <p className="text-[10px] text-muted-foreground">
                    Hỏi đáp thông minh
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-1">
                <Button
                  variant="ghost"
                  size="icon"
                  className="h-7 w-7"
                  onClick={() => clearMutation.mutate()}
                  disabled={clearMutation.isPending || messages.length === 0}
                  title="Xóa lịch sử"
                >
                  <Trash2 className="h-3.5 w-3.5" />
                </Button>
                <Button
                  variant="ghost"
                  size="icon"
                  className="h-7 w-7"
                  onClick={() => setIsOpen(false)}
                  title="Thu nhỏ"
                >
                  <Minimize2 className="h-3.5 w-3.5" />
                </Button>
              </div>
            </div>

            {/* Messages Area */}
            <ScrollArea className="flex-1 p-3" ref={scrollRef}>
              <div className="space-y-3">
                {messages.length === 0 && (
                  <div className="flex flex-col items-center justify-center h-[280px] text-center space-y-3">
                    <div className="p-3 rounded-full bg-gradient-to-br from-violet-500/20 to-primary/20">
                      <Sparkles className="h-6 w-6 text-violet-600" />
                    </div>
                    <div>
                      <p className="font-semibold text-sm">Xin chào!</p>
                      <p className="text-xs text-muted-foreground mt-0.5">
                        Tôi là trợ lý AI của ExamAI.
                      </p>
                    </div>
                    {/* Suggestions */}
                    {suggestionsData?.suggestions &&
                      suggestionsData.suggestions.length > 0 && (
                        <div className="space-y-2 w-full">
                          <p className="text-[10px] text-muted-foreground flex items-center justify-center gap-1">
                            <Lightbulb className="h-3 w-3" />
                            Gợi ý:
                          </p>
                          <div className="flex flex-wrap gap-1.5 justify-center">
                            {suggestionsData.suggestions
                              .slice(0, 3)
                              .map((s: string, idx: number) => (
                                <Button
                                  key={idx}
                                  variant="outline"
                                  size="sm"
                                  className="text-[10px] h-auto py-1 px-2"
                                  onClick={() => handleSuggestionClick(s)}
                                >
                                  {s}
                                </Button>
                              ))}
                          </div>
                        </div>
                      )}
                  </div>
                )}

                {messages.map((msg, idx) => (
                  <div
                    key={idx}
                    className={`flex items-start gap-2 ${
                      msg.role === "user" ? "flex-row-reverse" : ""
                    }`}
                  >
                    <div
                      className={`shrink-0 rounded-full p-1 ${
                        msg.role === "user"
                          ? "bg-primary/10"
                          : "bg-violet-500/10"
                      }`}
                    >
                      {msg.role === "user" ? (
                        <User className="h-3.5 w-3.5 text-primary" />
                      ) : (
                        <Bot className="h-3.5 w-3.5 text-violet-600" />
                      )}
                    </div>
                    <div
                      className={`max-w-[75%] rounded-2xl px-3 py-2 ${
                        msg.role === "user"
                          ? "bg-primary text-primary-foreground"
                          : "bg-muted"
                      }`}
                    >
                      {msg.role === "user" ? (
                        <p className="text-xs whitespace-pre-wrap break-words leading-relaxed">
                          {msg.text}
                        </p>
                      ) : (
                        <Markdown content={msg.text} size="xs" />
                      )}
                      <p
                        className={`text-[9px] mt-1 ${
                          msg.role === "user"
                            ? "text-primary-foreground/70"
                            : "text-muted-foreground"
                        }`}
                      >
                        {msg.timestamp.toLocaleTimeString("vi-VN", {
                          hour: "2-digit",
                          minute: "2-digit",
                        })}
                      </p>
                    </div>
                  </div>
                ))}

                {chatMutation.isPending && (
                  <div className="flex items-start gap-2">
                    <div className="shrink-0 rounded-full p-1 bg-violet-500/10">
                      <Bot className="h-3.5 w-3.5 text-violet-600" />
                    </div>
                    <div className="bg-muted rounded-2xl px-3 py-2">
                      <div className="flex items-center gap-2">
                        <Loader2 className="h-3.5 w-3.5 animate-spin text-violet-600" />
                        <span className="text-xs text-muted-foreground">
                          Đang suy nghĩ...
                        </span>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </ScrollArea>

            {/* Input Area */}
            <div className="border-t p-2 bg-background shrink-0">
              <div className="flex gap-2">
                <Textarea
                  placeholder="Nhập câu hỏi..."
                  value={inputMessage}
                  onChange={(e) => setInputMessage(e.target.value)}
                  onKeyDown={handleKeyDown}
                  className="min-h-[40px] max-h-[80px] resize-none rounded-xl text-xs"
                  disabled={chatMutation.isPending}
                  rows={1}
                />
                <Button
                  onClick={handleSend}
                  disabled={chatMutation.isPending || !inputMessage.trim()}
                  className="h-[40px] w-[40px] shrink-0"
                  size="icon"
                >
                  {chatMutation.isPending ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <Send className="h-4 w-4" />
                  )}
                </Button>
              </div>
              <p className="text-[9px] text-muted-foreground text-center mt-1.5">
                Enter gửi • Shift+Enter xuống dòng
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Floating Bubble Button */}
      <Button
        size="lg"
        onClick={() => setIsOpen(!isOpen)}
        className={`fixed bottom-6 right-6 h-14 w-14 rounded-full shadow-lg z-50 transition-all duration-300 ${
          isOpen
            ? "bg-muted text-muted-foreground hover:bg-muted/80 shadow-md"
            : "shadow-primary/30 hover:scale-110"
        }`}
      >
        {isOpen ? (
          <X className="h-6 w-6" />
        ) : (
          <MessageCircle className="h-6 w-6" />
        )}
        <span className="sr-only">{isOpen ? "Đóng" : "Mở"} trợ lý AI</span>
      </Button>
    </>
  );
}
