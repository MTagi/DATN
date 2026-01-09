import { useState, useEffect } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Sparkles, Plus, X, Loader2 } from "lucide-react";
import { toast } from "sonner";
import { api } from "@/lib/api";
import { Subject, Grade, Topic } from "@/types";

interface AIExamGenerateDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSuccess?: () => void;
}

interface RequirementItem {
  id: string;
  text: string;
  count: number;
}

export function AIExamGenerateDialog({ open, onOpenChange, onSuccess }: AIExamGenerateDialogProps) {
  const queryClient = useQueryClient();
  const [title, setTitle] = useState("");
  const [gradeId, setGradeId] = useState("");
  const [subjectId, setSubjectId] = useState("");
  const [description, setDescription] = useState("");
  const [requirements, setRequirements] = useState<RequirementItem[]>([
    { id: "1", text: "", count: 1 }
  ]);

  const { data: subjects } = useQuery<Subject[]>({
    queryKey: ["subjects"],
    queryFn: api.getSubjects,
  });

  const { data: grades } = useQuery<Grade[]>({
    queryKey: ["grades"],
    queryFn: api.getGrades,
  });

  const { data: topics } = useQuery<Topic[]>({
    queryKey: ["topics", subjectId],
    queryFn: () => api.getTopics(subjectId || undefined),
    enabled: !!subjectId,
  });

  // Filter topics by grade
  const availableTopics = topics?.filter(t => String(t.grade_id) === String(gradeId)) || [];

  const generateExamMutation = useMutation({
    mutationFn: async () => {
      const normalizedRequirements = requirements
        .filter((r) => r.text.trim())
        .map((r) => ({ text: r.text.trim(), count: r.count }));
      const requirementText = normalizedRequirements
        .map((r, idx) => `${idx + 1}. [${r.count} câu] ${r.text}`)
        .join("\n");
      const totalQuestions = normalizedRequirements.reduce((sum, r) => sum + r.count, 0);

      return api.generateExamWithAI({
        title,
        subject_id: subjectId,
        grade_id: gradeId,
        description: description || undefined,
        topic_ids: availableTopics.map(t => t.id),
        num_questions: totalQuestions,
        requirements: normalizedRequirements,
        requirement_text: requirementText || undefined,
        auto_generate_if_missing: false,
      });
    },
    onSuccess: (data) => {
      toast.success("Đã tạo đề thi với AI thành công!");
      if (data?.report?.warning) {
        toast.info(data.report.warning);
      }
      queryClient.invalidateQueries({ queryKey: ["exams"] });
      handleClose();
      onSuccess?.();
    },
    onError: (error: any) => {
      toast.error(error.message || "Không thể tạo đề thi");
    },
  });

  const handleClose = () => {
    setTitle("");
    setGradeId("");
    setSubjectId("");
    setDescription("");
    setRequirements([{ id: "1", text: "", count: 1 }]);
    onOpenChange(false);
  };

  const addRequirement = () => {
    setRequirements([...requirements, { id: Date.now().toString(), text: "", count: 1 }]);
  };

  const removeRequirement = (id: string) => {
    if (requirements.length > 1) {
      setRequirements(requirements.filter(r => r.id !== id));
    }
  };

  const updateRequirement = (id: string, field: "text" | "count", value: string | number) => {
    setRequirements(requirements.map(r =>
      r.id === id ? { ...r, [field]: value } : r
    ));
  };

  const totalQuestions = requirements.reduce((sum, r) => sum + (r.text.trim() ? r.count : 0), 0);

  useEffect(() => {
    if (!open) {
      handleClose();
    }
  }, [open]);

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-4xl max-h-[90vh] flex flex-col overflow-hidden">
        <DialogHeader>
          <DialogTitle className="text-2xl flex items-center gap-2">
            <Sparkles className="h-6 w-6 text-primary" />
            Tạo đề thi với AI
          </DialogTitle>
        </DialogHeader>

        <div className="flex-1 overflow-y-auto space-y-4 pr-2">
          {/* Basic Information */}
          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Thông tin đề thi</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="ai-title">Tiêu đề đề thi *</Label>
                  <Input
                    id="ai-title"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    placeholder="VD: Đề kiểm tra Hóa học lần 1"
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="ai-grade">Khối lớp *</Label>
                  <Select value={gradeId} onValueChange={setGradeId}>
                    <SelectTrigger id="ai-grade">
                      <SelectValue placeholder="Chọn khối lớp" />
                    </SelectTrigger>
                    <SelectContent>
                      {grades?.map((grade) => (
                        <SelectItem key={grade.id} value={String(grade.id)}>
                          {grade.name}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="ai-subject">Môn học *</Label>
                  <Select value={subjectId} onValueChange={setSubjectId} disabled={!gradeId}>
                    <SelectTrigger id="ai-subject">
                      <SelectValue placeholder={gradeId ? "Chọn môn học" : "Chọn khối lớp trước"} />
                    </SelectTrigger>
                    <SelectContent>
                      {subjects?.map((subject) => (
                        <SelectItem key={subject.id} value={subject.id}>
                          {subject.name}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-2">
                  <Label>Chủ đề</Label>
                  <div className="flex gap-1.5 flex-wrap min-h-[2.5rem] items-center border rounded-md px-3 py-2">
                    {availableTopics.length === 0 ? (
                      <span className="text-sm text-muted-foreground">
                        {gradeId && subjectId ? "Không có chủ đề" : "Chọn lớp và môn học"}
                      </span>
                    ) : (
                      availableTopics.map(topic => (
                        <Badge key={topic.id} variant="outline" className="text-xs">
                          {topic.name}
                        </Badge>
                      ))
                    )}
                  </div>
                </div>
              </div>

              <div className="space-y-2">
                <Label htmlFor="ai-description">Mô tả (tùy chọn)</Label>
                <Textarea
                  id="ai-description"
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Nhập mô tả cho đề thi..."
                  rows={2}
                />
              </div>
            </CardContent>
          </Card>

          {/* Requirements Matrix */}
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <div>
                  <CardTitle className="text-lg">Ma trận yêu cầu đề thi</CardTitle>
                  <p className="text-sm text-muted-foreground mt-1">
                    AI sẽ dùng embedding để tìm câu hỏi phù hợp với từng yêu cầu
                  </p>
                </div>
                <Badge variant="secondary" className="text-sm">
                  Tổng: {totalQuestions} câu
                </Badge>
              </div>
            </CardHeader>
            <CardContent className="space-y-3">
              {requirements.map((req, index) => (
                <div key={req.id} className="flex gap-3 items-start">
                  <div className="flex-shrink-0 w-8 h-10 flex items-center justify-center font-semibold text-sm text-muted-foreground">
                    {index + 1}.
                  </div>
                  <div className="flex-1">
                    <Input
                      value={req.text}
                      onChange={(e) => updateRequirement(req.id, "text", e.target.value)}
                      placeholder="VD: Tính chất hóa học của axit mạnh, phản ứng với bazơ"
                    />
                  </div>
                  <div className="flex-shrink-0 w-24">
                    <Input
                      type="number"
                      min="1"
                      max="20"
                      value={req.count}
                      onChange={(e) => updateRequirement(req.id, "count", parseInt(e.target.value) || 1)}
                      className="text-center"
                    />
                  </div>
                  <Button
                    variant="ghost"
                    size="icon"
                    onClick={() => removeRequirement(req.id)}
                    disabled={requirements.length === 1}
                    className="flex-shrink-0 text-destructive hover:text-destructive"
                  >
                    <X className="h-4 w-4" />
                  </Button>
                </div>
              ))}

              <Button
                variant="outline"
                onClick={addRequirement}
                className="w-full"
                disabled={requirements.length >= 10}
              >
                <Plus className="h-4 w-4 mr-2" />
                Thêm yêu cầu
              </Button>

              {availableTopics.length === 0 && gradeId && subjectId && (
                <div className="bg-yellow-50 dark:bg-yellow-950/30 border border-yellow-200 dark:border-yellow-800 rounded-lg p-3">
                  <p className="text-sm text-yellow-800 dark:text-yellow-200">
                    ⚠️ Không có chủ đề nào cho lớp và môn học đã chọn. Vui lòng kiểm tra lại.
                  </p>
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Footer */}
        <div className="flex justify-end gap-2 pt-4 border-t flex-shrink-0 bg-background">
          <Button variant="outline" onClick={handleClose} disabled={generateExamMutation.isPending}>
            Hủy
          </Button>
          <Button
            onClick={() => generateExamMutation.mutate()}
            disabled={
              generateExamMutation.isPending ||
              !title ||
              !gradeId ||
              !subjectId ||
              availableTopics.length === 0 ||
              totalQuestions === 0
            }
          >
            {generateExamMutation.isPending ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Đang tạo với AI...
              </>
            ) : (
              <>
                <Sparkles className="mr-2 h-4 w-4" />
                Tạo đề thi với AI
              </>
            )}
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}
