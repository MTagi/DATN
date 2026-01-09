import { useState, type ChangeEvent } from "react";
import { useForm } from "react-hook-form";
import { Wand2, Sparkles, Loader2 } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Switch } from "@/components/ui/switch";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { api } from "@/lib/api";
import { AIQuestionReviewPayload, DocumentLibrary, Subject, Topic } from "@/types";
import { toast } from "sonner";

type AIQuestionGeneratorProps = {
  subjects?: Subject[];
  topics?: Topic[];
  onReviewReady?: (payload: AIQuestionReviewPayload) => void;
};

type FormValues = {
  subject: string;
  subject_id?: string;
  topic: string;
  topic_id?: string;
  grade_level: number;
  difficulty: string; // Bloom taxonomy
  number_of_questions: number;
  prompt?: string;
  use_document: boolean;
  document_mode: "upload" | "reference_library";
  library_id?: string;
  document_content?: string;
  learning_outcomes?: string;
};

export function AIQuestionGenerator({
  subjects = [],
  topics = [],
  onReviewReady,
}: AIQuestionGeneratorProps) {
  const [isGenerating, setIsGenerating] = useState(false);
  const [documentFileName, setDocumentFileName] = useState("");
  const [isReadingDocument, setIsReadingDocument] = useState(false);

  const form = useForm<FormValues>({
    defaultValues: {
      subject: "",
      subject_id: "",
      topic: "",
      topic_id: "",
      grade_level: 1,
      difficulty: "remember",
      number_of_questions: 1,
      prompt: "",
      use_document: false,
      document_mode: "upload",
      library_id: "",
      document_content: "",
      learning_outcomes: "",
    },
  });

  const subjectId = form.watch("subject_id");
  const useDocument = form.watch("use_document");
  const documentMode = form.watch("document_mode");
  const filteredTopics = subjectId ? topics.filter((t) => t.subject_id === subjectId) : topics;

  const { data: documentLibraries = [], isLoading: isLoadingLibraries } = useQuery<DocumentLibrary[]>({
    queryKey: ["document-libraries", "ai-question-generator"],
    queryFn: () => api.getDocumentLibraries({ limit: 100 }),
    enabled: useDocument && documentMode === "reference_library",
  });

  const handleDocumentFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) {
      setDocumentFileName("");
      form.setValue("document_content", "");
      return;
    }

    setDocumentFileName(file.name);
    setIsReadingDocument(true);

    const reader = new FileReader();
    reader.onload = () => {
      const content = typeof reader.result === "string" ? reader.result : "";
      form.setValue("document_content", content);
      setIsReadingDocument(false);
    };
    reader.onerror = () => {
      toast.error("Không thể đọc file tài liệu");
      setIsReadingDocument(false);
    };
    reader.readAsText(file);
  };

  const handleGenerate = async (values: FormValues) => {
    if (!values.subject_id || !values.topic_id) {
      toast.error("Vui lòng chọn môn học và chủ đề");
      return;
    }

    if (values.use_document) {
      if (values.document_mode === "upload") {
        if (isReadingDocument) {
          toast.error("File đang được đọc, vui lòng đợi");
          return;
        }
        if (!values.document_content) {
          toast.error("Vui lòng chọn file tài liệu");
          return;
        }
      }

      if (values.document_mode === "reference_library" && !values.library_id) {
        toast.error("Vui lòng chọn bộ tài liệu");
        return;
      }
    }

    setIsGenerating(true);
    try {
      // Build generation parameters matching backend API
      const params = {
        subject_id: values.subject_id,
        topic_id: values.topic_id,
        grade_id: values.grade_level,
        bloom_level: values.difficulty.toLowerCase(), // Convert to lowercase: "REMEMBER" -> "remember"
        type: "single_choice", // Default type
        num_questions: values.number_of_questions,
        context: values.prompt || undefined,
        use_react_agent: true,
        use_document: values.use_document,
        document_mode: values.use_document ? values.document_mode : undefined,
        library_id: values.use_document && values.document_mode === "reference_library" ? values.library_id : undefined,
        document_content: values.use_document && values.document_mode === "upload" ? values.document_content || undefined : undefined,
      };

      const questions = await api.generateQuestions(params);
      if (!questions.length) {
        toast.error("AI không tạo được câu hỏi. Vui lòng thử lại hoặc đổi chế độ.");
        return;
      }

      const reviewPayload: AIQuestionReviewPayload = {
        subject_id: values.subject_id,
        grade_level: values.grade_level,
        questions,
      };
      toast.success(`Đã tạo ${questions.length} câu hỏi thành công`);
      if (onReviewReady) {
        onReviewReady(reviewPayload);
      }
    } catch (error: any) {
      toast.error(error.message || "Không thể tạo câu hỏi. Vui lòng thử lại.");
    } finally {
      setIsGenerating(false);
    }
  };

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center gap-2">
          <Wand2 className="h-5 w-5 text-primary" />
          <CardTitle>Tạo câu hỏi bằng AI</CardTitle>
        </div>
        <CardDescription>
          Chọn thông tin cần thiết và để AI tự động sinh câu hỏi trắc nghiệm
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={form.handleSubmit(handleGenerate)} className="space-y-6">
          {/* Basic Information */}
          <div className="grid gap-4 md:grid-cols-2">
            <div className="space-y-2">
              <Label>Môn học *</Label>
              <Select
                value={form.watch("subject_id") || ""}
                onValueChange={(v) => {
                  form.setValue("subject_id", v);
                  const name = subjects.find((s) => s.id === v)?.name || "";
                  if (name) form.setValue("subject", name);
                }}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Chọn môn học" />
                </SelectTrigger>
                <SelectContent>
                  {subjects.map((s) => (
                    <SelectItem key={s.id} value={s.id}>
                      {s.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <Label>Chủ đề *</Label>
              <Select
                value={form.watch("topic_id") || ""}
                onValueChange={(v) => {
                  form.setValue("topic_id", v);
                  const name = filteredTopics.find((t) => t.id === v)?.name || "";
                  if (name) form.setValue("topic", name);
                }}
                disabled={!subjectId}
              >
                <SelectTrigger>
                  <SelectValue placeholder={subjectId ? "Chọn chủ đề" : "Chọn môn học trước"} />
                </SelectTrigger>
                <SelectContent>
                  {filteredTopics.map((t) => (
                    <SelectItem key={t.id} value={t.id}>
                      {t.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>

          <div className="grid gap-4 md:grid-cols-3">
            <div className="space-y-2">
              <Label>Khối lớp *</Label>
              <Select
                value={String(form.watch("grade_level"))}
                onValueChange={(v) => form.setValue("grade_level", Number(v))}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {Array.from({ length: 12 }, (_, i) => i + 1).map((grade) => (
                    <SelectItem key={grade} value={String(grade)}>
                      Lớp {grade}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <Label>Bloom Taxonomy *</Label>
              <Select
                value={form.watch("difficulty")}
                onValueChange={(v) => form.setValue("difficulty", v)}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="remember">Remember (Nhớ)</SelectItem>
                  <SelectItem value="understand">Understand (Hiểu)</SelectItem>
                  <SelectItem value="apply">Apply (Áp dụng)</SelectItem>
                  <SelectItem value="analyze">Analyze (Phân tích)</SelectItem>
                  <SelectItem value="evaluate">Evaluate (Đánh giá)</SelectItem>
                  <SelectItem value="create">Create (Sáng tạo)</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <Label>Số lượng câu hỏi *</Label>
              <Input
                type="number"
                min={1}
                max={10}
                {...form.register("number_of_questions", { required: true, min: 1, max: 10 })}
              />
            </div>
          </div>

          {/* Custom Prompt */}
          <div className="space-y-2">
            <Label>Mô tả prompt (tùy chọn)</Label>
            <Textarea
              rows={3}
              placeholder="Ví dụ: Tạo câu hỏi về phương trình bậc hai, tập trung vào ứng dụng thực tế..."
              {...form.register("prompt")}
            />
            <p className="text-xs text-muted-foreground">
              Mô tả chi tiết để AI tạo câu hỏi theo ý bạn
            </p>
          </div>

          {/* Reference Documents */}
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <div className="space-y-1">
                <Label>Tài liệu tham khảo</Label>
                <p className="text-xs text-muted-foreground">
                  Bật để AI ưu tiên nội dung từ tài liệu bạn cung cấp
                </p>
              </div>
              <Switch
                checked={useDocument}
                onCheckedChange={(checked) => form.setValue("use_document", checked)}
              />
            </div>

            {useDocument && (
              <div className="space-y-4 rounded-lg border p-4">
                <RadioGroup
                  value={documentMode}
                  onValueChange={(value) =>
                    form.setValue("document_mode", value as FormValues["document_mode"])
                  }
                  className="grid gap-3 md:grid-cols-2"
                >
                  <label
                    htmlFor="document-mode-upload"
                    className="flex items-start gap-2 rounded-md border p-3 text-sm"
                  >
                    <RadioGroupItem id="document-mode-upload" value="upload" />
                    <div>
                      <div className="font-medium">Upfile</div>
                      <div className="text-xs text-muted-foreground">
                        Tải file trực tiếp để AI đọc nội dung.
                      </div>
                    </div>
                  </label>
                  <label
                    htmlFor="document-mode-library"
                    className="flex items-start gap-2 rounded-md border p-3 text-sm"
                  >
                    <RadioGroupItem id="document-mode-library" value="reference_library" />
                    <div>
                      <div className="font-medium">Chọn bộ tài liệu</div>
                      <div className="text-xs text-muted-foreground">
                        Dùng GraphRAG từ thư viện đã xử lý.
                      </div>
                    </div>
                  </label>
                </RadioGroup>

                {documentMode === "upload" && (
                  <div className="space-y-2">
                    <Label htmlFor="document-file">Tải file</Label>
                    <Input
                      id="document-file"
                      type="file"
                      accept=".txt,.md,.csv,.json"
                      onChange={handleDocumentFileChange}
                    />
                    <p className="text-xs text-muted-foreground">
                      Hỗ trợ file văn bản (txt).
                    </p>
                    {documentFileName && (
                      <p className="text-xs text-muted-foreground">Đã chọn: {documentFileName}</p>
                    )}
                  </div>
                )}

                {documentMode === "reference_library" && (
                  <div className="space-y-2">
                    <Label>Bộ tài liệu</Label>
                    <Select
                      value={form.watch("library_id") || ""}
                      onValueChange={(value) => form.setValue("library_id", value)}
                    >
                      <SelectTrigger disabled={isLoadingLibraries}>
                        <SelectValue placeholder={isLoadingLibraries ? "Đang tải..." : "Chọn bộ tài liệu"} />
                      </SelectTrigger>
                      <SelectContent>
                        {documentLibraries.length > 0 ? (
                          documentLibraries.map((library) => (
                            <SelectItem key={library.id} value={library.id}>
                              {library.name}
                            </SelectItem>
                          ))
                        ) : (
                          <SelectItem value="empty" disabled>
                            {isLoadingLibraries ? "Đang tải..." : "Chưa có bộ tài liệu"}
                          </SelectItem>
                        )}
                      </SelectContent>
                    </Select>
                    {!isLoadingLibraries && documentLibraries.length === 0 && (
                      <p className="text-xs text-muted-foreground">
                        Tạo bộ tài liệu ở mục "Ngân hàng tham khảo".
                      </p>
                    )}
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Question Type */}
          <div className="space-y-2">
            <Label>Loại câu hỏi</Label>
            <Select defaultValue="single_choice">
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="single_choice">Một đáp án đúng</SelectItem>
                <SelectItem value="multi_choice">Nhiều đáp án đúng</SelectItem>
                <SelectItem value="true_false">Đúng/Sai</SelectItem>
              </SelectContent>
            </Select>
          </div>

          {/* Generate Button */}
          <div className="flex items-center justify-between">
            <Alert>
              <Sparkles className="h-4 w-4" />
              <AlertDescription>
                AI sẽ tạo {form.watch("number_of_questions")} câu hỏi trắc nghiệm theo thông tin bạn đã chọn.
                Bạn có thể chọn và lưu các câu hỏi phù hợp vào ngân hàng câu hỏi.
              </AlertDescription>
            </Alert>
            <Button type="submit" disabled={isGenerating} size="lg" className="min-w-[200px]">
              {isGenerating ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Đang tạo...
                </>
              ) : (
                <>
                  <Wand2 className="mr-2 h-4 w-4" />
                  Tạo câu hỏi bằng AI
                </>
              )}
            </Button>
          </div>
        </form>

      </CardContent>
    </Card>
  );
}
