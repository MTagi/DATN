import { useMemo, useState, useEffect } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Search, Trash2, Download, Filter, Plus, Wand2, FileQuestion, BookOpen, Eye, RefreshCw, Pencil, CheckCircle2 } from "lucide-react";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { QuestionExporter } from "@/components/questions/QuestionExporter";
import { AIQuestionGenerator } from "@/components/questions/AIQuestionGenerator";
import { AIQuestionReviewDialog } from "@/components/questions/AIQuestionReviewDialog";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Badge } from "@/components/ui/badge";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { api } from "@/lib/api";
import { AIQuestionReviewPayload, Question, Subject, Grade, Topic } from "@/types";
import { toast } from "@/components/ui/use-toast";
import { useAuth } from "@/hooks/useAuth";
import { QuestionForm } from "@/components/questions/QuestionForm";

declare global {
  interface Window {
    MathJax?: {
      typesetPromise: (elements?: HTMLElement[]) => Promise<void>;
    };
  }
}

type Filters = {
  keywords?: string;
  subject_id?: string;
  topic_id?: string;
  grade_id?: string;
  question_type?: string;
  bloom_level?: string;
};

export default function QuestionBank() {
  const queryClient = useQueryClient();
  const { user } = useAuth();
  const isTeacherOrAdmin = user && (user.role === "admin" || user.role === "teacher");
  const [filters, setFilters] = useState<Filters>({});
  const [appliedFilters, setAppliedFilters] = useState<Filters>({});
  const [showCreateDialog, setShowCreateDialog] = useState(false);
  const [createMode, setCreateMode] = useState<"manual" | "ai">("manual");
  const [showReviewDialog, setShowReviewDialog] = useState(false);
  const [aiReviewPayload, setAiReviewPayload] = useState<AIQuestionReviewPayload | null>(null);
  const [showDetailDialog, setShowDetailDialog] = useState(false);
  const [selectedQuestionId, setSelectedQuestionId] = useState<string | null>(null);
  const [detailMode, setDetailMode] = useState<"preview" | "edit">("preview");
  const [page, setPage] = useState(1);
  const pageSize = 50;

  const { data: subjects } = useQuery<Subject[]>({
    queryKey: ["subjects"],
    queryFn: api.getSubjects,
  });

  const { data: grades } = useQuery<Grade[]>({
    queryKey: ["grades"],
    queryFn: api.getGrades,
  });

  const { data: allTopics } = useQuery<Topic[]>({
    queryKey: ["topics", "all"],
    queryFn: () => api.getTopics(undefined),
  });

  const topics = useMemo(() => {
    if (!filters.subject_id || !allTopics) return allTopics || [];
    return allTopics.filter(t => t.subject_id === filters.subject_id);
  }, [allTopics, filters.subject_id]);

  const { data: rawData, isLoading, isFetching } = useQuery({
    queryKey: ["questions", appliedFilters],
    queryFn: () =>
      api.getQuestions({
        search: appliedFilters.keywords,
        subject_id: appliedFilters.subject_id,
        topic_id: appliedFilters.topic_id,
        grade_id: appliedFilters.grade_id,
        bloom_level: appliedFilters.bloom_level,
        type: appliedFilters.question_type,
      }),
  });

  const data = useMemo(() => {
    if (!rawData || !subjects || !grades || !allTopics) return [];

    return rawData.map((q: any) => {
      const topic = allTopics.find(t => t.id === q.topic_id);
      const subject = subjects.find(s => s.id === topic?.subject_id);
      const grade = grades.find(g => String(g.id) === String(topic?.grade_id));
      const gradeLabel = grade?.name ? grade.name.replace(/^Lớp\\s*/i, "") : "";

      return {
        ...q,
        subject: subject?.name || "",
        topic: topic?.name || "",
        grade_level: gradeLabel,
        difficulty: q.bloom_level,
        source: "manual",
        status: "APPROVED",
      };
    });
  }, [rawData, subjects, allTopics, grades]);

  const totalPages = Math.max(1, Math.ceil(data.length / pageSize));
  const pagedData = useMemo(() => {
    const start = (page - 1) * pageSize;
    return data.slice(start, start + pageSize);
  }, [data, page, pageSize]);

  useEffect(() => {
    setPage(1);
  }, [appliedFilters]);

  useEffect(() => {
    if (page > totalPages) {
      setPage(totalPages);
    }
  }, [page, totalPages]);

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.deleteQuestion(id),
    onSuccess: () => {
      toast({ title: "Đã xóa câu hỏi" });
      queryClient.invalidateQueries({ queryKey: ["questions"] });
    },
    onError: (err: Error) => toast({ title: "Lỗi", description: err.message, variant: "destructive" }),
  });

  const handleSearch = () => setAppliedFilters(filters);

  const createQuestionMutation = useMutation({
    mutationFn: async (values: any) => {
      let questionType = "single_choice";
      if (values.question_type === "TRUE_FALSE") questionType = "true_false";
      else if (values.question_type === "MULTI") questionType = "multi_choice";

      const body = {
        content: values.content,
        subject_id: values.subject_id,
        topic_id: values.topic_id,
        grade_id: Number(values.grade_id || values.grade_level),
        bloom_level: values.difficulty?.toLowerCase() || "remember",
        type: questionType,
        images: values.images || [],
        answers: values.answers,
      };
      return api.createQuestion(body);
    },
    onSuccess: () => {
      toast({ title: "Đã tạo câu hỏi thành công" });
      setShowCreateDialog(false);
      queryClient.invalidateQueries({ queryKey: ["questions"] });
    },
    onError: (err: Error) => toast({ title: "Lỗi tạo câu hỏi", description: err.message, variant: "destructive" }),
  });

  const { data: selectedQuestion, isLoading: isLoadingSelectedQuestion } = useQuery<Question>({
    queryKey: ["question", selectedQuestionId, "bank-detail"],
    queryFn: () => api.getQuestion(selectedQuestionId || ""),
    enabled: !!selectedQuestionId && showDetailDialog,
  });

  const selectedTopic = useMemo(() => {
    if (!allTopics || !selectedQuestion) return null;
    return allTopics.find((t) => t.id === selectedQuestion.topic_id) || null;
  }, [allTopics, selectedQuestion]);

  const selectedSubject = useMemo(() => {
    if (!subjects || !selectedTopic) return null;
    return subjects.find((s) => s.id === selectedTopic.subject_id) || null;
  }, [subjects, selectedTopic]);

  const selectedGrade = useMemo(() => {
    if (!grades || !selectedTopic) return null;
    return grades.find((g) => String(g.id) === String(selectedTopic.grade_id)) || null;
  }, [grades, selectedTopic]);

  const detailTopics = useMemo(() => {
    if (!allTopics || !selectedTopic?.subject_id) return allTopics || [];
    return allTopics.filter((t) => t.subject_id === selectedTopic.subject_id);
  }, [allTopics, selectedTopic]);

  const updateQuestionFromBank = useMutation({
    mutationFn: async (values: any) => {
      if (!selectedQuestionId) throw new Error("Không có câu hỏi được chọn");
      let questionType = "single_choice";
      if (values.question_type === "TRUE_FALSE") questionType = "true_false";
      else if (values.question_type === "MULTI") questionType = "multi_choice";

      const body = {
        content: values.content,
        subject_id: values.subject_id,
        topic_id: values.topic_id,
        grade_id: Number(values.grade_id || values.grade_level),
        bloom_level: values.difficulty?.toLowerCase() || "remember",
        type: questionType,
        images: values.images || [],
        answers: values.answers,
      };
      return api.updateQuestion(selectedQuestionId, body);
    },
    onSuccess: (res) => {
      toast({ title: "Đã cập nhật câu hỏi" });
      setShowDetailDialog(false);
      setSelectedQuestionId(null);
      queryClient.invalidateQueries({ queryKey: ["questions"] });
      queryClient.invalidateQueries({ queryKey: ["question", res.id] });
    },
    onError: (err: Error) => toast({ title: "Lỗi cập nhật câu hỏi", description: err.message, variant: "destructive" }),
  });

  const selectedGradeLevel = useMemo(() => {
    if (!selectedGrade) return undefined;
    const idNumber = Number(selectedGrade.id);
    if (Number.isFinite(idNumber) && idNumber > 0) {
      return idNumber;
    }
    const nameMatch = selectedGrade.name?.match(/\d+/);
    return nameMatch ? Number(nameMatch[0]) : undefined;
  }, [selectedGrade]);

  const detailInitialValues = selectedQuestion ? {
    subject: selectedSubject?.name || "",
    subject_id: selectedSubject?.id,
    topic: selectedTopic?.name || "",
    topic_id: selectedQuestion.topic_id,
    grade_level: selectedGradeLevel ?? selectedQuestion.grade_level ?? selectedQuestion.grade_id,
    grade_id: selectedGradeLevel ?? selectedQuestion.grade_id,
    difficulty: selectedQuestion.bloom_level?.toUpperCase() || selectedQuestion.difficulty || "REMEMBER",
    question_type: selectedQuestion.type === "true_false" ? "TRUE_FALSE" : selectedQuestion.answers.filter((a) => a.is_correct).length > 1 ? "MULTI" : "ONE",
    content: selectedQuestion.content,
    status: selectedQuestion.status,
    answers: selectedQuestion.answers.map((a) => ({ content: a.content, is_correct: a.is_correct })),
    images: selectedQuestion.images || [],
  } : undefined;

  useEffect(() => {
    if (!showDetailDialog || detailMode !== "preview") return;
    const renderMath = () => {
      if (window.MathJax && window.MathJax.typesetPromise) {
        const elementsToRender: HTMLElement[] = [];
        const questionContent = document.getElementById("question-preview-content");
        if (questionContent) {
          elementsToRender.push(questionContent);
        }
        const answerBlocks = Array.from(document.querySelectorAll("[data-answer-preview]")) as HTMLElement[];
        elementsToRender.push(...answerBlocks);
        if (elementsToRender.length > 0) {
          window.MathJax.typesetPromise(elementsToRender).catch(() => undefined);
        }
      } else {
        setTimeout(renderMath, 200);
      }
    };
    setTimeout(renderMath, 50);
  }, [showDetailDialog, detailMode, selectedQuestion]);

  const previewImages = useMemo(() => {
    if (!selectedQuestion?.images) return [];
    if (Array.isArray(selectedQuestion.images)) return selectedQuestion.images;
    if (typeof selectedQuestion.images === "string") {
      try {
        const parsed = JSON.parse(selectedQuestion.images);
        return Array.isArray(parsed) ? parsed : [selectedQuestion.images];
      } catch {
        return [selectedQuestion.images];
      }
    }
    return [];
  }, [selectedQuestion?.images]);

  const formatRichText = (value?: string) => {
    if (!value) return "";
    return value
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/\n/g, "<br/>");
  };

  const questionTypeLabel = useMemo(() => {
    const type = selectedQuestion?.type;
    if (type === "true_false") return "Đúng/Sai";
    if (type === "multi_choice") return "Nhiều đáp án";
    if (type === "single_choice") return "Một đáp án";
    return type || "Không xác định";
  }, [selectedQuestion?.type]);

  const bloomLabel = useMemo(() => {
    const level = selectedQuestion?.bloom_level || "";
    if (!level) return "";
    return level.charAt(0).toUpperCase() + level.slice(1);
  }, [selectedQuestion?.bloom_level]);

  const getBloomColor = (level: string) => {
    const colors: Record<string, string> = {
      remember: "bg-blue-100 text-blue-700 dark:bg-blue-900 dark:text-blue-300",
      understand: "bg-cyan-100 text-cyan-700 dark:bg-cyan-900 dark:text-cyan-300",
      apply: "bg-emerald-100 text-emerald-700 dark:bg-emerald-900 dark:text-emerald-300",
      analyze: "bg-amber-100 text-amber-700 dark:bg-amber-900 dark:text-amber-300",
      evaluate: "bg-orange-100 text-orange-700 dark:bg-orange-900 dark:text-orange-300",
      create: "bg-rose-100 text-rose-700 dark:bg-rose-900 dark:text-rose-300",
    };
    return colors[level?.toLowerCase()] || "bg-gray-100 text-gray-700";
  };

  const getTypeLabel = (type: string) => {
    const labels: Record<string, string> = {
      single_choice: "Một đáp án",
      multi_choice: "Nhiều đáp án",
      true_false: "Đúng/Sai",
    };
    return labels[type] || type;
  };

  return (
    <div className="space-y-6">
      {/* Create Dialog */}
      <Dialog open={showCreateDialog} onOpenChange={setShowCreateDialog}>
        <DialogContent className="max-w-4xl max-h-[90vh] overflow-hidden flex flex-col">
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2">
              <Plus className="h-5 w-5" />
              Thêm câu hỏi mới
            </DialogTitle>
          </DialogHeader>
          <div className="flex-1 overflow-y-auto pt-2">
            <Tabs value={createMode} onValueChange={(v) => setCreateMode(v as "manual" | "ai")}>
              <TabsList className="grid w-full grid-cols-2 mb-4">
                <TabsTrigger value="manual" className="gap-2">
                  <FileQuestion className="h-4 w-4" />
                  Thêm thủ công
                </TabsTrigger>
                <TabsTrigger value="ai" className="gap-2">
                  <Wand2 className="h-4 w-4" />
                  Tạo bằng AI
                </TabsTrigger>
              </TabsList>

              <TabsContent value="manual">
                <QuestionForm
                  subjects={subjects || []}
                  topics={allTopics || []}
                  onSubmit={(values) => createQuestionMutation.mutate(values)}
                  isLoading={createQuestionMutation.isPending}
                />
              </TabsContent>

              <TabsContent value="ai">
                <AIQuestionGenerator
                  subjects={subjects || []}
                  topics={allTopics || []}
                  onReviewReady={(payload) => {
                    setShowCreateDialog(false);
                    setCreateMode("manual");
                    setAiReviewPayload(payload);
                    setShowReviewDialog(true);
                  }}
                />
              </TabsContent>
            </Tabs>
          </div>
        </DialogContent>
      </Dialog>

      {/* AI Review Dialog */}
      <Dialog
        open={showReviewDialog}
        onOpenChange={(open) => {
          setShowReviewDialog(open);
          if (!open) {
            setAiReviewPayload(null);
          }
        }}
      >
        <AIQuestionReviewDialog
          payload={aiReviewPayload}
          onClose={() => {
            setShowReviewDialog(false);
            setAiReviewPayload(null);
          }}
          onSaved={() => {
            setShowReviewDialog(false);
            setAiReviewPayload(null);
            queryClient.invalidateQueries({ queryKey: ["questions"] });
          }}
        />
      </Dialog>

      {/* Detail Dialog */}
      <Dialog
        open={showDetailDialog}
        onOpenChange={(open) => {
          setShowDetailDialog(open);
          if (open) {
            setDetailMode("preview");
          } else {
            setSelectedQuestionId(null);
            setDetailMode("preview");
          }
        }}
      >
        <DialogContent className="max-w-5xl max-h-[90vh] overflow-hidden flex flex-col">
          <DialogHeader>
            <div className="flex items-center justify-between gap-3">
              <DialogTitle className="flex items-center gap-2">
                <Eye className="h-5 w-5" />
                Chi tiết câu hỏi
              </DialogTitle>
              {!isLoadingSelectedQuestion && selectedQuestion && (
                <div className="flex items-center gap-2">
                  <Button
                    size="sm"
                    variant={detailMode === "preview" ? "default" : "outline"}
                    onClick={() => setDetailMode("preview")}
                  >
                    <Eye className="mr-2 h-4 w-4" />
                    Xem trước
                  </Button>
                  <Button
                    size="sm"
                    variant={detailMode === "edit" ? "default" : "outline"}
                    onClick={() => setDetailMode("edit")}
                  >
                    <Pencil className="mr-2 h-4 w-4" />
                    Chỉnh sửa
                  </Button>
                </div>
              )}
            </div>
          </DialogHeader>
          <div className="flex-1 overflow-y-auto pt-2">
            {isLoadingSelectedQuestion || !selectedQuestion ? (
              <div className="flex items-center justify-center py-12">
                <RefreshCw className="h-6 w-6 animate-spin text-muted-foreground" />
              </div>
            ) : (
              detailMode === "preview" ? (
                <Card className="border-0 shadow-sm">
                  {/* <CardHeader className="border-b bg-muted/30">
                    <CardTitle className="text-lg">Xem trước câu hỏi</CardTitle>
                  </CardHeader> */}
                  <CardContent className="p-6 space-y-6">
                    <div className="flex flex-wrap gap-2">
                      {selectedSubject?.name && <Badge variant="outline">{selectedSubject.name}</Badge>}
                      {selectedTopic?.name && <Badge variant="outline">{selectedTopic.name}</Badge>}
                      {selectedGrade?.name && <Badge variant="outline">{selectedGrade.name}</Badge>}
                      {bloomLabel && <Badge variant="secondary">Bloom: {bloomLabel}</Badge>}
                      <Badge variant="secondary">{questionTypeLabel}</Badge>
                    </div>

                    <div className="rounded-xl border bg-background p-6">
                      <div className="text-sm text-muted-foreground mb-3">Nội dung câu hỏi</div>
                      <div
                        id="question-preview-content"
                        className="text-base leading-relaxed"
                        dangerouslySetInnerHTML={{ __html: formatRichText(selectedQuestion.content) }}
                      />
                      {selectedQuestion.description && (
                        <div className="mt-4 text-sm text-muted-foreground">
                          {selectedQuestion.description}
                        </div>
                      )}
                    </div>

                    {previewImages.length > 0 && (
                      <div className="space-y-3">
                        <div className="text-sm font-medium text-muted-foreground">Hình ảnh</div>
                        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                          {previewImages.map((src, idx) => (
                            <div key={`${src}-${idx}`} className="overflow-hidden rounded-lg border bg-muted/20">
                              <img src={src} alt={`Question ${idx + 1}`} className="h-48 w-full object-cover" />
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    <Separator />

                    <div className="space-y-4">
                      <div className="text-sm font-medium text-muted-foreground">Đáp án</div>
                      <div className="space-y-3">
                        {selectedQuestion.answers?.length ? (
                          selectedQuestion.answers.map((answer, index) => {
                            const label = String.fromCharCode(65 + (index % 26));
                            const isCorrect = Boolean(answer.is_correct);
                            return (
                              <div
                                key={answer.id || index}
                                className={`rounded-xl border p-4 ${
                                  isCorrect ? "border-emerald-200 bg-emerald-50" : "bg-card"
                                }`}
                              >
                                <div className="flex items-start gap-3">
                                  <div
                                    className={`h-8 w-8 shrink-0 rounded-full flex items-center justify-center text-sm font-semibold ${
                                      isCorrect ? "bg-emerald-500 text-white" : "bg-muted text-muted-foreground"
                                    }`}
                                  >
                                    {label}
                                  </div>
                                  <div className="flex-1 space-y-2">
                                    <div
                                      data-answer-preview
                                      className="text-sm leading-relaxed"
                                      dangerouslySetInnerHTML={{ __html: formatRichText(answer.content) }}
                                    />
                                    {isCorrect && (
                                      <div className="flex items-center gap-2 text-emerald-700 text-sm">
                                        <CheckCircle2 className="h-4 w-4" />
                                        Đáp án đúng
                                      </div>
                                    )}
                                  </div>
                                </div>
                              </div>
                            );
                          })
                        ) : (
                          <div className="text-sm text-muted-foreground">Chưa có đáp án</div>
                        )}
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ) : (
                <QuestionForm
                  initialValues={detailInitialValues}
                  subjects={subjects || []}
                  topics={detailTopics || []}
                  onSubmit={(values) => updateQuestionFromBank.mutate(values)}
                  isLoading={updateQuestionFromBank.isPending}
                />
              )
            )}
          </div>
        </DialogContent>
      </Dialog>

      {/* Page Header */}
      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <BookOpen className="h-6 w-6 text-primary" />
            Ngân hàng câu hỏi
          </h1>
          <p className="text-muted-foreground mt-1">Quản lý, tìm kiếm và tạo câu hỏi trắc nghiệm</p>
        </div>
        {isTeacherOrAdmin && (
          <div className="flex gap-2">
            <Button onClick={() => setShowCreateDialog(true)} className="shadow-sm">
              <Plus className="mr-2 h-4 w-4" />
              Thêm câu hỏi
            </Button>
          </div>
        )}
      </div>

      {/* Filters */}
      <Card className="border-0 shadow-sm">
        <CardContent className="p-4">
          <div className="flex flex-col gap-4">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
              <Input
                placeholder="Tìm kiếm theo nội dung câu hỏi..."
                value={filters.keywords || ""}
                onChange={(e) => setFilters((f) => ({ ...f, keywords: e.target.value }))}
                className="pl-10"
              />
            </div>

            <div className="flex flex-wrap gap-3">
              <Select
                value={filters.grade_id ?? "all"}
                onValueChange={(v) => setFilters((f) => ({ ...f, grade_id: v === "all" ? undefined : v }))}
              >
                <SelectTrigger className="w-[140px]">
                  <SelectValue placeholder="Khối lớp" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">Tất cả khối</SelectItem>
                  {grades?.map((grade) => {
                    const label = grade.name?.toLowerCase().includes("lớp") ? grade.name : `Lớp ${grade.name}`;
                    return (
                      <SelectItem key={grade.id} value={String(grade.id)}>
                        {label}
                      </SelectItem>
                    );
                  })}
                </SelectContent>
              </Select>

              <Select
                value={filters.subject_id ?? "all"}
                onValueChange={(v) =>
                  setFilters((f) => ({ ...f, subject_id: v === "all" ? undefined : v, topic_id: undefined }))
                }
              >
                <SelectTrigger className="w-[160px]">
                  <SelectValue placeholder="Môn học" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">Tất cả môn</SelectItem>
                  {subjects?.map((subject) => (
                    <SelectItem key={subject.id} value={subject.id}>
                      {subject.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>

              <Select
                value={filters.topic_id ?? "all"}
                onValueChange={(v) => setFilters((f) => ({ ...f, topic_id: v === "all" ? undefined : v }))}
                disabled={!filters.subject_id || filters.subject_id === "all"}
              >
                <SelectTrigger className="w-[160px]">
                  <SelectValue placeholder="Chủ đề" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">Tất cả chủ đề</SelectItem>
                  {topics?.map((topic) => (
                    <SelectItem key={topic.id} value={topic.id}>
                      {topic.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>

              <Select value={filters.question_type ?? "all"} onValueChange={(v) => setFilters((f) => ({ ...f, question_type: v === "all" ? undefined : v }))}>
                <SelectTrigger className="w-[160px]">
                  <SelectValue placeholder="Dạng câu hỏi" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">Tất cả dạng</SelectItem>
                  <SelectItem value="single_choice">Một đáp án</SelectItem>
                  <SelectItem value="multi_choice">Nhiều đáp án</SelectItem>
                  <SelectItem value="true_false">Đúng/Sai</SelectItem>
                </SelectContent>
              </Select>

              <Select value={filters.bloom_level ?? "all"} onValueChange={(v) => setFilters((f) => ({ ...f, bloom_level: v === "all" ? undefined : v }))}>
                <SelectTrigger className="w-[160px]">
                  <SelectValue placeholder="Bloom" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">Tất cả mức</SelectItem>
                  <SelectItem value="remember">Remember</SelectItem>
                  <SelectItem value="understand">Understand</SelectItem>
                  <SelectItem value="apply">Apply</SelectItem>
                  <SelectItem value="analyze">Analyze</SelectItem>
                  <SelectItem value="evaluate">Evaluate</SelectItem>
                  <SelectItem value="create">Create</SelectItem>
                </SelectContent>
              </Select>

              <Button onClick={handleSearch} disabled={isFetching}>
                <Filter className="mr-2 h-4 w-4" />
                {isFetching ? "Đang tìm..." : "Lọc"}
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Tabs */}
      <Tabs defaultValue="list" className="space-y-4">
        <TabsList>
          <TabsTrigger value="list">Danh sách câu hỏi</TabsTrigger>
          <TabsTrigger value="export" className="gap-2">
            <Download className="h-4 w-4" />
            Export
          </TabsTrigger>
        </TabsList>

        <TabsContent value="list">
          <Card className="border-0 shadow-sm overflow-hidden">
            <div className="flex items-center justify-between p-4 border-b bg-muted/30">
              <h2 className="font-semibold">Câu hỏi ({data?.length || 0})</h2>
              {isLoading && <RefreshCw className="h-4 w-4 animate-spin text-muted-foreground" />}
            </div>

            {data?.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-16 text-center">
                <FileQuestion className="h-12 w-12 text-muted-foreground/50 mb-4" />
                <h3 className="font-medium text-lg">Chưa có câu hỏi nào</h3>
                <p className="text-muted-foreground text-sm mt-1">Bắt đầu bằng cách thêm câu hỏi mới</p>
                <Button className="mt-4" onClick={() => setShowCreateDialog(true)}>
                  <Plus className="mr-2 h-4 w-4" />
                  Thêm câu hỏi
                </Button>
              </div>
            ) : (
              <div className="divide-y">
                {pagedData.map((q, index) => (
                  <div key={q.id} className="p-4 hover:bg-muted/30 transition-colors group">
                    <div className="flex items-start gap-4">
                      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center text-sm font-medium text-primary">
                        {index + 1 + (page - 1) * pageSize}
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="font-medium text-foreground line-clamp-2">{q.content}</p>
                        <div className="flex flex-wrap items-center gap-2 mt-2">
                          {q.subject && <Badge variant="outline" className="text-xs">{q.subject}</Badge>}
                          {q.topic && <Badge variant="outline" className="text-xs">{q.topic}</Badge>}
                          {q.grade_level && <Badge variant="outline" className="text-xs">Lớp {q.grade_level}</Badge>}
                          <Badge className={`text-xs ${getBloomColor(q.difficulty)}`}>{q.difficulty}</Badge>
                          <Badge variant="secondary" className="text-xs">{getTypeLabel(q.type)}</Badge>
                        </div>
                      </div>
                      <div className="flex items-center gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                        <Button variant="ghost" size="sm" onClick={() => { setSelectedQuestionId(q.id); setShowDetailDialog(true); }}>
                          <Eye className="h-4 w-4 mr-1" />
                          Chi tiết
                        </Button>
                        {isTeacherOrAdmin && (
                          <Button
                            variant="ghost"
                            size="sm"
                            className="text-destructive hover:text-destructive"
                            onClick={() => deleteMutation.mutate(q.id)}
                          >
                            <Trash2 className="h-4 w-4 mr-1" />
                            Xóa
                          </Button>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </Card>
          {data.length > pageSize && (
            <div className="flex items-center justify-between rounded-xl border bg-card p-4">
              <div className="text-sm text-muted-foreground">
                Trang {page} / {totalPages} (Tổng {data.length} câu hỏi)
              </div>
              <div className="flex gap-2">
                <Button
                  variant="outline"
                  size="sm"
                  disabled={page <= 1}
                  onClick={() => setPage((prev) => prev - 1)}
                >
                  Trước
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  disabled={page >= totalPages}
                  onClick={() => setPage((prev) => prev + 1)}
                >
                  Sau
                </Button>
              </div>
            </div>
          )}
        </TabsContent>

        <TabsContent value="export">
          <Card className="border-0 shadow-sm">
            <CardContent className="p-6">
              <QuestionExporter questionIds={data.map((q) => q.id)} />
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
