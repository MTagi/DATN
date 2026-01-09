import { useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ClipboardList, FileText, CheckCircle2, Plus, Trash2, Eye, Pencil, Sparkles } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { toast } from "sonner";
import { api } from "@/lib/api";
import { Exam, Question } from "@/types";
import { CreateExamDialog } from "@/components/exams/CreateExamDialog";
import { AIExamGenerateDialog } from "@/components/exams/AIExamGenerateDialog";

export default function ExamCenter() {
  const queryClient = useQueryClient();
  const [selectedExam, setSelectedExam] = useState<string | null>(null);
  const [showCreateDialog, setShowCreateDialog] = useState(false);
  const [showAIDialog, setShowAIDialog] = useState(false);
  const [viewExamId, setViewExamId] = useState<string | null>(null);
  const [editExamId, setEditExamId] = useState<string | null>(null);
  const [viewQuestions, setViewQuestions] = useState<Question[]>([]);
  const [viewQuestionsLoading, setViewQuestionsLoading] = useState(false);
  const [viewQuestionsError, setViewQuestionsError] = useState<string | null>(null);

  const { data: exams, isLoading: loadingExams } = useQuery<Exam[]>({
    queryKey: ["exams"],
    queryFn: () => api.getExams({ limit: 50 }),
  });

  const viewExamQuery = useQuery<Exam>({
    queryKey: ["exam", viewExamId],
    queryFn: () => api.getExam(viewExamId || "", { include_questions: true }),
    enabled: !!viewExamId,
  });

  useEffect(() => {
    if (!selectedExam && exams?.length) {
      setSelectedExam(exams[0].id);
    }
  }, [exams, selectedExam]);

  useEffect(() => {
    if (!viewExamId) {
      setViewQuestions([]);
      setViewQuestionsError(null);
      setViewQuestionsLoading(false);
    }
  }, [viewExamId]);

  useEffect(() => {
    if (!viewExamId || !viewExamQuery.data) return;
    let active = true;

    const buildPlaceholderQuestion = (questionId: string): Question => ({
      id: questionId,
      content: "Không tải được nội dung câu hỏi.",
      subject_id: "",
      topic_id: "",
      grade_id: 0,
      bloom_level: "",
      type: "single_choice",
      answers: [],
    });

    const loadQuestions = async () => {
      setViewQuestionsLoading(true);
      setViewQuestionsError(null);

      try {
        const exam = viewExamQuery.data;
        const questionMap = new Map<string, Question>();
        const orderRefs = (exam.exam_questions ?? [])
          .map((item, index) => ({
            question_id: item.question_id,
            display_order: item.display_order ?? index + 1,
          }))
          .sort((a, b) => a.display_order - b.display_order);

        if (exam.questions?.length) {
          exam.questions.forEach((question) => {
            questionMap.set(question.id, question);
          });
        }

        const fetchIds = new Set<string>();
        if (orderRefs.length) {
          orderRefs.forEach((ref) => {
            const question = questionMap.get(ref.question_id);
            if (!question || !question.answers?.length) {
              fetchIds.add(ref.question_id);
            }
          });
        } else if (exam.questions?.length) {
          exam.questions.forEach((question) => {
            if (!question.answers?.length) {
              fetchIds.add(question.id);
            }
          });
        }

        if (fetchIds.size) {
          const fetched = await Promise.all(
            Array.from(fetchIds).map((questionId) =>
              api.getQuestion(questionId).catch(() => null),
            ),
          );
          if (!active) return;
          fetched.forEach((question) => {
            if (question) {
              questionMap.set(question.id, question);
            }
          });
        }

        if (!active) return;

        const orderedIds = orderRefs.length
          ? orderRefs.map((ref) => ref.question_id)
          : exam.questions?.map((question) => question.id) ?? [];

        const orderedQuestions = orderedIds.length
          ? orderedIds.map((id) => questionMap.get(id) ?? buildPlaceholderQuestion(id))
          : Array.from(questionMap.values());

        setViewQuestions(orderedQuestions);
      } catch (error) {
        if (active) {
          setViewQuestionsError("Không tải được danh sách câu hỏi.");
        }
      } finally {
        if (active) {
          setViewQuestionsLoading(false);
        }
      }
    };

    void loadQuestions();

    return () => {
      active = false;
    };
  }, [viewExamId, viewExamQuery.data]);


  const deleteExamMutation = useMutation({
    mutationFn: (examId: string) => api.deleteExam(examId),
    onSuccess: () => {
      toast.success("Đã xóa đề thi");
      queryClient.invalidateQueries({ queryKey: ["exams"] });
      if (selectedExam && exams?.some((e) => e.id === selectedExam)) {
        setSelectedExam(null);
      }
    },
    onError: (err: Error) => toast.error(err.message || "Lỗi khi xóa đề thi"),
  });

  const handleDeleteExam = (examId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    if (confirm("Bạn có chắc chắn muốn xóa đề thi này?")) {
      deleteExamMutation.mutate(examId);
    }
  };

  const handleViewExam = (examId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    setViewExamId(examId);
  };

  const handleEditExam = (examId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    setEditExamId(examId);
  };


  const viewExamSummary = viewExamQuery.data ?? exams?.find((exam) => exam.id === viewExamId);
  const getAnswerLabel = (index: number) => {
    const base = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
    return base[index] ?? String(index + 1);
  };

  if (loadingExams) {
    return (
      <div className="space-y-6">
        <div>
          <div className="h-8 w-64 bg-muted rounded-lg animate-pulse mb-2" />
          <div className="h-5 w-96 bg-muted rounded-lg animate-pulse" />
        </div>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[...Array(4)].map((_, i) => (
            <Card key={i} className="border-0 shadow-sm">
              <CardContent className="p-4">
                <div className="h-20 bg-muted rounded-lg animate-pulse" />
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <Dialog
        open={!!viewExamId}
        onOpenChange={(open) => {
          if (!open) setViewExamId(null);
        }}
      >
        <DialogContent className="max-w-3xl max-h-[85vh] overflow-hidden flex flex-col">
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2">
              <FileText className="h-5 w-5 text-primary" />
              {viewExamSummary?.title || "Chi tiết đề thi"}
            </DialogTitle>
            <DialogDescription>Xem thông tin đề thi và danh sách câu hỏi.</DialogDescription>
          </DialogHeader>
          <div className="flex-1 overflow-y-auto space-y-4 pt-2">
            {viewExamQuery.isLoading && (
              <div className="text-center py-8 text-muted-foreground">Đang tải...</div>
            )}
            {viewExamQuery.isError && (
              <div className="text-center py-8 text-destructive">Không tải được đề thi.</div>
            )}
            {viewExamQuery.data && (
              <div className="space-y-6">
                <div className="rounded-2xl border bg-gradient-to-br from-primary/5 via-background to-background p-5">
                  <div className="flex flex-col gap-3">
                    <div>
                      <h2 className="text-xl font-semibold text-foreground">{viewExamQuery.data.title}</h2>
                      <p className="text-sm text-muted-foreground mt-1 whitespace-pre-line">
                        {viewExamQuery.data.description || "Không có mô tả đề thi."}
                      </p>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      <Badge variant="outline">{viewExamQuery.data.subject || "Chưa phân loại"}</Badge>
                      {typeof viewExamQuery.data.grade_level === "number" && (
                        <Badge variant="secondary">Khối {viewExamQuery.data.grade_level}</Badge>
                      )}
                      {typeof viewExamQuery.data.duration === "number" && (
                        <Badge variant="outline">{viewExamQuery.data.duration} phút</Badge>
                      )}
                      <Badge className="bg-emerald-100 text-emerald-700 dark:bg-emerald-900 dark:text-emerald-300">
                        {(viewQuestions.length ||
                          viewExamQuery.data.question_count ||
                          viewExamQuery.data.questions?.length ||
                          viewExamQuery.data.exam_questions?.length ||
                          0)}{" "}
                        câu hỏi
                      </Badge>
                      {viewExamQuery.data.created_at && (
                        <Badge variant="outline" className="text-xs">
                          {new Date(viewExamQuery.data.created_at).toLocaleDateString("vi-VN")}
                        </Badge>
                      )}
                    </div>
                  </div>
                </div>

                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <p className="text-base font-semibold">Danh sách câu hỏi</p>
                  </div>

                  {viewQuestionsLoading && (
                    <div className="space-y-3">
                      {Array.from({ length: 3 }).map((_, idx) => (
                        <div key={idx} className="rounded-xl border bg-muted/20 p-4 animate-pulse">
                          <div className="h-4 w-3/4 bg-muted rounded mb-3" />
                          <div className="space-y-2">
                            <div className="h-3 w-1/2 bg-muted rounded" />
                            <div className="h-3 w-2/3 bg-muted rounded" />
                          </div>
                        </div>
                      ))}
                    </div>
                  )}

                  {viewQuestionsError && (
                    <p className="text-sm text-destructive">{viewQuestionsError}</p>
                  )}

                  {!viewQuestionsLoading && !viewQuestionsError && viewQuestions.length === 0 && (
                    <p className="text-sm text-muted-foreground">Chưa có câu hỏi trong đề thi.</p>
                  )}

                  {!viewQuestionsLoading && !viewQuestionsError && viewQuestions.length > 0 && (
                    <div className="space-y-4">
                      {viewQuestions.map((question, idx) => (
                        <div key={question.id} className="rounded-2xl border bg-card p-4 shadow-sm">
                          <div className="flex items-start gap-3">
                            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary/10 text-sm font-semibold text-primary">
                              {idx + 1}
                            </div>
                            <div className="flex-1 space-y-3">
                              <div>
                                <p className="text-sm font-medium text-foreground whitespace-pre-line">
                                  {question.content || "—"}
                                </p>
                                <div className="mt-2 flex flex-wrap gap-2">
                                  {question.topic && (
                                    <Badge variant="outline" className="text-xs">
                                      {question.topic}
                                    </Badge>
                                  )}
                                  {question.bloom_level && (
                                    <Badge variant="secondary" className="text-xs capitalize">
                                      {question.bloom_level}
                                    </Badge>
                                  )}
                                  {question.type && (
                                    <Badge variant="outline" className="text-xs">
                                      {question.type}
                                    </Badge>
                                  )}
                                </div>
                              </div>

                              {question.answers?.length ? (
                                <div className="space-y-2">
                                  {question.answers.map((answer, answerIdx) => {
                                    const isCorrect = answer.is_correct;
                                    return (
                                      <div
                                        key={`${question.id}-${answerIdx}`}
                                        className={`flex items-start gap-3 rounded-lg border px-3 py-2 text-sm ${
                                          isCorrect
                                            ? "border-emerald-200 bg-emerald-50 text-emerald-700 dark:border-emerald-900/60 dark:bg-emerald-950/30 dark:text-emerald-200"
                                            : "border-muted bg-muted/30 text-foreground"
                                        }`}
                                      >
                                        <span className="font-semibold">{getAnswerLabel(answerIdx)}.</span>
                                        <span className="whitespace-pre-line">{answer.content || "—"}</span>
                                      </div>
                                    );
                                  })}
                                </div>
                              ) : (
                                <p className="text-sm text-muted-foreground">Chưa có đáp án.</p>
                              )}
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setViewExamId(null)}>
              Đóng
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Page Header */}
      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <ClipboardList className="h-6 w-6 text-primary" />
            Quản lý ngân hàng đề
          </h1>
          <p className="text-muted-foreground mt-1">
            Quản lý danh sách đề thi và tạo mới đề thi
          </p>
        </div>
        <div className="flex gap-2">
          <Button onClick={() => setShowCreateDialog(true)}>
            <Plus className="mr-2 h-4 w-4" />
            Tạo đề thi
          </Button>
          <Button
            onClick={() => setShowAIDialog(true)}
            className="bg-gradient-to-r from-violet-600 to-indigo-600 text-white hover:from-violet-700 hover:to-indigo-700 hover:text-white border-0"
          >
            <Sparkles className="mr-2 h-4 w-4 text-white" />
            Tạo đề thi với AI
          </Button>
        </div>
      </div>

      {/* Exam List */}
      <Card className="border-0 shadow-sm">
        <CardHeader className="border-b bg-muted/30">
          <CardTitle className="flex items-center gap-2">
            <FileText className="h-5 w-5 text-primary" />
            Danh sách đề thi
          </CardTitle>
        </CardHeader>
        <CardContent className="p-4">
          {loadingExams ? (
            <div className="text-center py-8 text-muted-foreground">Đang tải...</div>
          ) : exams && exams.length === 0 ? (
            <div className="text-center py-12">
              <FileText className="h-12 w-12 text-muted-foreground/50 mx-auto mb-4" />
              <h3 className="font-medium text-lg mb-2">Chưa có đề thi nào</h3>
              <p className="text-muted-foreground text-sm mb-4">Tạo đề thi mới để bắt đầu</p>
              <Button onClick={() => setShowCreateDialog(true)}>
                <Plus className="mr-2 h-4 w-4" />
                Tạo đề thi đầu tiên
              </Button>
            </div>
          ) : (
            <div className="space-y-2">
              {exams?.map((exam) => (
                <div
                  key={exam.id}
                  className={`flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between rounded-xl border p-4 transition-all cursor-pointer group ${
                    selectedExam === exam.id
                      ? "border-primary bg-primary/5 shadow-md ring-2 ring-primary/20"
                      : "hover:bg-muted/50 hover:border-primary/30"
                  }`}
                  onClick={() => setSelectedExam(exam.id)}
                >
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-2">
                      {selectedExam === exam.id && (
                        <CheckCircle2 className="h-4 w-4 text-primary flex-shrink-0" />
                      )}
                      <span className="font-semibold text-lg">{exam.title}</span>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      <Badge variant="outline">{exam.subject || "Chưa phân loại"}</Badge>
                      {typeof exam.grade_level === "number" && (
                        <Badge variant="secondary">Khối {exam.grade_level}</Badge>
                      )}
                      <Badge className="bg-emerald-100 text-emerald-700 dark:bg-emerald-900 dark:text-emerald-300">
                        {(exam.question_count ??
                          exam.questions?.length ??
                          exam.exam_questions?.length ??
                          0)}{" "}
                        câu hỏi
                      </Badge>
                      {exam.created_at && (
                        <Badge variant="outline" className="text-xs">
                          {new Date(exam.created_at).toLocaleDateString("vi-VN")}
                        </Badge>
                      )}
                    </div>
                  </div>
                  <div className="flex flex-wrap items-center gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={(e) => handleViewExam(exam.id, e)}
                      title="Xem đề thi"
                    >
                      <Eye className="mr-2 h-4 w-4" />
                      Xem
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={(e) => handleEditExam(exam.id, e)}
                      title="Sửa đề thi"
                    >
                      <Pencil className="mr-2 h-4 w-4" />
                      Sửa
                    </Button>
                    <Button
                      variant="destructive"
                      size="sm"
                      className="h-8"
                      onClick={(e) => handleDeleteExam(exam.id, e)}
                      title="Xóa đề thi"
                    >
                      <Trash2 className="mr-2 h-4 w-4" />
                      Xóa
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Create Exam Dialog */}
      <CreateExamDialog
        open={showCreateDialog}
        onOpenChange={setShowCreateDialog}
        onSuccess={() => {
          queryClient.invalidateQueries({ queryKey: ["exams"] });
        }}
      />
      <CreateExamDialog
        open={!!editExamId}
        examId={editExamId}
        onOpenChange={(open) => {
          if (!open) setEditExamId(null);
        }}
        onSuccess={() => {
          queryClient.invalidateQueries({ queryKey: ["exams"] });
        }}
      />
      <AIExamGenerateDialog
        open={showAIDialog}
        onOpenChange={setShowAIDialog}
        onSuccess={() => {
          queryClient.invalidateQueries({ queryKey: ["exams"] });
        }}
      />
    </div>
  );
}
