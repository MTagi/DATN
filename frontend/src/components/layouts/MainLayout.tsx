import { SidebarProvider } from "@/components/ui/sidebar";
import { AppSidebar } from "@/components/AppSidebar";
import { TeacherHeader } from "./TeacherHeader";
import { TeacherFooter } from "./TeacherFooter";

export default function MainLayout({ children }: { children: React.ReactNode }) {
  return (
    <SidebarProvider>
      <div className="flex min-h-screen w-full">
        <AppSidebar />

        <div className="flex flex-1 flex-col">
          <TeacherHeader />

          <main className="flex-1 bg-gradient-to-br from-background via-background to-muted/20 p-6">
            <div className="max-w-7xl mx-auto">
              {children}
            </div>
          </main>

          <TeacherFooter />
        </div>
      </div>
    </SidebarProvider>
  );
}
