import { useEffect, useMemo, useState } from "react";
import { Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { api } from "@/lib/api";
import { AIQuestionReviewPayload } from "@/types";
import { toast } from "sonner";

type AIQuestionReviewDialogProps = {
  payload: AIQuestionReviewPayload | null;
  onClose: () => void;
  onSaved?: (savedIds: string[]) => void;
};

const getBloomLabel = (level?: string) => {
  if (!level) return "";
  return level.charAt(0).toUpperCase() + level.slice(1);
};

const getTypeLabel = (type?: string) => {
  if (type === "true_false") return "Đúng/Sai";
  if (type === "multi_choice") return "Nhiều đáp án";
  if (type === "single_choice") return "Một đáp án";
  return type || "";
};

export function AIQuestionReviewDialog({
  payload,
  onClose,
  onSaved,
}: AIQuestionReviewDialogProps) {
  const [selectedIds, setSelectedIds] = useState<Set<string>>(new Set());
  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => {
    if (!payload?.questions?.length) {
      setSelectedIds(new Set());
      return;
    }
    setSelectedIds(new Set(payload.questions.map((q) => q.id)));
  }, [payload]);

  const selectedQuestions = useMemo(() => {
    if (!payload) return [];
    return payload.questions.filter((q) => selectedIds.has(q.id));
  }, [payload, selectedIds]);

  const handleToggleQuestion = (questionId: string, checked: boolean) => {
    setSelectedIds((prev) => {
      const next = new Set(prev);
      if (checked) {
        next.add(questionId);
      } else {
        next.delete(questionId);
      }
      return next;
    });
  };

  const handleSelectAll = () => {
    if (!payload) return;
    setSelectedIds(new Set(payload.questions.map((q) => q.id)));
  };

  const handleClearSelection = () => {
    setSelectedIds(new Set());
  };

  const handleSaveSelected = async () => {
    if (!payload) {
      toast.error("Không có dữ liệu để lưu");
      return;
    }

    if (selectedQuestions.length === 0) {
      toast.error("Vui lòng chọn ít nhất 1 câu hỏi để lưu");
      return;
    }

    setIsSaving(true);
    try {
      const payloadToSave = selectedQuestions.map((question) => ({
        content: question.content,
        subject_id: payload.subject_id,
        topic_id: question.topic_id,
        grade_id: Number(payload.grade_level),
        bloom_level: question.bloom_level,
        type: question.type,
        answers: (question.answers || []).map((answer) => ({
          content: answer.content,
          is_correct: answer.is_correct,
        })),
        images: Array.isArray(question.images)
          ? question.images
          : question.images
            ? [question.images]
            : undefined,
      }));

      const savedQuestions = await api.bulkCreateQuestions(payloadToSave);
      toast.success(`Đã lưu ${savedQuestions.length} câu hỏi`);
      if (onSaved) {
        onSaved(savedQuestions.map((q) => q.id));
      } else {
        onClose();
      }
    } catch (error: any) {
      toast.error(error.message || "Không thể lưu câu hỏi đã chọn");
    } finally {
      setIsSaving(false);
    }
  };

  if (!payload) {
    return (
      <DialogContent className="max-w-lg">
        <DialogHeader>
          <DialogTitle>Danh sách câu hỏi AI</DialogTitle>
          <DialogDescription>Không có dữ liệu câu hỏi để hiển thị.</DialogDescription>
        </DialogHeader>
        <Alert>
          <AlertDescription>
            Vui lòng tạo câu hỏi AI trước khi mở khung này.
          </AlertDescription>
        </Alert>
        <DialogFooter className="mt-4">
          <Button type="button" onClick={onClose}>Đóng</Button>
        </DialogFooter>
      </DialogContent>
    );
  }

  return (
    <DialogContent className="max-w-5xl max-h-[90vh] overflow-hidden flex flex-col">
      <DialogHeader>
        <DialogTitle>Danh sách câu hỏi AI</DialogTitle>
        <DialogDescription>
          Chọn các câu hỏi cần lưu vào ngân hàng câu hỏi.
        </DialogDescription>
      </DialogHeader>

      <div className="flex-1 overflow-y-auto space-y-4 pr-1">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="text-sm text-muted-foreground">
            Tổng {payload.questions.length} câu hỏi · Đang chọn {selectedIds.size}
          </div>
          <div className="flex items-center gap-2">
            <Button type="button" variant="outline" size="sm" onClick={handleSelectAll}>
              Chọn tất cả
            </Button>
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={handleClearSelection}
              disabled={selectedIds.size === 0}
            >
              Bỏ chọn
            </Button>
          </div>
        </div>

        <div className="space-y-4">
          {payload.questions.map((question, index) => (
            <Card key={question.id} className="shadow-sm">
              <CardHeader className="space-y-3">
                <div className="flex items-start gap-3">
                  <Checkbox
                    checked={selectedIds.has(question.id)}
                    onCheckedChange={(checked) => handleToggleQuestion(question.id, checked === true)}
                  />
                  <div className="flex-1 space-y-1">
                    <CardTitle className="text-base">Câu {index + 1}</CardTitle>
                    <div className="flex flex-wrap gap-2">
                      {question.bloom_level && (
                        <Badge variant="secondary">Bloom: {getBloomLabel(question.bloom_level)}</Badge>
                      )}
                      {question.type && (
                        <Badge variant="outline">{getTypeLabel(question.type)}</Badge>
                      )}
                    </div>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="whitespace-pre-wrap text-sm">{question.content}</div>
                <div className="space-y-2">
                  {(question.answers || []).map((answer, answerIndex) => (
                    <div
                      key={answer.id ?? `${question.id}-${answerIndex}`}
                      className={`rounded-md border px-3 py-2 text-sm ${
                        answer.is_correct ? "border-emerald-200 bg-emerald-50" : "bg-background"
                      }`}
                    >
                      <span className="mr-2 font-semibold">
                        {String.fromCharCode(65 + (answerIndex % 26))}
                      </span>
                      <span className="whitespace-pre-wrap">{answer.content}</span>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>

      <DialogFooter className="mt-2">
        <Button
          type="button"
          variant="outline"
          onClick={handleClearSelection}
          disabled={selectedIds.size === 0}
        >
          Bỏ chọn
        </Button>
        <Button
          type="button"
          onClick={handleSaveSelected}
          disabled={isSaving || selectedIds.size === 0}
        >
          {isSaving ? (
            <>
              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              Đang lưu...
            </>
          ) : (
            `Lưu ${selectedIds.size} câu hỏi`
          )}
        </Button>
        <Button type="button" variant="ghost" onClick={onClose}>
          Đóng
        </Button>
      </DialogFooter>
    </DialogContent>
  );
}
