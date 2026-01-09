import {
  ArrowRight,
  BookMarked,
  CheckCircle2,
  FileQuestion,
  Shield,
  Sparkles,
  Users,
  Clock,
  BrainCircuit,
  Library,
  FolderOpen,
  BookOpen,
} from "lucide-react";
import { useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

const metrics = [
  {
    value: "Tự động",
    label: "Tạo câu hỏi thông minh",
    detail: "AI phân tích tài liệu và tạo câu hỏi chất lượng cao",
    icon: Sparkles
  },
  {
    value: "24/7",
    label: "Trợ lý thông minh",
    detail: "Hỗ trợ tra cứu và tìm kiếm thông tin từ tài liệu",
    icon: BrainCircuit
  },
  {
    value: "Toàn diện",
    label: "Quản lý ngân hàng",
    detail: "Câu hỏi, đề thi, tài liệu và phân loại",
    icon: Library
  },
];

const highlights = [
  "Tạo câu hỏi tự động từ tài liệu",
  "Quản lý ngân hàng câu hỏi",
  "Tổ chức đề thi khoa học",
  "Tra cứu tài liệu thông minh",
];

const features = [
  {
    title: "Tạo câu hỏi thông minh",
    desc: "Sử dụng trí tuệ nhân tạo để tự động tạo câu hỏi trắc nghiệm chất lượng cao từ tài liệu giảng dạy, giáo trình hoặc yêu cầu tùy chỉnh.",
    icon: Sparkles,
  },
  {
    title: "Ngân hàng câu hỏi",
    desc: "Lưu trữ, tổ chức và tìm kiếm câu hỏi theo môn học, chủ đề, độ khó. Tái sử dụng và chia sẻ câu hỏi dễ dàng.",
    icon: Library,
  },
  {
    title: "Quản lý đề thi",
    desc: "Tạo và tổ chức đề thi từ ngân hàng câu hỏi. Sắp xếp câu hỏi, phân điểm và xuất đề theo nhiều định dạng.",
    icon: FileQuestion,
  },
  {
    title: "Quản lý tài liệu",
    desc: "Lưu trữ tài liệu giảng dạy, giáo trình, tham khảo. Chatbot thông minh giúp tra cứu và tìm kiếm thông tin nhanh chóng.",
    icon: FolderOpen,
  },
  {
    title: "Phân loại hệ thống",
    desc: "Tổ chức môn học, chủ đề, khối lớp một cách khoa học. Dễ dàng tìm kiếm và lọc nội dung theo nhu cầu.",
    icon: BookOpen,
  },
  {
    title: "Quản trị an toàn",
    desc: "Phân quyền rõ ràng, theo dõi hoạt động, sao lưu dữ liệu. Quản trị viên kiểm soát toàn bộ hệ thống.",
    icon: Shield,
  },
];

const roles = [
  {
    title: "Giáo viên",
    desc: "Tạo và quản lý câu hỏi bằng AI, xây dựng ngân hàng đề thi, soạn đề và tổ chức tài liệu giảng dạy một cách hiệu quả.",
    icon: BookMarked,
    color: "text-blue-600",
  },
  {
    title: "Quản trị viên",
    desc: "Quản lý người dùng, giám sát hoạt động hệ thống, cấu hình môn học và chủ đề, theo dõi nhật ký chi tiết.",
    icon: Shield,
    color: "text-purple-600",
  },
];

const benefits = [
  {
    title: "Tiết kiệm thời gian",
    desc: "Tự động hóa việc tạo câu hỏi và quản lý",
    icon: Clock
  },
  {
    title: "Tổ chức khoa học",
    desc: "Phân loại câu hỏi, đề thi theo hệ thống",
    icon: BookOpen
  },
  {
    title: "Dễ dàng sử dụng",
    desc: "Giao diện trực quan, thao tác đơn giản",
    icon: Users
  },
  {
    title: "Tái sử dụng hiệu quả",
    desc: "Lưu trữ và chia sẻ tài nguyên giảng dạy",
    icon: Library
  },
];

export default function Index() {
  const navigate = useNavigate();

  const scrollToSection = (id: string) => {
    const el = document.getElementById(id);
    if (el) {
      el.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-background via-background to-muted/20">
      {/* Header */}
      <header className="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="container mx-auto flex h-16 items-center justify-between px-4 sm:px-6">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-blue-600 to-purple-600 shadow-lg shadow-blue-500/25">
              <FileQuestion className="h-5 w-5 text-white" />
            </div>
            <div>
              <p className="text-lg font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                Exam AI
              </p>
              <p className="text-xs text-muted-foreground hidden sm:block">
                Quản lý ngân hàng câu hỏi thông minh
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Button
              variant="ghost"
              className="hidden md:inline-flex"
              onClick={() => scrollToSection("features")}
            >
              Tính năng
            </Button>
            <Button
              variant="ghost"
              className="hidden md:inline-flex"
              onClick={() => scrollToSection("roles")}
            >
              Người dùng
            </Button>
            <Button onClick={() => navigate("/auth")} className="bg-gradient-to-r from-blue-600 to-purple-600">
              Đăng nhập <ArrowRight className="ml-2 h-4 w-4" />
            </Button>
          </div>
        </div>
      </header>

      <main className="container mx-auto px-4 sm:px-6 py-8 sm:py-12 space-y-16 sm:space-y-24">
        {/* Hero Section */}
        <section className="grid gap-8 lg:grid-cols-2 lg:items-center lg:gap-12 pt-4 sm:pt-8">
          <div className="space-y-6">
            <Badge variant="secondary" className="text-sm">
              Dành cho Giáo viên · Quản trị viên
            </Badge>
            <div className="space-y-4">
              <h1 className="text-3xl sm:text-4xl md:text-5xl lg:text-6xl font-bold tracking-tight bg-gradient-to-r from-blue-600 via-purple-600 to-pink-600 bg-clip-text text-transparent">
                Ngân hàng câu hỏi thông minh với AI
              </h1>
              <p className="text-lg sm:text-xl text-muted-foreground leading-relaxed">
                Nền tảng quản lý ngân hàng câu hỏi, đề thi và tài liệu giảng dạy với trí tuệ nhân tạo.
                Tự động hóa việc tạo câu hỏi, tổ chức và tìm kiếm tài nguyên giáo dục hiệu quả.
              </p>
            </div>
            <div className="flex flex-wrap gap-3">
              <Button
                size="lg"
                onClick={() => navigate("/auth")}
                className="bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700"
              >
                Bắt đầu ngay
                <ArrowRight className="ml-2 h-4 w-4" />
              </Button>
              <Button size="lg" variant="outline" onClick={() => scrollToSection("features")}>
                Tìm hiểu thêm
              </Button>
            </div>

            {/* Highlights */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-4">
              {highlights.map((item) => (
                <span
                  key={item}
                  className="inline-flex items-center gap-2 rounded-lg border bg-card px-4 py-2.5 text-sm font-medium shadow-sm"
                >
                  <CheckCircle2 className="h-4 w-4 text-green-600 shrink-0" />
                  <span className="text-foreground">{item}</span>
                </span>
              ))}
            </div>
          </div>

          {/* Metrics Cards */}
          <div className="space-y-4">
            {metrics.map((item) => {
              const Icon = item.icon;
              return (
                <Card key={item.label} className="border-2 hover:border-blue-200 transition-all hover:shadow-lg">
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <div className="space-y-1">
                      <CardTitle className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                        {item.value}
                      </CardTitle>
                      <CardDescription className="font-semibold text-base text-foreground">
                        {item.label}
                      </CardDescription>
                    </div>
                    <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br from-blue-100 to-purple-100">
                      <Icon className="h-6 w-6 text-blue-600" />
                    </div>
                  </CardHeader>
                  <CardContent>
                    <p className="text-sm text-muted-foreground">{item.detail}</p>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        </section>

        {/* Features */}
        <section id="features" className="space-y-10">
          <div className="text-center space-y-4 max-w-3xl mx-auto">
            <Badge variant="outline" className="text-sm">Tính năng nổi bật</Badge>
            <h2 className="text-3xl sm:text-4xl md:text-5xl font-bold tracking-tight">
              Giải pháp quản lý tài nguyên giảng dạy
            </h2>
            <p className="text-lg text-muted-foreground">
              Từ tạo câu hỏi, quản lý đề thi, đến tổ chức tài liệu -
              tất cả trong một nền tảng thống nhất cho giáo viên.
            </p>
          </div>
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {features.map((feature) => {
              const Icon = feature.icon;
              return (
                <Card
                  key={feature.title}
                  className="border-2 transition-all hover:shadow-xl hover:border-blue-200 hover:-translate-y-1"
                >
                  <CardHeader className="space-y-4">
                    <div className="flex flex-col items-center text-center gap-4">
                      <div className="flex h-16 w-16 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-blue-100 to-purple-100">
                        <Icon className="h-8 w-8 text-blue-600" />
                      </div>
                      <div className="space-y-2">
                        <CardTitle className="text-xl">{feature.title}</CardTitle>
                        <p className="text-muted-foreground leading-relaxed text-sm">{feature.desc}</p>
                      </div>
                    </div>
                  </CardHeader>
                </Card>
              );
            })}
          </div>
        </section>

        {/* Benefits */}
        <section className="space-y-10">
          <div className="text-center space-y-4 max-w-3xl mx-auto">
            <Badge variant="outline" className="text-sm">Lợi ích</Badge>
            <h2 className="text-3xl sm:text-4xl font-bold tracking-tight">
              Tại sao chọn Exam AI?
            </h2>
            <p className="text-lg text-muted-foreground">
              Nâng cao hiệu quả quản lý và tổ chức tài nguyên giảng dạy
            </p>
          </div>
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {benefits.map((item) => {
              const Icon = item.icon;
              return (
                <Card key={item.title} className="text-center border-2 hover:border-blue-200 transition-all">
                  <CardHeader className="space-y-4">
                    <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-blue-100 to-purple-100">
                      <Icon className="h-8 w-8 text-blue-600" />
                    </div>
                    <div className="space-y-2">
                      <CardTitle className="text-lg">{item.title}</CardTitle>
                      <CardDescription className="text-sm">{item.desc}</CardDescription>
                    </div>
                  </CardHeader>
                </Card>
              );
            })}
          </div>
        </section>

        {/* Roles */}
        <section id="roles" className="space-y-10">
          <div className="text-center space-y-4 max-w-3xl mx-auto">
            <Badge variant="outline" className="text-sm">Dành cho ai?</Badge>
            <h2 className="text-3xl sm:text-4xl font-bold tracking-tight">
              Hai vai trò, hai quy trình
            </h2>
            <p className="text-lg text-muted-foreground">
              Hệ thống được thiết kế cho giáo viên và quản trị viên với quy trình làm việc tối ưu
            </p>
          </div>

          <div className="grid gap-8 lg:grid-cols-2 max-w-4xl mx-auto">
            {roles.map((role, idx) => {
              const Icon = role.icon;
              return (
                <Card key={role.title} className="border-2 hover:border-blue-200 transition-all hover:shadow-lg">
                  <CardHeader className="space-y-4">
                    <div className="flex items-center justify-between">
                      <div className="flex h-12 w-12 items-center justify-center rounded-full bg-gradient-to-br from-blue-100 to-purple-100 font-bold text-blue-600 text-xl">
                        {idx + 1}
                      </div>
                      <Icon className={`h-10 w-10 ${role.color}`} />
                    </div>
                    <div className="space-y-3">
                      <CardTitle className="text-2xl">{role.title}</CardTitle>
                      <CardDescription className="text-base leading-relaxed">
                        {role.desc}
                      </CardDescription>
                    </div>
                  </CardHeader>
                </Card>
              );
            })}
          </div>
        </section>

        {/* CTA */}
        <section>
          <Card className="border-2 border-blue-200 bg-gradient-to-br from-blue-50 to-purple-50">
            <CardContent className="flex flex-col gap-6 p-8 lg:p-12 lg:flex-row lg:items-center lg:justify-between">
              <div className="space-y-3 flex-1">
                <Badge className="mb-2 bg-gradient-to-r from-blue-600 to-purple-600">
                  Bắt đầu ngay hôm nay
                </Badge>
                <h3 className="text-2xl sm:text-3xl font-bold">
                  Sẵn sàng tổ chức ngân hàng câu hỏi của bạn?
                </h3>
                <p className="text-muted-foreground text-lg">
                  Đăng nhập để khám phá hệ thống quản lý ngân hàng câu hỏi thông minh,
                  tạo đề thi tự động và tổ chức tài liệu giảng dạy hiệu quả.
                </p>
              </div>
              <div className="flex flex-col sm:flex-row gap-3 lg:shrink-0">
                <Button
                  size="lg"
                  onClick={() => navigate("/auth")}
                  className="bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700"
                >
                  Đăng nhập ngay
                  <ArrowRight className="ml-2 h-4 w-4" />
                </Button>
                <Button
                  size="lg"
                  variant="outline"
                  onClick={() => scrollToSection("features")}
                >
                  Xem tính năng
                </Button>
              </div>
            </CardContent>
          </Card>
        </section>
      </main>

      {/* Footer */}
      <footer className="border-t bg-muted/30">
        <div className="container mx-auto px-4 sm:px-6 py-8">
          <div className="flex flex-col items-center justify-between gap-4 sm:flex-row">
            <div className="flex items-center gap-3">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-blue-600 to-purple-600">
                <FileQuestion className="h-4 w-4 text-white" />
              </div>
              <span className="font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                Exam AI
              </span>
              <span className="text-muted-foreground">© 2026</span>
            </div>
            <p className="text-sm text-muted-foreground text-center">
              Hệ thống quản lý ngân hàng câu hỏi thông minh cho giáo viên
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
