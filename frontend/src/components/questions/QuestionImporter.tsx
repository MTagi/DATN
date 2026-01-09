import { useState } from "react";
import { FileText, File, AlertCircle } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { toast } from "sonner";

type ImportResult = {
  imported: number;
  failed: number;
  errors?: string[];
};

export function QuestionImporter() {
  const [isImporting, setIsImporting] = useState(false);
  const [importResult, setImportResult] = useState<ImportResult | null>(null);

  const handleFileImport = async (file: File, type: "excel" | "json") => {
    setIsImporting(true);
    setImportResult(null);

    try {
      toast.error("Backend hiện chưa hỗ trợ import câu hỏi. Vui lòng liên hệ admin để bật tính năng này.");
    } catch (error: any) {
      toast.error(error.message || "Không thể import file");
      setImportResult({
        imported: 0,
        failed: 1,
        errors: [error.message || "Lỗi không xác định"],
      });
    } finally {
      setIsImporting(false);
    }
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Import câu hỏi</CardTitle>
        <CardDescription>
          Backend hiện chưa hỗ trợ import câu hỏi.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          <Alert>
            <FileText className="h-4 w-4" />
            <AlertDescription>
              Tính năng import đang tạm khóa cho đến khi có API phía backend. Chỉ hỗ trợ JSON và Excel.
            </AlertDescription>
          </Alert>

          <div className="grid gap-3 md:grid-cols-2">
            {[
              { type: "excel", label: "Excel", icon: File, accept: ".xlsx,.xls" },
              { type: "json", label: "JSON", icon: FileText, accept: ".json" },
            ].map(({ type, label, icon: Icon, accept }) => (
              <label
                key={type}
                className="flex cursor-pointer flex-col items-center gap-2 rounded-lg border-2 border-dashed p-6 hover:bg-muted/50"
              >
                <Icon className="h-8 w-8 text-muted-foreground" />
                <span className="text-sm font-medium">{label}</span>
                <input
                  type="file"
                  accept={accept}
                  className="hidden"
                  onChange={(e) => {
                    const file = e.target.files?.[0];
                    if (file) handleFileImport(file, type);
                  }}
                  disabled={isImporting}
                />
              </label>
            ))}
          </div>

          {importResult && (
            <Alert variant={importResult.failed > 0 ? "destructive" : "default"}>
              <AlertCircle className="h-4 w-4" />
              <AlertDescription>
                <div className="space-y-1">
                  <div>Đã import: {importResult.imported} câu hỏi</div>
                  {importResult.failed > 0 && <div>Thất bại: {importResult.failed}</div>}
                  {importResult.errors && importResult.errors.length > 0 && (
                    <div className="mt-2 text-xs">
                      {importResult.errors.map((err, idx) => (
                        <div key={idx}>- {err}</div>
                      ))}
                    </div>
                  )}
                </div>
              </AlertDescription>
            </Alert>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
