import { useEffect, useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Download, FilePlus, Plus, RefreshCw, Sparkles, Search, FileText, ClipboardList, Clock, FileQuestion, Layers, Wand2, Database, CheckCircle2, AlertCircle, Trash2 } from "lucide-react";
import { toast } from "sonner";
import { useSearchParams } from "react-router-dom";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Badge } from "@/components/ui/badge";
import { Checkbox } from "@/components/ui/checkbox";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { api } from "@/lib/api";
import { Exam, Subject, Grade, AIGenerateExamShortage } from "@/types";

function downloadBlob(blob: Blob, filename: string) {
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  window.URL.revokeObjectURL(url);
}

export default function ExamBuilder() {
  const queryClient = useQueryClient();
  const [searchParams] = useSearchParams();
  const [selectedExamId, setSelectedExamId] = useState<string | null>(null);
  const [newExam, setNewExam] = useState({ title: "", subject: "", subject_id: "", grade_level: 1, duration: 45 });
  const [addQuestionId, setAddQuestionId] = useState("");
  const [autoPickCount, setAutoPickCount] = useState(5);
  const [aiMode, setAiMode] = useState<"description" | "matrix">("description");
  const [aiTitle, setAiTitle] = useState("AI Generated Exam");
  const [aiDesired, setAiDesired] = useState(10);
  const [aiDescription, setAiDescription] = useState("");
  const [aiGenerateMissing, setAiGenerateMissing] = useState(true);
  const [aiMaxNew, setAiMaxNew] = useState(20);
  const [aiMatrix, setAiMatrix] = useState<{ topic: string; difficulty: string; count: number }[]>([
    { topic: "", difficulty: "medium", count: 5 },
  ]);
  const [shortages, setShortages] = useState<AIGenerateExamShortage[]>([]);
  const [ragDatasetId, setRagDatasetId] = useState("");
  const [ragQuery, setRagQuery] = useState("");
  const [ragTopK, setRagTopK] = useState(5);
  const [ragContext, setRagContext] = useState<string | null>(null);

  const ragSearch = useMutation({
    mutationFn: () => api.queryDocumentLibrary(ragDatasetId, { query: ragQuery, top_k: ragTopK }),
    onSuccess: (res) => {
      setRagContext(res.context);
      toast.success("Đã tìm kiếm thành công");
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const { data: subjects } = useQuery<Subject[]>({ queryKey: ["subjects"], queryFn: api.getSubjects });
  const { data: grades } = useQuery<Grade[]>({ queryKey: ["grades"], queryFn: api.getGrades });

  const { data: exams } = useQuery<Exam[]>({
    queryKey: ["exams"],
    queryFn: () => api.getExams({ limit: 50 }),
  });

  const { data: selectedExam } = useQuery<Exam>({
    queryKey: ["exam", selectedExamId],
    queryFn: () => api.getExam(selectedExamId || "", { include_questions: true }),
    enabled: !!selectedExamId,
  });

  const examIdParam = searchParams.get("examId");

  useEffect(() => {
    if (examIdParam) {
      setSelectedExamId(examIdParam);
    }
  }, [examIdParam]);

  useEffect(() => {
    if (!selectedExamId && exams?.length && !examIdParam) setSelectedExamId(exams[0].id);
  }, [exams, selectedExamId, examIdParam]);

  const createExamMutation = useMutation({
    mutationFn: () =>
      api.createExam({
        title: newExam.title,
        subject: newExam.subject || subjects?.find((s) => s.id === newExam.subject_id)?.name || "General",
        subject_id: newExam.subject_id || undefined,
        grade_level: Number(newExam.grade_level),
        grade_id: grades?.find((g) => g.id === Number(newExam.grade_level))?.id,
        duration: newExam.duration,
      }),
    onSuccess: (res) => {
      toast.success("Đã tạo đề thi thành công");
      setSelectedExamId(res.id);
      queryClient.invalidateQueries({ queryKey: ["exams"] });
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const addQuestionMutation = useMutation({
    mutationFn: () =>
      selectedExamId ? api.addQuestionToExam(selectedExamId, { question_id: addQuestionId }) : Promise.resolve(null),
    onSuccess: () => {
      toast.success("Đã thêm câu hỏi vào đề thi");
      setAddQuestionId("");
      queryClient.invalidateQueries({ queryKey: ["exam", selectedExamId] });
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const autoPickMutation = useMutation({
    mutationFn: () =>
      selectedExamId
        ? api.autoPickExam(selectedExamId, { desired_number: autoPickCount, subject: selectedExam?.subject })
        : Promise.resolve(null),
    onSuccess: () => {
      toast.success("Đã tự động chọn câu hỏi");
      queryClient.invalidateQueries({ queryKey: ["exam", selectedExamId] });
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const generateVersionMutation = useMutation({
    mutationFn: () =>
      selectedExamId ? api.generateExamVersions(selectedExamId, { number_of_versions: 3 }) : Promise.resolve(null),
    onSuccess: () => toast.success("Đã sinh phiên bản thành công"),
    onError: (err: Error) => toast.error(err.message),
  });

  const exportExam = async (type: "pdf" | "docx") => {
    if (!selectedExamId) return;
    try {
      const blob = await api.exportExamPdf(selectedExamId, type);
      downloadBlob(blob, `exam-${selectedExamId}.${type}`);
      toast.success(`Đã xuất file ${type.toUpperCase()}`);
    } catch (error) {
      toast.error("Lỗi khi xuất file");
    }
  };

  const aiGenerateMutation = useMutation({
    mutationFn: () =>
      api.aiGenerateExam({
        mode: aiMode,
        title: aiTitle,
        subject: newExam.subject || subjects?.find((s) => s.id === newExam.subject_id)?.name || "General",
        grade_level: Number(newExam.grade_level),
        duration: newExam.duration,
        description: aiDescription,
        desired_number: aiDesired,
        topics: aiMatrix.map((m) => m.topic).filter(Boolean),
        requirements: aiMode === "matrix" ? aiMatrix : undefined,
        generate_if_insufficient: aiGenerateMissing,
        max_new_questions: aiMaxNew,
      }),
    onSuccess: (res) => {
      toast.success("Đã tạo đề thi bằng AI thành công");
      setSelectedExamId(res.exam.id);
      setShortages(res.shortages || []);
      queryClient.invalidateQueries({ queryKey: ["exams"] });
      queryClient.invalidateQueries({ queryKey: ["exam", res.exam.id] });
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const stats = useMemo(() => {
    if (!selectedExam) return null;
    return {
      totalQuestions: selectedExam.questions?.length || 0,
      duration: selectedExam.duration || 0,
      versions: selectedExam.versions?.length || 0,
    };
  }, [selectedExam]);

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <ClipboardList className="h-6 w-6 text-primary" />
            Xây dựng đề thi
          </h1>
          <p className="text-muted-foreground mt-1">
            Tạo đề thi thủ công hoặc tự động với AI, xuất PDF/DOCX
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" onClick={() => exportExam("pdf")} disabled={!selectedExamId}>
            <Download className="mr-2 h-4 w-4" />
            Xuất PDF
          </Button>
          <Button variant="outline" onClick={() => exportExam("docx")} disabled={!selectedExamId}>
            <Download className="mr-2 h-4 w-4" />
            Xuất DOCX
          </Button>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card className="border-0 shadow-sm">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-muted-foreground uppercase tracking-wider">Tổng đề thi</p>
                <p className="text-2xl font-bold mt-1">{exams?.length || 0}</p>
              </div>
              <div className="h-10 w-10 rounded-lg bg-primary/10 flex items-center justify-center">
                <FileText className="h-5 w-5 text-primary" />
              </div>
            </div>
          </CardContent>
        </Card>
        <Card className="border-0 shadow-sm">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-muted-foreground uppercase tracking-wider">Đề đang chọn</p>
                <p className="text-2xl font-bold mt-1 text-emerald-600">{stats?.totalQuestions || 0}</p>
                <p className="text-xs text-muted-foreground">câu hỏi</p>
              </div>
              <div className="h-10 w-10 rounded-lg bg-emerald-500/10 flex items-center justify-center">
                <FileQuestion className="h-5 w-5 text-emerald-600" />
              </div>
            </div>
          </CardContent>
        </Card>
        <Card className="border-0 shadow-sm">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-muted-foreground uppercase tracking-wider">Thời lượng</p>
                <p className="text-2xl font-bold mt-1 text-blue-600">{stats?.duration || 0}</p>
                <p className="text-xs text-muted-foreground">phút</p>
              </div>
              <div className="h-10 w-10 rounded-lg bg-blue-500/10 flex items-center justify-center">
                <Clock className="h-5 w-5 text-blue-600" />
              </div>
            </div>
          </CardContent>
        </Card>
        <Card className="border-0 shadow-sm">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-muted-foreground uppercase tracking-wider">Phiên bản</p>
                <p className="text-2xl font-bold mt-1 text-violet-600">{stats?.versions || 0}</p>
              </div>
              <div className="h-10 w-10 rounded-lg bg-violet-500/10 flex items-center justify-center">
                <Layers className="h-5 w-5 text-violet-600" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Main Content */}
      <div className="grid gap-6 lg:grid-cols-3">
        {/* Exam List */}
        <Card className="lg:col-span-2 border-0 shadow-sm">
          <CardHeader className="border-b bg-muted/30">
            <CardTitle className="flex items-center gap-2 text-lg">
              <FileText className="h-5 w-5 text-primary" />
              Danh sách đề thi
            </CardTitle>
          </CardHeader>
          <CardContent className="p-4">
            {exams?.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-12 text-center">
                <FileText className="h-12 w-12 text-muted-foreground/50 mb-4" />
                <h3 className="font-medium text-lg">Chưa có đề thi nào</h3>
                <p className="text-muted-foreground text-sm mt-1">Tạo đề thi mới để bắt đầu</p>
              </div>
            ) : (
              <div className="space-y-2 max-h-[400px] overflow-y-auto">
                {exams?.map((exam) => (
                  <div
                    key={exam.id}
                    className={`flex items-center justify-between rounded-xl border p-3 transition-all group ${
                      selectedExamId === exam.id
                        ? "border-primary bg-primary/5 shadow-md ring-2 ring-primary/20"
                        : "hover:bg-muted/50 hover:border-primary/30"
                    }`}
                  >
                    <button
                      className="flex-1 text-left"
                      onClick={() => setSelectedExamId(exam.id)}
                    >
                      <div className="flex items-center gap-2">
                        {selectedExamId === exam.id && (
                          <CheckCircle2 className="h-4 w-4 text-primary flex-shrink-0" />
                        )}
                        <span className="font-semibold line-clamp-1">{exam.title}</span>
                      </div>
                      <div className="flex flex-wrap gap-2 mt-2">
                        <Badge variant="outline" className="text-xs">{exam.subject || "Chưa phân loại"}</Badge>
                        {typeof exam.grade_level === "number" && (
                          <Badge variant="secondary" className="text-xs">Khối {exam.grade_level}</Badge>
                        )}
                        <Badge className="text-xs bg-emerald-100 text-emerald-700 dark:bg-emerald-900 dark:text-emerald-300">
                          {exam.question_count ?? exam.questions?.length ?? 0} câu
                        </Badge>
                      </div>
                    </button>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-8 w-8 opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0 ml-2"
                      onClick={() => {
                        setSelectedExamId(exam.id);
                        document.getElementById("exam-detail")?.scrollIntoView({ behavior: "smooth" });
                      }}
                      title="Xem chi tiết"
                    >
                      <FileText className="h-4 w-4 text-primary" />
                    </Button>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        {/* Create New Exam */}
        <Card className="border-0 shadow-sm">
          <CardHeader className="border-b bg-muted/30">
            <CardTitle className="flex items-center gap-2 text-lg">
              <FilePlus className="h-5 w-5 text-emerald-600" />
              Tạo đề mới
            </CardTitle>
          </CardHeader>
          <CardContent className="p-4 space-y-4">
            <div className="space-y-2">
              <Label>Tiêu đề</Label>
              <Input
                value={newExam.title}
                onChange={(e) => setNewExam((p) => ({ ...p, title: e.target.value }))}
                placeholder="Nhập tiêu đề đề thi"
              />
            </div>
            <div className="space-y-2">
              <Label>Môn học</Label>
              <div className="flex gap-2">
                <Select
                  value={newExam.subject_id}
                  onValueChange={(v) =>
                    setNewExam((p) => ({ ...p, subject_id: v, subject: subjects?.find((s) => s.id === v)?.name || "" }))
                  }
                >
                  <SelectTrigger className="flex-1">
                    <SelectValue placeholder="Chọn môn học" />
                  </SelectTrigger>
                  <SelectContent className="bg-popover">
                    {subjects?.map((s) => (
                      <SelectItem value={s.id} key={s.id}>
                        {s.name}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                <Button
                  type="button"
                  variant="outline"
                  size="icon"
                  onClick={() => window.open("/teacher-taxonomy", "_blank")}
                  title="Thêm môn học mới"
                >
                  <Plus className="h-4 w-4" />
                </Button>
              </div>
            </div>
            <div className="space-y-2">
              <Label>Khối</Label>
              <Input
                type="number"
                min={1}
                max={12}
                value={newExam.grade_level}
                onChange={(e) => setNewExam((p) => ({ ...p, grade_level: Number(e.target.value) }))}
              />
            </div>
            <Button
              className="w-full shadow-sm"
              onClick={() => createExamMutation.mutate()}
              disabled={createExamMutation.isPending || !newExam.title}
            >
              <FilePlus className="mr-2 h-4 w-4" />
              {createExamMutation.isPending ? "Đang tạo..." : "Tạo đề thi"}
            </Button>
          </CardContent>
        </Card>
      </div>

      {/* AI Generation Section */}
      <Card className="border-0 shadow-sm overflow-hidden">
        <CardHeader className="border-b bg-gradient-to-r from-violet-500/10 to-primary/10">
          <CardTitle className="flex items-center gap-2 text-lg">
            <div className="p-2 rounded-lg bg-violet-500/20">
              <Sparkles className="h-5 w-5 text-violet-600" />
            </div>
            Tạo đề thi bằng AI
            <Badge variant="secondary" className="ml-2 bg-violet-100 text-violet-700 dark:bg-violet-900 dark:text-violet-300">
              AI
            </Badge>
          </CardTitle>
        </CardHeader>
        <CardContent className="p-6 space-y-6">
          <Tabs value={aiMode} onValueChange={(v) => setAiMode(v as "description" | "matrix")}>
            <TabsList className="grid w-full grid-cols-2 mb-4">
              <TabsTrigger value="description" className="gap-2">
                <Wand2 className="h-4 w-4" />
                Mô tả tự nhiên
              </TabsTrigger>
              <TabsTrigger value="matrix" className="gap-2">
                <Database className="h-4 w-4" />
                Ma trận chi tiết
              </TabsTrigger>
            </TabsList>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
              <div className="space-y-2">
                <Label>Tiêu đề đề thi</Label>
                <Input value={aiTitle} onChange={(e) => setAiTitle(e.target.value)} placeholder="Tiêu đề đề thi AI" />
              </div>
              <div className="space-y-2">
                <Label>Số câu mong muốn</Label>
                <Input type="number" min={1} value={aiDesired} onChange={(e) => setAiDesired(Number(e.target.value) || 1)} />
              </div>
              <div className="space-y-2">
                <Label>Tối đa câu sinh mới</Label>
                <Input type="number" min={0} value={aiMaxNew} onChange={(e) => setAiMaxNew(Number(e.target.value) || 0)} />
              </div>
            </div>

            <div className="flex items-center gap-2 p-3 rounded-lg bg-muted/50 mb-4">
              <Checkbox
                id="aiGenerateMissing"
                checked={aiGenerateMissing}
                onCheckedChange={(checked) => setAiGenerateMissing(checked as boolean)}
              />
              <Label htmlFor="aiGenerateMissing" className="cursor-pointer text-sm">
                Tự động sinh thêm câu hỏi nếu ngân hàng không đủ
              </Label>
            </div>

            <TabsContent value="description" className="mt-0">
              <div className="space-y-2">
                <Label>Mô tả đề thi (AI sẽ phân tích và tạo đề phù hợp)</Label>
                <Textarea
                  rows={4}
                  value={aiDescription}
                  onChange={(e) => setAiDescription(e.target.value)}
                  placeholder="Ví dụ: Đề kiểm tra chương 3 Vật lý 10, gồm câu trắc nghiệm độ khó vừa/khó, chủ đề dao động điều hòa, cần có 30% câu dễ, 50% câu trung bình, 20% câu khó..."
                  className="resize-none"
                />
              </div>
            </TabsContent>

            <TabsContent value="matrix" className="mt-0 space-y-4">
              <div className="flex items-center justify-between">
                <Label className="text-base font-medium">Ma trận yêu cầu chi tiết</Label>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setAiMatrix((prev) => [...prev, { topic: "", difficulty: "medium", count: 5 }])}
                >
                  <Plus className="mr-2 h-4 w-4" />
                  Thêm dòng
                </Button>
              </div>
              <div className="space-y-2 max-h-[300px] overflow-y-auto">
                {aiMatrix.map((row, idx) => (
                  <div key={idx} className="grid grid-cols-1 md:grid-cols-4 gap-2 items-center p-3 rounded-lg bg-muted/30 border">
                    <Input
                      placeholder="Chủ đề / Topic"
                      value={row.topic}
                      onChange={(e) =>
                        setAiMatrix((prev) => prev.map((r, i) => (i === idx ? { ...r, topic: e.target.value } : r)))
                      }
                    />
                    <Select
                      value={row.difficulty}
                      onValueChange={(v) => setAiMatrix((prev) => prev.map((r, i) => (i === idx ? { ...r, difficulty: v } : r)))}
                    >
                      <SelectTrigger>
                        <SelectValue placeholder="Độ khó" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="easy">Dễ (Remember)</SelectItem>
                        <SelectItem value="medium">Trung bình (Understand/Apply)</SelectItem>
                        <SelectItem value="hard">Khó (Analyze/Evaluate/Create)</SelectItem>
                      </SelectContent>
                    </Select>
                    <Input
                      type="number"
                      min={1}
                      placeholder="Số câu"
                      value={row.count}
                      onChange={(e) =>
                        setAiMatrix((prev) => prev.map((r, i) => (i === idx ? { ...r, count: Number(e.target.value) || 1 } : r)))
                      }
                    />
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={() => setAiMatrix((prev) => prev.filter((_, i) => i !== idx))}
                      disabled={aiMatrix.length === 1}
                      className="text-destructive hover:text-destructive hover:bg-destructive/10"
                    >
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                ))}
              </div>
            </TabsContent>
          </Tabs>

          <Button
            onClick={() => aiGenerateMutation.mutate()}
            disabled={aiGenerateMutation.isPending}
            className="shadow-lg shadow-violet-500/25"
          >
            <Sparkles className="mr-2 h-4 w-4" />
            {aiGenerateMutation.isPending ? "Đang tạo đề..." : "Tạo đề bằng AI"}
          </Button>

          {shortages.length > 0 && (
            <div className="space-y-3 pt-4 border-t">
              <Label className="text-base font-medium flex items-center gap-2">
                <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                Kết quả sinh đề
              </Label>
              <div className="space-y-2">
                {shortages.map((s, idx) => (
                  <div key={idx} className="rounded-xl border bg-muted/30 p-4">
                    <div className="flex flex-wrap items-center gap-3">
                      <Badge variant="outline">{s.topic || "Chung"}</Badge>
                      <Badge variant="secondary">{s.difficulty || "mixed"}</Badge>
                      <span className="text-sm">Yêu cầu: <strong>{s.requested}</strong></span>
                      <span className="text-sm text-emerald-600">Đã chọn: <strong>{s.selected}</strong></span>
                      <span className="text-sm text-blue-600">Sinh mới: <strong>{s.generated}</strong></span>
                      {s.missing > 0 && (
                        <span className="text-sm text-destructive flex items-center gap-1">
                          <AlertCircle className="h-3 w-3" />
                          Thiếu: <strong>{s.missing}</strong>
                        </span>
                      )}
                    </div>
                    {s.reason && <p className="mt-2 text-sm text-muted-foreground">{s.reason}</p>}
                  </div>
                ))}
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* RAG Search Section */}
      <Card className="border-0 shadow-sm">
        <CardHeader className="border-b bg-muted/30">
          <CardTitle className="flex items-center gap-2 text-lg">
            <div className="p-2 rounded-lg bg-cyan-500/10">
              <Search className="h-5 w-5 text-cyan-600" />
            </div>
            RAG Search - Tìm kiếm tài liệu tham khảo
          </CardTitle>
        </CardHeader>
        <CardContent className="p-6 space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="space-y-2">
              <Label>Library ID</Label>
              <Input value={ragDatasetId} onChange={(e) => setRagDatasetId(e.target.value)} placeholder="ID thư viện tài liệu" />
            </div>
            <div className="md:col-span-2 space-y-2">
              <Label>Từ khóa / Nội dung tìm kiếm</Label>
              <Input
                value={ragQuery}
                onChange={(e) => setRagQuery(e.target.value)}
                placeholder="Nhập nội dung cần tìm trong tài liệu..."
              />
            </div>
            <div className="space-y-2">
              <Label>Top K kết quả</Label>
              <div className="flex gap-2">
                <Input type="number" min={1} max={20} value={ragTopK} onChange={(e) => setRagTopK(Number(e.target.value) || 5)} />
                <Button
                  onClick={() => ragSearch.mutate()}
                  disabled={!ragDatasetId || !ragQuery.trim() || ragSearch.isPending}
                  className="flex-shrink-0"
                >
                  <Search className="mr-2 h-4 w-4" />
                  Tìm
                </Button>
              </div>
            </div>
          </div>

          {!ragContext ? (
            <div className="flex flex-col items-center justify-center py-8 text-center border-2 border-dashed rounded-xl">
              <Database className="h-10 w-10 text-muted-foreground/50 mb-3" />
              <p className="text-muted-foreground text-sm">Chưa có kết quả tìm kiếm</p>
              <p className="text-xs text-muted-foreground mt-1">Nhập library ID và từ khóa để bắt đầu</p>
            </div>
          ) : (
            <div className="space-y-3 max-h-[400px] overflow-y-auto">
              <div className="rounded-xl border bg-muted/30 p-4">
                <p className="whitespace-pre-line text-sm text-foreground">{ragContext}</p>
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Selected Exam Detail */}
      {selectedExam && (
        <div id="exam-detail" className="grid gap-6 lg:grid-cols-3">
          <Card className="lg:col-span-2 border-0 shadow-sm">
            <CardHeader className="border-b bg-muted/30 flex flex-row items-center justify-between">
              <div>
                <CardTitle className="flex items-center gap-2 text-lg">
                  <FileText className="h-5 w-5 text-primary" />
                  {selectedExam.title}
                </CardTitle>
                <p className="text-sm text-muted-foreground mt-1">
                  {selectedExam.subject} • Khối {selectedExam.grade_level} • {selectedExam.questions?.length || 0} câu
                </p>
              </div>
              <div className="flex gap-2">
                <Button variant="outline" size="sm" onClick={() => exportExam("pdf")}>
                  <Download className="mr-2 h-4 w-4" />
                  PDF
                </Button>
                <Button variant="outline" size="sm" onClick={() => exportExam("docx")}>
                  <Download className="mr-2 h-4 w-4" />
                  DOCX
                </Button>
              </div>
            </CardHeader>
            <CardContent className="p-4 space-y-4">
              <div className="flex items-center gap-3">
                <Badge variant="outline" className="gap-1">
                  <Layers className="h-3 w-3" />
                  {selectedExam.versions?.length || 0} phiên bản
                </Badge>
                <Badge variant="outline" className="gap-1">
                  <Clock className="h-3 w-3" />
                  {selectedExam.duration || 0} phút
                </Badge>
              </div>

              {(selectedExam.questions?.length || 0) === 0 ? (
                <div className="flex flex-col items-center justify-center py-12 text-center border-2 border-dashed rounded-xl">
                  <FileQuestion className="h-10 w-10 text-muted-foreground/50 mb-3" />
                  <p className="font-medium">Chưa có câu hỏi trong đề thi</p>
                  <p className="text-sm text-muted-foreground mt-1">Thêm câu hỏi thủ công hoặc sử dụng tính năng tự động</p>
                </div>
              ) : (
                <div className="space-y-3 max-h-[500px] overflow-y-auto">
                  {(selectedExam.questions || []).map((q, idx) => (
                    <div key={q.id} className="rounded-xl border bg-muted/20 p-4 hover:bg-muted/40 transition-colors group">
                      <div className="flex items-start gap-3">
                        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center text-sm font-semibold text-primary">
                          {idx + 1}
                        </div>
                        <div className="flex-1 min-w-0">
                          <p className="text-sm text-foreground line-clamp-2">{q.content}</p>
                          <div className="flex items-center gap-2 mt-2">
                            {q.topic && <Badge variant="outline" className="text-xs">{q.topic}</Badge>}
                            {q.bloom_level && (
                              <Badge variant="secondary" className="text-xs capitalize">{q.bloom_level}</Badge>
                            )}
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>

          <div className="space-y-4">
            {/* Actions Card */}
            <Card className="border-0 shadow-sm">
              <CardHeader className="border-b bg-muted/30">
                <CardTitle className="text-base">Thao tác nhanh</CardTitle>
              </CardHeader>
              <CardContent className="p-4 space-y-4">
                <div className="space-y-2">
                  <Label className="text-sm">Thêm câu hỏi bằng ID</Label>
                  <Input
                    value={addQuestionId}
                    onChange={(e) => setAddQuestionId(e.target.value)}
                    placeholder="Nhập ID câu hỏi"
                  />
                  <Button
                    className="w-full"
                    onClick={() => addQuestionMutation.mutate()}
                    disabled={!addQuestionId || addQuestionMutation.isPending}
                    size="sm"
                  >
                    <Plus className="mr-2 h-4 w-4" />
                    Thêm câu hỏi
                  </Button>
                </div>

                <div className="pt-4 border-t space-y-2">
                  <Label className="text-sm">Tự động chọn từ ngân hàng</Label>
                  <Input
                    type="number"
                    min={1}
                    value={autoPickCount}
                    onChange={(e) => setAutoPickCount(Number(e.target.value))}
                    placeholder="Số câu"
                  />
                  <Button
                    className="w-full"
                    variant="secondary"
                    onClick={() => autoPickMutation.mutate()}
                    disabled={autoPickMutation.isPending}
                    size="sm"
                  >
                    <RefreshCw className="mr-2 h-4 w-4" />
                    Chọn ngẫu nhiên
                  </Button>
                </div>

                <div className="pt-4 border-t">
                  <Button
                    className="w-full"
                    variant="outline"
                    onClick={() => generateVersionMutation.mutate()}
                    disabled={generateVersionMutation.isPending}
                    size="sm"
                  >
                    <Layers className="mr-2 h-4 w-4" />
                    Sinh phiên bản mới
                  </Button>
                </div>
              </CardContent>
            </Card>

            {/* Summary Card */}
            {stats && (
              <Card className="border-0 shadow-sm bg-gradient-to-br from-primary/5 to-violet-500/5">
                <CardHeader className="pb-2">
                  <CardTitle className="text-base">Tóm tắt đề thi</CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                  <div className="flex justify-between items-center p-3 rounded-lg bg-background/50">
                    <span className="text-sm text-muted-foreground">Số câu hỏi</span>
                    <span className="font-bold text-lg text-primary">{stats.totalQuestions}</span>
                  </div>
                  <div className="flex justify-between items-center p-3 rounded-lg bg-background/50">
                    <span className="text-sm text-muted-foreground">Thời lượng</span>
                    <span className="font-bold text-lg text-blue-600">{stats.duration} phút</span>
                  </div>
                  <div className="flex justify-between items-center p-3 rounded-lg bg-background/50">
                    <span className="text-sm text-muted-foreground">Phiên bản</span>
                    <span className="font-bold text-lg text-violet-600">{stats.versions}</span>
                  </div>
                </CardContent>
              </Card>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
