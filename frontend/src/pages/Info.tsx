import { BookOpen, ClipboardList, Database, Sparkles } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

const highlights = [
  {
    icon: Sparkles,
    title: "Tạo câu hỏi với AI",
    description: "Sinh câu hỏi trắc nghiệm từ tài liệu, hình ảnh hoặc yêu cầu.",
  },
  {
    icon: BookOpen,
    title: "Ngân hàng câu hỏi",
    description: "Lưu trữ, phân loại và tái sử dụng câu hỏi theo môn học.",
  },
  {
    icon: ClipboardList,
    title: "Quản lý đề thi",
    description: "Tạo đề, quản lý lịch thi và theo dõi kết quả theo lớp.",
  },
  {
    icon: Database,
    title: "Tài liệu tham khảo",
    description: "Kho dữ liệu hỗ trợ AI và tra cứu nội dung nhanh chóng.",
  },
];

export default function InfoPage() {
  return (
    <div className="space-y-6">
      <div className="space-y-2">
        <Badge variant="secondary" className="w-fit">
          Thông tin
        </Badge>
        <h1 className="text-2xl font-bold">Trang thông tin</h1>
        <p className="text-muted-foreground">
          Tổng quan nhanh về nền tảng ExamAI dành cho giáo viên.
        </p>
      </div>

      <Card className="border-0 shadow-sm">
        <CardHeader>
          <CardTitle>ExamAI</CardTitle>
          <CardDescription>
            Hệ thống quản lý đề thi và ngân hàng câu hỏi thông minh, giúp giáo viên
            tối ưu hoá việc ra đề, tổ chức thi và hỗ trợ học sinh.
          </CardDescription>
        </CardHeader>
        <CardContent className="text-sm text-muted-foreground space-y-2">
          <p>Hợp nhất AI, RAG và kho dữ liệu để tăng tốc chuẩn bị đề thi.</p>
          <p>Phân quyền rõ ràng theo vai trò giáo viên và quản trị viên.</p>
        </CardContent>
      </Card>

      <div className="grid gap-4 md:grid-cols-2">
        {highlights.map((item) => {
          const Icon = item.icon;
          return (
            <Card key={item.title} className="border-0 shadow-sm">
              <CardHeader className="pb-2">
                <div className="flex items-center gap-3">
                  <div className="h-9 w-9 rounded-lg bg-primary/10 flex items-center justify-center">
                    <Icon className="h-4 w-4 text-primary" />
                  </div>
                  <div>
                    <CardTitle className="text-base">{item.title}</CardTitle>
                    <CardDescription>{item.description}</CardDescription>
                  </div>
                </div>
              </CardHeader>
            </Card>
          );
        })}
      </div>
    </div>
  );
}
