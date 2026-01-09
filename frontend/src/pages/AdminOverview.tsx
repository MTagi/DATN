import { useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import { Users, BookOpen, ClipboardList, AlertCircle } from "lucide-react";
import { PageHeader } from "@/components/patterns";
import { StatsCard, ChartCard, GridSkeleton } from "@/components/data-viz";
import { api } from "@/lib/api";
import { AdminDashboard } from "@/types";
import { Alert, AlertDescription } from "@/components/ui/alert";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  PieChart,
  Pie,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from "recharts";

const CHART_COLORS = [
  "hsl(var(--chart-1))",
  "hsl(var(--chart-2))",
  "hsl(var(--chart-3))",
  "hsl(var(--chart-4))",
  "hsl(var(--chart-5))",
];

const BLOOM_COLORS: Record<string, string> = {
  "Nhớ": "hsl(var(--chart-1))",
  "Hiểu": "hsl(var(--chart-2))",
  "Vận dụng": "hsl(var(--chart-3))",
  "Phân tích": "hsl(var(--chart-4))",
  "Đánh giá": "hsl(var(--chart-5))",
  "Sáng tạo": "hsl(280, 70%, 50%)",
  remember: "hsl(var(--chart-1))",
  understand: "hsl(var(--chart-2))",
  apply: "hsl(var(--chart-3))",
  analyze: "hsl(var(--chart-4))",
  evaluate: "hsl(var(--chart-5))",
  create: "hsl(280, 70%, 50%)",
};

export default function AdminOverview() {
  const { data, isLoading, error } = useQuery<AdminDashboard>({
    queryKey: ["admin-dashboard"],
    queryFn: api.getAdminDashboard,
    refetchInterval: 60000,
  });

  const bloomData = useMemo(() => {
    if (!data?.questions?.by_bloom_level) return [];
    return Object.entries(data.questions.by_bloom_level).map(([name, value], index) => {
      const fill = BLOOM_COLORS[name] || CHART_COLORS[index % CHART_COLORS.length];
      return { name, value, fill };
    });
  }, [data]);

  const subjectData = useMemo(() => {
    if (!data?.questions?.by_subject) return [];
    return Object.entries(data.questions.by_subject)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 6)
      .map(([name, value]) => ({ name, value }));
  }, [data]);

  const toPercent = (part: number, total: number) => (total > 0 ? Math.round((part / total) * 100) : 0);

  if (isLoading) {
    return (
      <div className="space-y-8 animate-in fade-in">
        <div>
          <div className="h-10 w-64 bg-muted rounded animate-pulse mb-2" />
          <div className="h-6 w-96 bg-muted rounded animate-pulse" />
        </div>
        <GridSkeleton columns={4} rows={1} />
        <GridSkeleton columns={2} rows={1} />
      </div>
    );
  }

  if (error) {
    return (
      <Alert variant="destructive">
        <AlertCircle className="h-4 w-4" />
        <AlertDescription>Không thể tải dữ liệu dashboard: {String(error)}</AlertDescription>
      </Alert>
    );
  }

  return (
    <div className="space-y-6 animate-in slide-in-from-bottom">
      <PageHeader
        title="Tổng quan hệ thống"
        description="Giám sát và thống kê toàn bộ hệ thống ExamAI"
        breadcrumbs={[{ label: "Admin" }, { label: "Dashboard" }]}
        className="space-y-2 [&_h1]:text-3xl [&_h1]:font-semibold [&_p]:text-sm"
      />

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <StatsCard
          title="Tổng người dùng"
          value={data?.users?.total_users ?? 0}
          icon={Users}
          description={`${data?.users?.active_users ?? 0} đang hoạt động`}
          trend={{
            value: toPercent(data?.users?.new_users_this_week ?? 0, data?.users?.total_users ?? 0),
            label: "tuần này",
          }}
          className="rounded-2xl border-muted/40 bg-card/80 shadow-sm"
        />
        <StatsCard
          title="Giáo viên"
          value={data?.users?.total_teachers ?? 0}
          icon={Users}
          description="Tổng số giáo viên"
          className="rounded-2xl border-muted/40 bg-card/80 shadow-sm"
        />
        <StatsCard
          title="Câu hỏi"
          value={data?.questions?.total_questions ?? 0}
          icon={BookOpen}
          description={`${data?.questions?.ai_generated ?? 0} tạo bằng AI`}
          trend={{
            value: toPercent(
              data?.questions?.questions_this_week ?? 0,
              data?.questions?.total_questions ?? 0
            ),
            label: "tuần này",
          }}
          className="rounded-2xl border-muted/40 bg-card/80 shadow-sm"
        />
        <StatsCard
          title="Đề thi"
          value={data?.exams?.total_exams ?? 0}
          icon={ClipboardList}
          description={`TB ${data?.exams?.avg_questions_per_exam?.toFixed(1) ?? 0} câu/đề`}
          trend={{
            value: toPercent(data?.exams?.exams_this_week ?? 0, data?.exams?.total_exams ?? 0),
            label: "tuần này",
          }}
          className="rounded-2xl border-muted/40 bg-card/80 shadow-sm"
        />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <ChartCard
          title="Phân bố câu hỏi theo Bloom"
          description="Mức độ nhận thức của câu hỏi trong hệ thống"
          className="rounded-2xl border-muted/40 bg-card/80 shadow-sm"
        >
          {bloomData.length === 0 ? (
            <div className="text-sm text-muted-foreground py-12 text-center">
              Chưa có dữ liệu thống kê.
            </div>
          ) : (
            <ResponsiveContainer width="100%" height={280}>
              <PieChart>
                <Pie
                  data={bloomData}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  outerRadius={95}
                  label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                >
                  {bloomData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.fill} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          )}
        </ChartCard>

        <ChartCard
          title="Câu hỏi theo môn học"
          description="Top môn học có nhiều câu hỏi nhất"
          className="rounded-2xl border-muted/40 bg-card/80 shadow-sm"
        >
          {subjectData.length === 0 ? (
            <div className="text-sm text-muted-foreground py-12 text-center">
              Chưa có dữ liệu thống kê.
            </div>
          ) : (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={subjectData} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
                <XAxis type="number" className="text-xs" />
                <YAxis dataKey="name" type="category" width={100} className="text-xs" />
                <Tooltip />
                <Bar dataKey="value" fill="hsl(var(--chart-1))" radius={[0, 8, 8, 0]} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </ChartCard>
      </div>

      <div className="text-center text-xs text-muted-foreground">
        Cập nhật lần cuối: {data?.generated_at ? new Date(data.generated_at).toLocaleString("vi-VN") : "N/A"}
      </div>
    </div>
  );
}
