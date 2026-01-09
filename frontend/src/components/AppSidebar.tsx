import { useMemo } from "react";
import {
  LayoutDashboard,
  BookOpen,
  FileQuestion,
  ClipboardList,
  Layers3,
  UserCog,
  Bot,
  Database,
} from "lucide-react";
import { NavLink } from "react-router-dom";
import {
  Sidebar,
  SidebarContent,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  useSidebar,
} from "@/components/ui/sidebar";
import { useAuth } from "@/hooks/useAuth";

export function AppSidebar() {
  const { state } = useSidebar();
  const { user } = useAuth();

  const menuItems = useMemo(
    () => {
      if (!user) return [];
      if (user.role === "admin") {
        return [
          { title: "Dashboard", url: "/dashboard", icon: LayoutDashboard },
          { title: "Quản lý người dùng", url: "/admin/users", icon: UserCog },
        ];
      }
      // Teacher menu - Student role removed from system
      return [
        { title: "Dashboard", url: "/dashboard", icon: LayoutDashboard },
        { title: "Ngân hàng câu hỏi", url: "/question-bank", icon: BookOpen },
        { title: "Ngân hàng đề thi", url: "/exam-center", icon: ClipboardList },
        { title: "Ngân hàng tham khảo", url: "/reference-datasets", icon: Database },
        { title: "Chat RAG", url: "/rag-chat", icon: Bot },
        { title: "Taxonomy", url: "/teacher-taxonomy", icon: Layers3 },
      ];
    },
    [user],
  );

  return (
    <Sidebar collapsible="icon" className="border-r-2">
      <SidebarContent>
        <div className="flex items-center gap-3 px-4 py-6">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-primary to-accent shadow-lg shadow-primary/30">
            <FileQuestion className="h-6 w-6 text-primary-foreground" />
          </div>
          {state === "expanded" && (
            <div>
              <span className="text-xl font-bold bg-gradient-to-r from-sidebar-foreground to-sidebar-foreground/80 bg-clip-text text-transparent">
                ExamAI
              </span>
              <p className="text-xs text-sidebar-foreground/60">Ngân hàng câu hỏi</p>
            </div>
          )}
        </div>

        <SidebarGroup>
          <SidebarGroupLabel>Quản lý</SidebarGroupLabel>
          <SidebarGroupContent>
            <SidebarMenu>
              {menuItems.map((item) => (
                <SidebarMenuItem key={item.title}>
                  <SidebarMenuButton asChild>
                    <NavLink
                      to={item.url}
                      end
                      className={({ isActive }) =>
                        `flex items-center gap-3 rounded-lg px-3 py-2 transition-all duration-200 ${
                          isActive
                            ? "bg-sidebar-accent text-sidebar-accent-foreground font-medium shadow-md"
                            : "hover:bg-sidebar-accent/50 text-sidebar-foreground/70 hover:text-sidebar-foreground"
                        }`
                      }
                    >
                      <item.icon className={`h-4 w-4 ${state === "expanded" ? "" : "mx-auto"}`} />
                      {state === "expanded" && <span>{item.title}</span>}
                    </NavLink>
                  </SidebarMenuButton>
                </SidebarMenuItem>
              ))}
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>
      </SidebarContent>
    </Sidebar>
  );
}
