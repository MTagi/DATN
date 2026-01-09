import { BookOpen, ClipboardList, Database, FileQuestion, Clock } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { useNavigate } from "react-router-dom";
import { useAuth } from "@/hooks/useAuth";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";

export default function TeacherDashboard() {
  const navigate = useNavigate();
  const { user } = useAuth();

  // Fetch real statistics
  const { data: questions } = useQuery({
    queryKey: ["questions"],
    queryFn: () => api.getQuestions({}),
  });

  const { data: subjects } = useQuery({
    queryKey: ["subjects"],
    queryFn: api.getSubjects,
  });

  const stats = {
    totalQuestions: questions?.length || 0,
    totalSubjects: subjects?.length || 0,
  };

  const quickActions = [
    {
      icon: FileQuestion,
      title: "Ngân hàng câu hỏi",
      description: "Tạo và quản lý câu hỏi",
      href: "/question-bank",
    },
    {
      icon: ClipboardList,
      title: "Tạo đề thi",
      description: "Xây dựng đề thi nhanh",
      href: "/exam-center",
    },
    {
      icon: Database,
      title: "Tài liệu tham khảo",
      description: "Quản lý tài liệu học tập",
      href: "/reference-datasets",
    },
  ];

  const getGreeting = () => {
    const hour = new Date().getHours();
    if (hour < 12) return "Chào buổi sáng";
    if (hour < 18) return "Chào buổi chiều";
    return "Chào buổi tối";
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="space-y-1">
          <div className="flex items-center gap-2 text-sm text-muted-foreground">
            <Clock className="h-4 w-4" />
            <span>
              {new Date().toLocaleDateString("vi-VN", {
                weekday: "long",
                day: "numeric",
                month: "long",
                year: "numeric",
              })}
            </span>
          </div>
          <h1 className="text-2xl font-semibold">
            {getGreeting()}, {user?.name?.split(" ").pop() || "Thầy/Cô"}
          </h1>
          <p className="text-sm text-muted-foreground">
            Bảng điều khiển nhanh cho giáo viên.
          </p>
        </div>
        <div className="flex gap-2">
          <Button onClick={() => navigate("/question-bank")}>
            <BookOpen className="mr-2 h-4 w-4" />
            Ngân hàng câu hỏi
          </Button>
          <Button variant="outline" onClick={() => navigate("/exam-center")}>
            <ClipboardList className="mr-2 h-4 w-4" />
            Tạo đề thi
          </Button>
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <Card>
          <CardContent className="p-5">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Tổng câu hỏi</p>
                <p className="text-2xl font-semibold">{stats.totalQuestions}</p>
              </div>
              <div className="h-10 w-10 rounded-lg bg-primary/10 flex items-center justify-center">
                <FileQuestion className="h-5 w-5 text-primary" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-5">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Môn học</p>
                <p className="text-2xl font-semibold">{stats.totalSubjects}</p>
              </div>
              <div className="h-10 w-10 rounded-lg bg-primary/10 flex items-center justify-center">
                <BookOpen className="h-5 w-5 text-primary" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <div>
        <h2 className="text-lg font-semibold mb-3">Thao tác nhanh</h2>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {quickActions.map((action) => (
            <Card
              key={action.title}
              className="cursor-pointer hover:border-primary/50 transition-colors"
              onClick={() => navigate(action.href)}
            >
              <CardContent className="p-4">
                <div className="flex items-start gap-3">
                  <div className="h-10 w-10 rounded-lg bg-muted flex items-center justify-center">
                    <action.icon className="h-5 w-5 text-foreground" />
                  </div>
                  <div>
                    <p className="font-medium">{action.title}</p>
                    <p className="text-sm text-muted-foreground">{action.description}</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </div>
  );
}
