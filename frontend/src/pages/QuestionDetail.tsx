import { useMemo, useState, useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Eye, Pencil, RefreshCw, CheckCircle2 } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { PageHeader } from "@/components/patterns/PageHeader";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { api } from "@/lib/api";
import { Grade, Question, Subject, Topic } from "@/types";
import { QuestionForm } from "@/components/questions/QuestionForm";

declare global {
  interface Window {
    MathJax?: {
      typesetPromise: (elements?: HTMLElement[]) => Promise<void>;
    };
  }
}

export default function QuestionDetail() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { id } = useParams();
  const isNew = id === "new";
  const [viewMode, setViewMode] = useState<"preview" | "edit">(isNew ? "edit" : "preview");

  const { data: subjects } = useQuery<Subject[]>({ queryKey: ["subjects"], queryFn: api.getSubjects });
  const { data: grades } = useQuery<Grade[]>({ queryKey: ["grades"], queryFn: api.getGrades });
  const { data: allTopics } = useQuery<Topic[]>({
    queryKey: ["topics", "all"],
    queryFn: () => api.getTopics(undefined),
  });

  const { data: question, isLoading } = useQuery<Question>({
    queryKey: ["question", id],
    queryFn: () => api.getQuestion(id || ""),
    enabled: !isNew && !!id,
  });

  const selectedTopic = useMemo(() => {
    if (!allTopics || !question) return null;
    return allTopics.find((t) => t.id === question.topic_id) || null;
  }, [allTopics, question]);

  const selectedSubject = useMemo(() => {
    if (!subjects || !selectedTopic) return null;
    return subjects.find((s) => s.id === selectedTopic.subject_id) || null;
  }, [subjects, selectedTopic]);

  const selectedGrade = useMemo(() => {
    if (!grades || !selectedTopic) return null;
    return grades.find((g) => String(g.id) === String(selectedTopic.grade_id)) || null;
  }, [grades, selectedTopic]);

  const topicOptions = useMemo(() => {
    if (!allTopics) return [];
    if (!selectedTopic?.subject_id) return allTopics;
    return allTopics.filter((t) => t.subject_id === selectedTopic.subject_id);
  }, [allTopics, selectedTopic]);

  const selectedGradeLevel = useMemo(() => {
    if (!selectedGrade) return undefined;
    const idNumber = Number(selectedGrade.id);
    if (Number.isFinite(idNumber) && idNumber > 0) {
      return idNumber;
    }
    const nameMatch = selectedGrade.name?.match(/\d+/);
    return nameMatch ? Number(nameMatch[0]) : undefined;
  }, [selectedGrade]);

  const initialValues = question
    ? {
        subject: selectedSubject?.name || "",
        subject_id: selectedSubject?.id,
        topic: selectedTopic?.name || "",
        topic_id: question.topic_id,
        grade_level: selectedGradeLevel ?? question.grade_level ?? question.grade_id,
        grade_id: selectedGradeLevel ?? question.grade_id,
        // Map backend bloom_level to form difficulty field
        difficulty: question.bloom_level?.toUpperCase() || question.difficulty || "REMEMBER",
        question_type:
          question.type === "true_false"
            ? "TRUE_FALSE"
            : question.answers.filter((a) => a.is_correct).length > 1
            ? "MULTI"
            : "ONE",
        content: question.content,
        status: question.status,
        answers: question.answers.map((a) => ({
          content: a.content,
          is_correct: a.is_correct,
          explanation: a.explanation || "",
        })),
        images: question.images,
      }
    : undefined;

  useEffect(() => {
    if (isNew) {
      setViewMode("edit");
    }
  }, [isNew]);

  useEffect(() => {
    if (viewMode !== "preview") return;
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
  }, [viewMode, question]);

  const previewImages = useMemo(() => {
    if (!question?.images) return [];
    if (Array.isArray(question.images)) return question.images;
    if (typeof question.images === "string") {
      try {
        const parsed = JSON.parse(question.images);
        return Array.isArray(parsed) ? parsed : [question.images];
      } catch {
        return [question.images];
      }
    }
    return [];
  }, [question?.images]);

  const formatRichText = (value?: string) => {
    if (!value) return "";
    return value
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/\n/g, "<br/>");
  };

  const questionTypeLabel = useMemo(() => {
    const type = question?.type;
    if (type === "true_false") return "Đúng/Sai";
    if (type === "multi_choice") return "Nhiều đáp án";
    if (type === "single_choice") return "Một đáp án";
    return type || "Không xác định";
  }, [question?.type]);

  const bloomLabel = useMemo(() => {
    const level = question?.bloom_level || "";
    if (!level) return "";
    return level.charAt(0).toUpperCase() + level.slice(1);
  }, [question?.bloom_level]);

  const handleFormSubmit = async (values: any) => {
    // Map frontend question_type to backend type format
    let questionType = "single_choice";
    if (values.question_type === "TRUE_FALSE") {
      questionType = "true_false";
    } else if (values.question_type === "MULTI") {
      questionType = "multi_choice";
    }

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
    try {
      const res = isNew ? await api.createQuestion(body) : await api.updateQuestion(id!, body);
      toast.success(isNew ? "Đã tạo câu hỏi mới" : "Đã cập nhật câu hỏi");
      queryClient.invalidateQueries({ queryKey: ["questions"] });
      queryClient.invalidateQueries({ queryKey: ["question", res.id] });
      navigate(`/questions/${res.id}`);
    } catch (err: any) {
      toast.error(err.message || "Có lỗi xảy ra");
    }
  };

  const breadcrumbs = [
    { label: "Dashboard", href: "/dashboard" },
    { label: "Question Bank", href: "/question-bank" },
    { label: isNew ? "Thêm mới" : "Chi tiết" },
  ];

  return (
    <div className="animate-in slide-in-bottom space-y-6">
      <PageHeader
        title={isNew ? "Thêm câu hỏi mới" : "Chi tiết câu hỏi"}
        description={
          !isNew && question
            ? `ID: ${question.id} • ${selectedSubject?.name || "Chưa có môn học"}`
            : "Tạo câu hỏi trắc nghiệm mới cho ngân hàng"
        }
        breadcrumbs={breadcrumbs}
        actions={
          <div className="flex flex-wrap items-center gap-2">
            {!isNew && question && (
              <div className="flex items-center gap-2">
                <Button
                  size="sm"
                  variant={viewMode === "preview" ? "default" : "outline"}
                  onClick={() => setViewMode("preview")}
                >
                  <Eye className="mr-2 h-4 w-4" />
                  Xem trước
                </Button>
                <Button
                  size="sm"
                  variant={viewMode === "edit" ? "default" : "outline"}
                  onClick={() => setViewMode("edit")}
                >
                  <Pencil className="mr-2 h-4 w-4" />
                  Chỉnh sửa
                </Button>
              </div>
            )}
            <Button variant="outline" size="sm" onClick={() => navigate("/question-bank")}>
              Danh sách
            </Button>
          </div>
        }
      />

      {viewMode === "preview" && !isNew ? (
        <Card className="border-0 shadow-sm">
          {/* <CardHeader className="border-b bg-muted/30">
            <CardTitle className="text-lg">Xem trước câu hỏi</CardTitle>
          </CardHeader> */}
          <CardContent className="p-6 space-y-6">
            {isLoading || !question ? (
              <div className="flex items-center justify-center py-12">
                <RefreshCw className="h-6 w-6 animate-spin text-muted-foreground" />
              </div>
            ) : (
              <div className="space-y-6">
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
                    dangerouslySetInnerHTML={{ __html: formatRichText(question.content) }}
                  />
                  {question.description && (
                    <div className="mt-4 text-sm text-muted-foreground">
                      {question.description}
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
                    {question.answers?.length ? (
                      question.answers.map((answer, index) => {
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
              </div>
            )}
          </CardContent>
        </Card>
      ) : (
        <QuestionForm
          initialValues={initialValues}
          subjects={subjects || []}
          topics={topicOptions}
          onSubmit={handleFormSubmit}
          isLoading={isLoading}
        />
      )}
    </div>
  );
}
