import { TopNavigation } from "./TopNavigation";
import { ChatBubble } from "../ChatBubble";
import { Heart } from "lucide-react";

export default function NewMainLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen flex flex-col bg-gradient-to-b from-background via-background to-muted/20">
      <TopNavigation />

      <main className="flex-1 container mx-auto px-4 lg:px-6 py-6 lg:py-8">
        <div className="max-w-7xl mx-auto animate-in fade-in slide-in-bottom duration-500">
          {children}
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t bg-card/50 mt-auto">
        <div className="container mx-auto px-4 lg:px-6 py-6">
          <div className="flex flex-col sm:flex-row justify-between items-center gap-4">
            <div className="flex items-center gap-2 text-sm text-muted-foreground">
              <span>© 2025 ExamAI.</span>
              <span className="hidden sm:inline">•</span>
              <span className="hidden sm:flex items-center gap-1">
                Made with <Heart className="h-3 w-3 text-rose-500 fill-rose-500" /> for teachers
              </span>
            </div>
            <div className="flex gap-6 text-sm">
              <a href="#" className="text-muted-foreground hover:text-foreground transition-colors">
                Trợ giúp
              </a>
              <a href="#" className="text-muted-foreground hover:text-foreground transition-colors">
                Điều khoản
              </a>
              <a href="#" className="text-muted-foreground hover:text-foreground transition-colors">
                Bảo mật
              </a>
            </div>
          </div>
        </div>
      </footer>

      {/* Chat Bubble */}
      <ChatBubble />
    </div>
  );
}
