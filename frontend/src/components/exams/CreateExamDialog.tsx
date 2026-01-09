import { useEffect, useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Checkbox } from "@/components/ui/checkbox";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { ScrollArea } from "@/components/ui/scroll-area";
import { ArrowUp, ArrowDown, Save, X } from "lucide-react";
import { api } from "@/lib/api";
import { Exam, ExamQuestion, Grade, Question, Subject, Topic } from "@/types";
import { toast } from "sonner";

interface CreateExamDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSuccess?: () => void;
  examId?: string | null;
}

interface SelectedQuestion {
  question_id: string;
  display_order: number;
  points: number;
  question: Question;
}

type QuestionRow = Question & { topicLabel?: string };

export function CreateExamDialog({ open, onOpenChange, onSuccess, examId }: CreateExamDialogProps) {
  const queryClient = useQueryClient();
  const isEdit = Boolean(examId);
  const [title, setTitle] = useState("");
  const [gradeId, setGradeId] = useState<string>("");
  const [subjectId, setSubjectId] = useState<string>("");
  const [description, setDescription] = useState("");
  const [selectedQuestionIds, setSelectedQuestionIds] = useState<Set<string>>(new Set());
  const [selectedQuestions, setSelectedQuestions] = useState<SelectedQuestion[]>([]);
  const [searchKeyword, setSearchKeyword] = useState("");
  const [hasLoadedExam, setHasLoadedExam] = useState(false);
  const [isHydrating, setIsHydrating] = useState(false);

  const { data: subjects } = useQuery<Subject[]>({
    queryKey: ["subjects"],
    queryFn: api.getSubjects,
  });

  const { data: grades } = useQuery<Grade[]>({
    queryKey: ["grades"],
    queryFn: api.getGrades,
  });

  const { data: topics } = useQuery<Topic[]>({
    queryKey: ["topics", subjectId, gradeId],
    queryFn: () => api.getTopics(subjectId || undefined),
    enabled: !!subjectId,
  });

  const examQuery = useQuery<Exam>({
    queryKey: ["exam", examId],
    queryFn: () => api.getExam(examId || "", { include_questions: true }),
    enabled: !!examId && open,
  });

  const { data: questions, isLoading: loadingQuestions } = useQuery<Question[]>({
    queryKey: ["questions", { search: searchKeyword, subject_id: subjectId, grade_id: gradeId }],
    queryFn: () => api.getQuestions({
      search: searchKeyword || undefined,
      subject_id: subjectId || undefined,
      grade_id: gradeId || undefined,
      limit: 100,
    }),
    enabled: !!subjectId && !!gradeId,
    staleTime: 0,
  });

  const questionRows = useMemo<QuestionRow[]>(() => {
    if (!questions) return [];
    const topicMap = new Map((topics || []).map((topic) => [topic.id, topic.name]));
    return questions.map((question) => ({
      ...question,
      topicLabel: topicMap.get(question.topic_id),
    }));
  }, [questions, topics]);

  const selectedGrade = useMemo(() => {
    if (!grades || !gradeId) return undefined;
    return grades.find((grade) => String(grade.id) === String(gradeId));
  }, [grades, gradeId]);

  const resetForm = () => {
    setTitle("");
    setGradeId("");
    setSubjectId("");
    setDescription("");
    setSelectedQuestionIds(new Set());
    setSelectedQuestions([]);
    setSearchKeyword("");
    setHasLoadedExam(false);
    setIsHydrating(false);
  };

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

  useEffect(() => {
    if (!open) {
      resetForm();
    }
  }, [open]);

  useEffect(() => {
    if (examId) {
      setHasLoadedExam(false);
      setSelectedQuestionIds(new Set());
      setSelectedQuestions([]);
    }
  }, [examId]);


  useEffect(() => {
    if (!open || !isEdit || !examQuery.data || hasLoadedExam) return;
    let active = true;

    const loadExam = async () => {
      setIsHydrating(true);
      try {
        const exam = examQuery.data;
        setTitle(exam.title || "");
        setGradeId(exam.grade_id ? String(exam.grade_id) : "");
        setSubjectId(exam.subject_id ? String(exam.subject_id) : "");
        setDescription(exam.description || "");

        const questionMap = new Map<string, Question>();
        if (exam.questions?.length) {
          exam.questions.forEach((question) => questionMap.set(question.id, question));
        }

        let refs: Pick<ExamQuestion, "question_id" | "display_order" | "points">[] = [];
        if (exam.exam_questions?.length) {
          refs = exam.exam_questions.map((item) => ({
            question_id: item.question_id,
            display_order: item.display_order,
            points: item.points ?? 1,
          }));
        } else if (exam.questions?.length) {
          refs = exam.questions.map((question, index) => ({
            question_id: question.id,
            display_order: index + 1,
            points: 1,
          }));
        }

        refs = refs
          .sort((a, b) => a.display_order - b.display_order)
          .map((ref, index) => ({ ...ref, display_order: index + 1 }));

        if (refs.length) {
          const missingRefs = refs.filter((ref) => !questionMap.has(ref.question_id));
          if (missingRefs.length) {
            const fetched = await Promise.all(
              missingRefs.map((ref) => api.getQuestion(ref.question_id).catch(() => null)),
            );
            if (!active) return;
            missingRefs.forEach((ref, idx) => {
              const question = fetched[idx];
              if (question) {
                questionMap.set(ref.question_id, question);
              }
            });
          }
        }

        if (!active) return;
        const selected = refs.map((ref) => ({
          question_id: ref.question_id,
          display_order: ref.display_order,
          points: ref.points ?? 1,
          question: questionMap.get(ref.question_id) ?? buildPlaceholderQuestion(ref.question_id),
        }));

        setSelectedQuestions(selected);
        setSelectedQuestionIds(new Set(selected.map((sq) => sq.question_id)));
        setHasLoadedExam(true);
      } finally {
        if (active) setIsHydrating(false);
      }
    };

    void loadExam();

    return () => {
      active = false;
    };
  }, [open, isEdit, examQuery.data, hasLoadedExam]);

  const saveExamMutation = useMutation({
    mutationFn: () => {
      const matchedGrade = grades?.find((grade) => String(grade.id) === gradeId);
      const parsedGradeLevel = matchedGrade?.name?.match(/\d+/)?.[0];
      const payload = {
        title,
        subject_id: subjectId,
        grade_id: gradeId || undefined,
        grade_level: parsedGradeLevel ? Number(parsedGradeLevel) : undefined,
        description: description || undefined,
        questions: selectedQuestions.map((sq) => ({
          question_id: sq.question_id,
          display_order: sq.display_order,
          points: sq.points,
        })),
      };

      if (isEdit) {
        return api.updateExam(examId || "", payload);
      }

      return api.createExam(payload);
    },
    onSuccess: () => {
      toast.success(isEdit ? "Đã cập nhật đề thi" : "Đã tạo đề thi thành công");
      queryClient.invalidateQueries({ queryKey: ["exams"] });
      if (examId) {
        queryClient.invalidateQueries({ queryKey: ["exam", examId] });
      }
      handleClose();
      onSuccess?.();
    },
    onError: (err: Error) => {
      toast.error(err.message || (isEdit ? "Lỗi khi cập nhật đề thi" : "Lỗi khi tạo đề thi"));
    },
  });

  const handleClose = () => {
    resetForm();
    onOpenChange(false);
  };

  const handleDialogOpenChange = (nextOpen: boolean) => {
    if (!nextOpen) {
      resetForm();
    }
    onOpenChange(nextOpen);
  };

  const handleQuestionToggle = (question: Question, checked: boolean) => {
    if (checked) {
      const newSelectedQuestions = [
        ...selectedQuestions,
        {
          question_id: question.id,
          display_order: selectedQuestions.length + 1,
          points: 1.0,
          question,
        },
      ];
      setSelectedQuestions(newSelectedQuestions);
      setSelectedQuestionIds(new Set([...selectedQuestionIds, question.id]));
    } else {
      const newSelectedQuestions = selectedQuestions.filter((sq) => sq.question_id !== question.id);
      // Reorder display_order
      const reorderedQuestions = newSelectedQuestions.map((sq, index) => ({
        ...sq,
        display_order: index + 1,
      }));
      setSelectedQuestions(reorderedQuestions);
      const newSet = new Set(selectedQuestionIds);
      newSet.delete(question.id);
      setSelectedQuestionIds(newSet);
    }
  };

  const moveQuestion = (index: number, direction: "up" | "down") => {
    if (direction === "up" && index === 0) return;
    if (direction === "down" && index === selectedQuestions.length - 1) return;

    const newQuestions = [...selectedQuestions];
    const targetIndex = direction === "up" ? index - 1 : index + 1;
    [newQuestions[index], newQuestions[targetIndex]] = [newQuestions[targetIndex], newQuestions[index]];

    // Update display_order
    const reorderedQuestions = newQuestions.map((sq, idx) => ({
      ...sq,
      display_order: idx + 1,
    }));

    setSelectedQuestions(reorderedQuestions);
  };

  const handleSave = () => {
    if (!title.trim()) {
      toast.error("Vui lòng nhập tiêu đề đề thi");
      return;
    }
    if (!gradeId) {
      toast.error("Vui lòng chọn khối lớp");
      return;
    }
    if (!subjectId) {
      toast.error("Vui lòng chọn môn học");
      return;
    }
    if (selectedQuestions.length === 0) {
      toast.error("Vui lòng chọn ít nhất một câu hỏi");
      return;
    }
    if (isEdit && !examId) {
      toast.error("Không tìm thấy đề thi để cập nhật");
      return;
    }
    saveExamMutation.mutate();
  };

  return (
    <Dialog open={open} onOpenChange={handleDialogOpenChange}>
      <DialogContent className="max-w-7xl max-h-[90vh] flex flex-col overflow-hidden">
        <DialogHeader>
          <DialogTitle className="text-2xl">{isEdit ? "Chỉnh sửa đề thi" : "Tạo đề thi mới"}</DialogTitle>
        </DialogHeader>

        <div className="flex-1 min-h-0 overflow-y-auto flex flex-col gap-4 pr-1">
          {/* Top section: Exam information */}
          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Thông tin đề thi</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="title">Tiêu đề đề thi *</Label>
                <Input
                  id="title"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="Nhập tiêu đề đề thi"
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="grade">Khối lớp *</Label>
                <Select
                  value={gradeId}
                  onValueChange={(value) => {
                    // Only clear if actually changing grade
                    if (value !== gradeId) {
                      setGradeId(value);
                      setSubjectId("");
                      setSearchKeyword("");
                      // Only clear selected questions if not in edit mode with loaded exam
                      if (!isEdit || !hasLoadedExam) {
                        setSelectedQuestionIds(new Set());
                        setSelectedQuestions([]);
                      }
                    }
                  }}
                >
                  <SelectTrigger id="grade">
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
              <div className="space-y-2">
                <Label htmlFor="subject">Môn học *</Label>
                <Select
                  value={subjectId}
                  onValueChange={(value) => {
                    // Only clear if actually changing subject
                    if (value !== subjectId) {
                      setSubjectId(value);
                      setSearchKeyword("");
                      // Only clear selected questions if not in edit mode with loaded exam
                      if (!isEdit || !hasLoadedExam) {
                        setSelectedQuestionIds(new Set());
                        setSelectedQuestions([]);
                      }
                    }
                  }}
                  disabled={!gradeId}
                >
                  <SelectTrigger id="subject">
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
                <Label htmlFor="description">Mô tả</Label>
                <Textarea
                  id="description"
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Nhập mô tả đề thi (tùy chọn)"
                  rows={3}
                />
              </div>
            </CardContent>
          </Card>

          {/* Bottom section: Split view */}
          <div className="flex-1 grid grid-cols-2 gap-4 min-h-0">
            {/* Left: Question bank */}
            <Card className="flex flex-col h-full">
              <CardHeader className="border-b flex-shrink-0">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-base">Ngân hàng câu hỏi</CardTitle>
                  <div className="flex items-center gap-2">
                    <Badge variant="secondary">{questionRows.length} câu hỏi</Badge>
                    <Badge variant="outline">{selectedQuestions.length} đã chọn</Badge>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="flex-1 flex flex-col p-0 overflow-hidden">
                <div className="p-4 border-b flex-shrink-0">
                  <Input
                    placeholder="Tìm kiếm câu hỏi..."
                    value={searchKeyword}
                    onChange={(e) => setSearchKeyword(e.target.value)}
                  />
                </div>
                <div className="flex-1 overflow-y-auto">
                  <div className="p-4 space-y-2">
                    {loadingQuestions ? (
                      <div className="text-center py-8 text-muted-foreground">Đang tải...</div>
                    ) : !gradeId ? (
                      <div className="text-center py-8 text-muted-foreground">Vui lòng chọn khối lớp để xem câu hỏi</div>
                    ) : !subjectId ? (
                      <div className="text-center py-8 text-muted-foreground">Vui lòng chọn môn học để xem câu hỏi</div>
                    ) : !questionRows || questionRows.length === 0 ? (
                      <div className="text-center py-8 text-muted-foreground">Không có câu hỏi nào</div>
                    ) : (
                      questionRows.map((question) => {
                        const isSelected = selectedQuestionIds.has(question.id);
                        return (
                          <div
                            key={question.id}
                            className={`group relative rounded-xl border-2 transition-all duration-200 ${
                              isSelected
                                ? "border-primary bg-primary/5 shadow-md"
                                : "border-border hover:border-primary/50 hover:shadow-sm"
                            }`}
                          >
                            <div className="flex items-start gap-4 p-4">
                              <Checkbox
                                checked={isSelected}
                                onCheckedChange={(checked) => handleQuestionToggle(question, checked as boolean)}
                                className="mt-1.5 flex-shrink-0"
                              />
                              <div className="flex-1 min-w-0 space-y-3">
                                {/* Question content */}
                                <div className="space-y-2">
                                  <p className="text-sm font-semibold leading-relaxed text-foreground">
                                    {question.content}
                                  </p>

                                  {/* Badges - moved up */}
                                  <div className="flex gap-1.5 flex-wrap">
                                    {question.topicLabel && (
                                      <Badge variant="outline" className="text-xs font-normal">
                                        📚 {question.topicLabel}
                                      </Badge>
                                    )}
                                    {question.bloom_level && (
                                      <Badge variant="secondary" className="text-xs font-normal capitalize">
                                        {question.bloom_level}
                                      </Badge>
                                    )}
                                    {question.type && (
                                      <Badge variant="outline" className="text-xs font-normal">
                                        {question.type === 'single_choice' ? '1️⃣ Một đáp án' :
                                         question.type === 'multi_choice' ? '☑️ Nhiều đáp án' :
                                         '✓✗ Đúng/Sai'}
                                      </Badge>
                                    )}
                                  </div>
                                </div>

                                {/* Display answers */}
                                {question.answers && question.answers.length > 0 && (
                                  <div className="space-y-1.5">
                                    {question.answers.map((answer, answerIdx) => (
                                      <div
                                        key={answer.id || answerIdx}
                                        className={`flex items-start gap-2.5 rounded-lg px-3 py-2 text-sm transition-colors ${
                                          answer.is_correct
                                            ? 'bg-green-50 dark:bg-green-950/30 border border-green-200 dark:border-green-800'
                                            : 'bg-muted/50 border border-transparent'
                                        }`}
                                      >
                                        <span className={`flex-shrink-0 mt-0.5 font-semibold ${
                                          answer.is_correct
                                            ? 'text-green-600 dark:text-green-400'
                                            : 'text-muted-foreground'
                                        }`}>
                                          {String.fromCharCode(65 + answerIdx)}.
                                        </span>
                                        <span className={`flex-1 ${
                                          answer.is_correct
                                            ? 'text-green-900 dark:text-green-100 font-medium'
                                            : 'text-foreground/80'
                                        }`}>
                                          {answer.content}
                                        </span>
                                        {answer.is_correct && (
                                          <span className="flex-shrink-0 text-green-600 dark:text-green-400 text-lg">
                                            ✓
                                          </span>
                                        )}
                                      </div>
                                    ))}
                                  </div>
                                )}
                              </div>
                            </div>
                          </div>
                        );
                      })
                    )}
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Right: Selected questions */}
            <Card className="flex flex-col h-full">
              <CardHeader className="border-b flex-shrink-0">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-base">Đề thi</CardTitle>
                  <Badge variant="secondary">{selectedQuestions.length} câu hỏi đã chọn</Badge>
                </div>
              </CardHeader>
              <CardContent className="flex-1 flex flex-col p-0 overflow-hidden">
                <div className="flex-1 overflow-y-auto">
                  <div className="p-4 space-y-2">
                    {selectedQuestions.length === 0 ? (
                      <div className="text-center py-8 text-muted-foreground">Chưa có câu hỏi nào được chọn</div>
                    ) : (
                      selectedQuestions.map((sq, index) => (
                        <div
                          key={sq.question_id}
                          className="group relative rounded-xl border-2 border-primary/30 bg-primary/5 transition-all duration-200 hover:shadow-sm"
                        >
                          <div className="flex items-start gap-3 p-4">
                            {/* Order controls */}
                            <div className="flex flex-col gap-1 flex-shrink-0">
                              <Button
                                variant="ghost"
                                size="icon"
                                className="h-7 w-7"
                                onClick={() => moveQuestion(index, "up")}
                                disabled={index === 0}
                              >
                                <ArrowUp className="h-3 w-3" />
                              </Button>
                              <Button
                                variant="ghost"
                                size="icon"
                                className="h-7 w-7"
                                onClick={() => moveQuestion(index, "down")}
                                disabled={index === selectedQuestions.length - 1}
                              >
                                <ArrowDown className="h-3 w-3" />
                              </Button>
                            </div>

                            {/* Question content */}
                            <div className="flex-1 min-w-0 space-y-3">
                              {/* Question header */}
                              <div className="space-y-2">
                                <div className="flex items-center gap-2">
                                  <Badge className="text-xs font-semibold">
                                    Câu {sq.display_order}
                                  </Badge>
                                  {sq.question.topic && (
                                    <Badge variant="outline" className="text-xs">
                                      📚 {sq.question.topic}
                                    </Badge>
                                  )}
                                  {sq.question.bloom_level && (
                                    <Badge variant="secondary" className="text-xs capitalize">
                                      {sq.question.bloom_level}
                                    </Badge>
                                  )}
                                </div>
                                <p className="text-sm font-semibold leading-relaxed text-foreground">
                                  {sq.question.content}
                                </p>
                              </div>

                              {/* Display answers */}
                              {sq.question.answers && sq.question.answers.length > 0 && (
                                <div className="space-y-1.5">
                                  {sq.question.answers.map((answer, answerIdx) => (
                                    <div
                                      key={answer.id || answerIdx}
                                      className={`flex items-start gap-2.5 rounded-lg px-3 py-2 text-sm transition-colors ${
                                        answer.is_correct
                                          ? 'bg-green-50 dark:bg-green-950/30 border border-green-200 dark:border-green-800'
                                          : 'bg-muted/50 border border-transparent'
                                      }`}
                                    >
                                      <span className={`flex-shrink-0 mt-0.5 font-semibold ${
                                        answer.is_correct
                                          ? 'text-green-600 dark:text-green-400'
                                          : 'text-muted-foreground'
                                      }`}>
                                        {String.fromCharCode(65 + answerIdx)}.
                                      </span>
                                      <span className={`flex-1 ${
                                        answer.is_correct
                                          ? 'text-green-900 dark:text-green-100 font-medium'
                                          : 'text-foreground/80'
                                      }`}>
                                        {answer.content}
                                      </span>
                                      {answer.is_correct && (
                                        <span className="flex-shrink-0 text-green-600 dark:text-green-400 text-lg">
                                          ✓
                                        </span>
                                      )}
                                    </div>
                                  ))}
                                </div>
                              )}
                            </div>

                            {/* Remove button */}
                            <Button
                              variant="ghost"
                              size="icon"
                              className="h-8 w-8 text-destructive hover:text-destructive flex-shrink-0"
                              onClick={() => handleQuestionToggle(sq.question, false)}
                            >
                              <X className="h-4 w-4" />
                            </Button>
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>

        {/* Footer buttons - sticky at bottom */}
        <div className="flex justify-end gap-2 pt-4 border-t flex-shrink-0 bg-background">
            <Button variant="outline" onClick={handleClose} disabled={saveExamMutation.isPending}>
              Hủy
            </Button>
            <Button
              onClick={handleSave}
              disabled={
                saveExamMutation.isPending ||
                (isEdit && (examQuery.isLoading || isHydrating || !hasLoadedExam)) ||
                !title ||
                !gradeId ||
                !subjectId ||
                selectedQuestions.length === 0
              }
            >
              <Save className="mr-2 h-4 w-4" />
              {saveExamMutation.isPending ? "Đang lưu..." : isEdit ? "Lưu thay đổi" : "Lưu đề thi"}
            </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}
