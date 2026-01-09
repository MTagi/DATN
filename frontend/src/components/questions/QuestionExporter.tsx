import { useState } from "react";
import { FileText, File } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { api } from "@/lib/api";
import { toast } from "sonner";

type ExportFormat = "docx" | "json" | "excel";

type ExportTemplate = {
  id: string;
  name: string;
  description: string;
  format: ExportFormat;
};

const exportTemplates: ExportTemplate[] = [
  {
    id: "docx",
    name: "DOCX",
    description: "Xuất danh sách câu hỏi dạng DOCX để in ấn",
    format: "docx",
  },
  {
    id: "json",
    name: "JSON",
    description: "Xuất dữ liệu câu hỏi dạng JSON để tích hợp hệ thống",
    format: "json",
  },
  {
    id: "excel",
    name: "Excel (.xlsx)",
    description: "Xuất dữ liệu câu hỏi dạng Excel để chỉnh sửa",
    format: "excel",
  },
];

type QuestionExporterProps = {
  questionIds?: string[];
};

export function QuestionExporter({ questionIds = [] }: QuestionExporterProps) {
  const [isExporting, setIsExporting] = useState(false);

  const handleExport = async (template: ExportTemplate) => {
    if (!questionIds.length) {
      toast.error("Chưa có câu hỏi để xuất");
      return;
    }

    setIsExporting(true);
    try {
      const blob = await api.exportQuestions(questionIds, template.format);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      const extension = template.format === "excel" ? "xlsx" : template.format;
      a.download = `questions_${new Date().toISOString().split("T")[0]}.${extension}`;
      a.click();
      window.URL.revokeObjectURL(url);
      toast.success(`Đã xuất file ${extension.toUpperCase()}`);
    } catch (error: any) {
      toast.error(error.message || "Không thể xuất file");
    } finally {
      setIsExporting(false);
    }
  };

  const getIcon = (format: ExportFormat) => {
    if (format === "excel") return File;
    return FileText;
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Xuất câu hỏi</CardTitle>
        <CardDescription>Xuất câu hỏi theo định dạng bạn chọn</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid gap-4 md:grid-cols-3">
          {exportTemplates.map((template) => {
            const Icon = getIcon(template.format);
            return (
              <button
                key={template.id}
                type="button"
                onClick={() => handleExport(template)}
                disabled={isExporting || questionIds.length === 0}
                className="group flex h-full flex-col items-start gap-3 rounded-lg border p-4 text-left transition hover:border-primary hover:bg-muted/30 disabled:cursor-not-allowed disabled:opacity-60"
              >
                <div className="flex items-center gap-2 text-sm font-medium">
                  <Icon className="h-4 w-4 text-muted-foreground group-hover:text-primary" />
                  {template.name}
                </div>
                <p className="text-sm text-muted-foreground">{template.description}</p>
                <div className="text-xs text-muted-foreground">
                  {isExporting ? "Đang xuất..." : "Nhấn để xuất file"}
                </div>
              </button>
            );
          })}
        </div>
      </CardContent>
    </Card>
  );
}
