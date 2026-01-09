import { useState } from "react";
import {
  LayoutDashboard,
  BookOpen,
  FileQuestion,
  ClipboardList,
  Layers3,
  UserCog,
  Database,
  User,
  LogOut,
  Menu,
  X,
  ChevronDown,
  GraduationCap,
  Moon,
  Sun,
  Tags,
  Phone,
  Info,
} from "lucide-react";
import { NavLink, useNavigate, useLocation } from "react-router-dom";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
  DropdownMenuGroup,
} from "@/components/ui/dropdown-menu";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Badge } from "@/components/ui/badge";
import { useAuth } from "@/hooks/useAuth";
import { cn } from "@/lib/utils";
import { useEffect } from "react";

export function TopNavigation() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [isDark, setIsDark] = useState(false);
  const [activeDropdown, setActiveDropdown] = useState<string | null>(null);

  useEffect(() => {
    const isDarkMode = document.documentElement.classList.contains("dark");
    setIsDark(isDarkMode);
  }, []);

  const toggleTheme = () => {
    document.documentElement.classList.toggle("dark");
    setIsDark(!isDark);
  };

  const getInitials = (name: string) => {
    return name
      .split(" ")
      .map((n) => n[0])
      .join("")
      .toUpperCase()
      .slice(0, 2);
  };

  const isActive = (url: string) => location.pathname === url || location.pathname.startsWith(url + "/");

  const teacherMenuItems = {
    content: {
      label: "Ngân hàng",
      icon: BookOpen,
      items: [
        {
          title: "Ngân hàng câu hỏi",
          url: "/question-bank",
          icon: FileQuestion,
          description: "Quản lý câu hỏi trắc nghiệm",
        },
        {
          title: "Ngân hàng môn học và chủ đề",
          url: "/teacher-taxonomy",
          icon: Tags,
          description: "Tổ chức môn học và chủ đề giảng dạy",
        },
        {
          title: "Ngân hàng tài liệu tham khảo",
          url: "/reference-datasets",
          icon: Database,
          description: "Tài liệu phục vụ AI tạo câu hỏi",
        },
      ],
    },
  };

  const teacherPrimaryLinks = [
    { title: "Dashboard", url: "/dashboard", icon: LayoutDashboard },
    { title: "Quản lý đề thi", url: "/exam-center", icon: ClipboardList },
  ];

  const teacherSecondaryLinks = [
    { title: "Trang liên hệ", url: "/contact", icon: Phone },
    { title: "Trang thông tin", url: "/info", icon: Info },
  ];

  const adminMenuItems = [
    { title: "Dashboard", url: "/dashboard", icon: LayoutDashboard },
    { title: "Người dùng", url: "/admin/users", icon: UserCog },
  ];

  const NavDropdown = ({ menuKey, menu }: { menuKey: string; menu: typeof teacherMenuItems.content }) => {
    const isOpen = activeDropdown === menuKey;
    const hasActiveChild = menu.items.some((item) => isActive(item.url));

    return (
      <div
        className="relative"
        onMouseEnter={() => setActiveDropdown(menuKey)}
        onMouseLeave={() => setActiveDropdown(null)}
      >
        <button
          className={cn(
            "flex items-center gap-1.5 px-3 py-2 text-sm font-medium rounded-lg transition-all duration-200",
            hasActiveChild
              ? "text-primary bg-primary/10"
              : "text-muted-foreground hover:text-foreground hover:bg-muted"
          )}
        >
          <menu.icon className="h-4 w-4" />
          <span>{menu.label}</span>
          <ChevronDown className={cn("h-3.5 w-3.5 transition-transform duration-200", isOpen && "rotate-180")} />
        </button>

        {isOpen && (
          <div className="absolute top-full left-0 pt-2 z-50">
            <div className="bg-card rounded-xl border shadow-lg shadow-black/5 p-2 min-w-[240px] animate-in fade-in slide-in-from-top-2 duration-200">
              {menu.items.map((item) => (
                <NavLink
                  key={item.url}
                  to={item.url}
                  className={cn(
                    "flex items-start gap-3 p-3 rounded-lg transition-colors",
                    isActive(item.url)
                      ? "bg-primary/10 text-primary"
                      : "hover:bg-muted text-foreground"
                  )}
                  onClick={() => setActiveDropdown(null)}
                >
                  <div className={cn(
                    "p-2 rounded-lg",
                    isActive(item.url) ? "bg-primary/20" : "bg-muted"
                  )}>
                    <item.icon className="h-4 w-4" />
                  </div>
                  <div>
                    <div className="font-medium text-sm">{item.title}</div>
                    <div className="text-xs text-muted-foreground mt-0.5">{item.description}</div>
                  </div>
                </NavLink>
              ))}
            </div>
          </div>
        )}
      </div>
    );
  };

  return (
    <nav className="sticky top-0 z-50 w-full border-b bg-card/80 backdrop-blur-xl supports-[backdrop-filter]:bg-card/60">
      <div className="container mx-auto px-4 lg:px-6">
        <div className="flex h-16 items-center justify-between">
          {/* Logo & Brand */}
          <div className="flex items-center gap-6 lg:gap-10">
            <NavLink to="/dashboard" className="flex items-center gap-3 group">
              <div className="relative">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-primary to-violet-600 shadow-lg shadow-primary/25 transition-all duration-300 group-hover:shadow-xl group-hover:shadow-primary/30 group-hover:scale-105">
                  <GraduationCap className="h-5 w-5 text-white" />
                </div>
                <div className="absolute -bottom-0.5 -right-0.5 h-3 w-3 rounded-full bg-emerald-500 border-2 border-card" />
              </div>
              <div className="hidden sm:block">
                <span className="text-lg font-bold bg-gradient-to-r from-foreground to-foreground/70 bg-clip-text">ExamAI</span>
                <p className="text-[11px] text-muted-foreground -mt-0.5">Hệ thống quản lý đề thi</p>
              </div>
            </NavLink>

            {/* Desktop Navigation - Teacher */}
            {user?.role === "teacher" && (
              <div className="hidden lg:flex items-center gap-1">
                {teacherPrimaryLinks.map((item) => (
                  <NavLink
                    key={item.url}
                    to={item.url}
                    className={({ isActive }) =>
                      cn(
                        "flex items-center gap-1.5 px-3 py-2 text-sm font-medium rounded-lg transition-all duration-200",
                        isActive
                          ? "text-primary bg-primary/10"
                          : "text-muted-foreground hover:text-foreground hover:bg-muted"
                      )
                    }
                  >
                    <item.icon className="h-4 w-4" />
                    <span>{item.title}</span>
                  </NavLink>
                ))}

                <NavDropdown menuKey="content" menu={teacherMenuItems.content} />

                {teacherSecondaryLinks.map((item) => (
                  <NavLink
                    key={item.url}
                    to={item.url}
                    className={({ isActive }) =>
                      cn(
                        "flex items-center gap-1.5 px-3 py-2 text-sm font-medium rounded-lg transition-all duration-200",
                        isActive
                          ? "text-primary bg-primary/10"
                          : "text-muted-foreground hover:text-foreground hover:bg-muted"
                      )
                    }
                  >
                    <item.icon className="h-4 w-4" />
                    <span>{item.title}</span>
                  </NavLink>
                ))}
              </div>
            )}

            {/* Desktop Navigation - Admin Only Items */}
            {user?.role === "admin" && (
              <div className="hidden lg:flex items-center gap-1 pl-4 border-l">
                {adminMenuItems.map((item) => (
                  <NavLink
                    key={item.url}
                    to={item.url}
                    className={({ isActive }) =>
                      cn(
                        "flex items-center gap-1.5 px-3 py-2 text-sm font-medium rounded-lg transition-all duration-200",
                        isActive
                          ? "text-primary bg-primary/10"
                          : "text-muted-foreground hover:text-foreground hover:bg-muted"
                      )
                    }
                  >
                    <item.icon className="h-4 w-4" />
                    <span className="hidden xl:inline">{item.title}</span>
                  </NavLink>
                ))}
              </div>
            )}
          </div>

          {/* Right Actions */}
          <div className="flex items-center gap-2">
            {/* Theme Toggle */}
            <Button
              variant="ghost"
              size="icon"
              className="h-9 w-9 rounded-lg"
              onClick={toggleTheme}
            >
              {isDark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </Button>

            {/* User Menu */}
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="ghost" className="relative h-9 rounded-lg px-2 hover:bg-muted gap-2">
                  <Avatar className="h-7 w-7 ring-2 ring-primary/20">
                    <AvatarImage src={user?.avatar || undefined} alt={user?.name} />
                    <AvatarFallback className="bg-gradient-to-br from-primary to-violet-600 text-white text-xs font-medium">
                      {user?.name ? getInitials(user.name) : <User className="h-3.5 w-3.5" />}
                    </AvatarFallback>
                  </Avatar>
                  <div className="hidden lg:block text-left">
                    <p className="text-sm font-medium leading-none">{user?.name?.split(" ")[0]}</p>
                  </div>
                  <ChevronDown className="h-3.5 w-3.5 text-muted-foreground hidden lg:block" />
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="w-64 p-2">
                <div className="flex items-center gap-3 p-3 bg-muted/50 rounded-lg mb-2">
                  <Avatar className="h-10 w-10 ring-2 ring-primary/20">
                    <AvatarImage src={user?.avatar || undefined} alt={user?.name} />
                    <AvatarFallback className="bg-gradient-to-br from-primary to-violet-600 text-white text-sm font-medium">
                      {user?.name ? getInitials(user.name) : <User className="h-4 w-4" />}
                    </AvatarFallback>
                  </Avatar>
                  <div className="flex-1 min-w-0">
                    <p className="font-medium text-sm truncate">{user?.name}</p>
                    <p className="text-xs text-muted-foreground truncate">{user?.email}</p>
                    <Badge variant="secondary" className="mt-1 text-[10px] h-5">
                      {user?.role === "admin" ? "Quản trị viên" : "Giáo viên"}
                    </Badge>
                  </div>
                </div>

                <DropdownMenuGroup>
                  <DropdownMenuItem onClick={() => navigate("/profile")} className="cursor-pointer rounded-lg">
                    <User className="mr-2 h-4 w-4" />
                    <span>Hồ sơ cá nhân</span>
                  </DropdownMenuItem>
                </DropdownMenuGroup>

                <DropdownMenuSeparator className="my-2" />

                <DropdownMenuItem
                  className="cursor-pointer rounded-lg text-destructive focus:text-destructive focus:bg-destructive/10"
                  onClick={logout}
                >
                  <LogOut className="mr-2 h-4 w-4" />
                  <span>Đăng xuất</span>
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>

            {/* Mobile Menu Toggle */}
            <Button
              variant="ghost"
              size="icon"
              className="lg:hidden h-9 w-9 rounded-lg"
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            >
              {mobileMenuOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
            </Button>
          </div>
        </div>

        {/* Mobile Menu */}
        {mobileMenuOpen && (
          <div className="lg:hidden py-4 border-t animate-in slide-in-from-top-2 duration-300">
            <div className="space-y-1">
              {user?.role === "teacher" && (
                <>
                  {teacherPrimaryLinks.map((item) => (
                    <NavLink
                      key={item.url}
                      to={item.url}
                      className={({ isActive }) =>
                        cn(
                          "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors",
                          isActive ? "bg-primary/10 text-primary" : "hover:bg-muted"
                        )
                      }
                      onClick={() => setMobileMenuOpen(false)}
                    >
                      <item.icon className="h-4 w-4" />
                      {item.title}
                    </NavLink>
                  ))}

                  {/* Mobile Menu Groups */}
                  {Object.entries(teacherMenuItems).map(([key, group]) => (
                    <div key={key} className="py-2">
                      <div className="px-3 py-1.5 text-xs font-semibold text-muted-foreground uppercase tracking-wider">
                        {group.label}
                      </div>
                      {group.items.map((item) => (
                        <NavLink
                          key={item.url}
                          to={item.url}
                          className={({ isActive }) =>
                            cn(
                              "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors",
                              isActive ? "bg-primary/10 text-primary" : "hover:bg-muted"
                            )
                          }
                          onClick={() => setMobileMenuOpen(false)}
                        >
                          <item.icon className="h-4 w-4" />
                          {item.title}
                        </NavLink>
                      ))}
                    </div>
                  ))}

                  {teacherSecondaryLinks.map((item) => (
                    <NavLink
                      key={item.url}
                      to={item.url}
                      className={({ isActive }) =>
                        cn(
                          "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors",
                          isActive ? "bg-primary/10 text-primary" : "hover:bg-muted"
                        )
                      }
                      onClick={() => setMobileMenuOpen(false)}
                    >
                      <item.icon className="h-4 w-4" />
                      {item.title}
                    </NavLink>
                  ))}
                </>
              )}

              {user?.role === "admin" && (
                <div className="py-2 border-t mt-2">
                  <div className="px-3 py-1.5 text-xs font-semibold text-muted-foreground uppercase tracking-wider">
                    Quản trị
                  </div>
                  {adminMenuItems.map((item) => (
                    <NavLink
                      key={item.url}
                      to={item.url}
                      className={({ isActive }) =>
                        cn(
                          "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors",
                          isActive ? "bg-primary/10 text-primary" : "hover:bg-muted"
                        )
                      }
                      onClick={() => setMobileMenuOpen(false)}
                    >
                      <item.icon className="h-4 w-4" />
                      {item.title}
                    </NavLink>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </nav>
  );
}
