import React from "react";
import { useForm, useFieldArray } from "react-hook-form";
import { useState } from "react";
import { Image, X, Upload } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Checkbox } from "@/components/ui/checkbox";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogFooter } from "@/components/ui/dialog";
import { api } from "@/lib/api";
import { Subject, Topic } from "@/types";
import { toast } from "sonner";

type FormValues = {
  subject: string;
  subject_id?: string;
  topic: string;
  topic_id?: string;
  grade_level: number;
  grade_id?: number;
  difficulty: string; // Bloom taxonomy
  // UI-level type: TRUE_FALSE, ONE (một đáp án đúng), MULTI (nhiều đáp án đúng)
  question_type: "TRUE_FALSE" | "ONE" | "MULTI";
  learning_outcomes: string;
  content: string;
  images?: string[]; // Base64 or URLs
  answers: { content: string; is_correct: boolean; explanation?: string }[];
  status?: string;
};

type QuestionFormProps = {
  initialValues?: Partial<FormValues>;
  subjects?: Subject[];
  topics?: Topic[];
  onSubmit: (values: FormValues) => void | Promise<void>;
  isLoading?: boolean;
};

function normalizeImages(value: unknown): string[] {
  if (!value) return [];
  if (Array.isArray(value)) return value.filter(Boolean) as string[];
  if (typeof value === "string") {
    try {
      const parsed = JSON.parse(value);
      if (Array.isArray(parsed)) return parsed.filter(Boolean) as string[];
    } catch {
      // ignore
    }
    return value.trim() ? [value] : [];
  }
  return [];
}

export function QuestionForm({
  initialValues,
  subjects = [],
  topics = [],
  onSubmit,
  isLoading = false,
}: QuestionFormProps) {
  const [images, setImages] = useState<string[]>(normalizeImages(initialValues?.images));
  const [isUploadingImages, setIsUploadingImages] = useState(false);
  const [localSubjects, setLocalSubjects] = useState<Subject[]>(subjects);
  const [localTopics, setLocalTopics] = useState<Topic[]>(topics);
  const [showSubjectDialog, setShowSubjectDialog] = useState(false);
  const [newSubjectName, setNewSubjectName] = useState("");
  const [showTopicDialog, setShowTopicDialog] = useState(false);
  const [newTopicName, setNewTopicName] = useState("");

  const form = useForm<FormValues>({
    defaultValues: {
      subject: initialValues?.subject || "",
      subject_id: initialValues?.subject_id,
      topic: initialValues?.topic || "",
      topic_id: initialValues?.topic_id,
      grade_level: initialValues?.grade_level || 1,
      grade_id: initialValues?.grade_id,
      difficulty: initialValues?.difficulty || "REMEMBER",
      // Mặc định: Một đáp án đúng; nếu initialValues có truyền vào thì dùng, ngược lại ONE
      question_type: (initialValues?.question_type as FormValues["question_type"]) || "ONE",
      learning_outcomes: initialValues?.learning_outcomes || "",
      content: initialValues?.content || "",
      status: initialValues?.status || "DRAFT",
      answers: initialValues?.answers || [
        { content: "", is_correct: true },
        { content: "", is_correct: false },
      ],
    },
  });

  const { fields, append, remove } = useFieldArray({ control: form.control, name: "answers" });
  const subjectId = form.watch("subject_id");
  const questionType = form.watch("question_type");

  // Keep local subject/topic list in sync with props
  React.useEffect(() => {
    setLocalSubjects(subjects);
  }, [subjects]);

  React.useEffect(() => {
    setLocalTopics(topics);
  }, [topics]);

  // Sync images when initialValues change (e.g., when loading question detail)
  React.useEffect(() => {
    setImages(normalizeImages(initialValues?.images));
  }, [initialValues?.images]);

  // Filter topics by selected subject
  const filteredTopics = subjectId ? localTopics.filter((t) => t.subject_id === subjectId) : localTopics;

  const handleCreateSubject = async () => {
    const name = newSubjectName.trim();
    if (!name) return;
    try {
      const created = await api.createSubject(name);
      setLocalSubjects((prev) => [...prev, created]);
      // Chọn luôn môn mới tạo
      form.setValue("subject_id", created.id);
      form.setValue("subject", created.name);
      setNewSubjectName("");
      setShowSubjectDialog(false);
      toast.success("Đã thêm môn học");
    } catch (err: any) {
      toast.error(err?.message || "Không thể thêm môn học");
    }
  };

  const handleCreateTopic = async () => {
    const name = newTopicName.trim();
    if (!name) return;
    if (!subjectId) {
      toast.error("Vui lòng chọn môn học trước khi thêm chủ đề");
      return;
    }
    const gradeValue = form.getValues("grade_id") ?? form.getValues("grade_level");
    if (!gradeValue) {
      toast.error("Vui lòng chọn khối lớp trước khi thêm chủ đề");
      return;
    }
    try {
      const created = await api.createTopic({
        name,
        subject_id: subjectId,
        grade_id: String(gradeValue),
      });
      setLocalTopics((prev) => [...prev, created]);
      // Chọn luôn chủ đề mới tạo
      form.setValue("topic_id", created.id);
      form.setValue("topic", created.name);
      setNewTopicName("");
      setShowTopicDialog(false);
      toast.success("Đã thêm chủ đề");
    } catch (err: any) {
      toast.error(err?.message || "Không thể thêm chủ đề");
    }
  };


  const handleImageUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files || files.length === 0) return;

    const selected = Array.from(files);
    e.target.value = "";

    const invalid = selected.filter((f) => !f.type.startsWith("image/"));
    if (invalid.length > 0) {
      toast.error("Chỉ chấp nhận file ảnh");
      return;
    }

    try {
      setIsUploadingImages(true);
      const res = await api.uploadQuestionImages(selected);
      setImages((prev) => [...prev, ...(res.urls || [])]);
      toast.success("Đã tải ảnh lên");
    } catch (err: any) {
      toast.error(err?.message || "Không thể tải ảnh lên");
    } finally {
      setIsUploadingImages(false);
    }
  };

  const removeImage = (index: number) => {
    setImages((prev) => prev.filter((_, i) => i !== index));
  };

  const handleSubmit = async (values: FormValues) => {
    const correctCount = values.answers.filter((a) => a.is_correct).length;

    if (correctCount === 0) {
      toast.error("Cần ít nhất 1 đáp án đúng");
      return;
    }

    if (values.question_type === "ONE" && correctCount !== 1) {
      toast.error("Dạng \"Một đáp án\" yêu cầu chính xác 1 đáp án đúng");
      return;
    }

    onSubmit({ ...values, images });
  };

  return (
    <form onSubmit={form.handleSubmit(handleSubmit)} className="space-y-6">
      {/* Dialog thêm môn học */}
      <Dialog open={showSubjectDialog} onOpenChange={setShowSubjectDialog}>
        <DialogContent className="max-w-sm">
          <DialogHeader>
            <DialogTitle>Thêm môn học</DialogTitle>
            <DialogDescription>Nhập tên môn học mới cho ngân hàng câu hỏi.</DialogDescription>
          </DialogHeader>
          <div className="space-y-3">
            <Input
              autoFocus
              placeholder="Ví dụ: Toán, Vật lý..."
              value={newSubjectName}
              onChange={(e) => setNewSubjectName(e.target.value)}
            />
            <div className="flex justify-end gap-2">
              <Button type="button" variant="outline" onClick={() => setShowSubjectDialog(false)}>
                Hủy
              </Button>
              <Button type="button" onClick={handleCreateSubject} disabled={!newSubjectName.trim()}>
                Lưu
              </Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>

      {/* Dialog thêm chủ đề */}
      <Dialog open={showTopicDialog} onOpenChange={setShowTopicDialog}>
        <DialogContent className="max-w-sm">
          <DialogHeader>
            <DialogTitle>Thêm chủ đề</DialogTitle>
            <DialogDescription>
              Chủ đề sẽ gắn với môn học đang chọn. Vui lòng chọn môn học trước khi tạo chủ đề.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-3">
            <Input
              autoFocus
              placeholder="Ví dụ: Hàm số, Hình học không gian..."
              value={newTopicName}
              onChange={(e) => setNewTopicName(e.target.value)}
            />
            <div className="flex justify-end gap-2">
              <Button type="button" variant="outline" onClick={() => setShowTopicDialog(false)}>
                Hủy
              </Button>
              <Button
                type="button"
                onClick={handleCreateTopic}
                disabled={!newTopicName.trim() || !subjectId}
              >
                Lưu
              </Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>
      <div className="grid gap-6 lg:grid-cols-2">
        {/* Left column: Metadata */}
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Thông tin phân loại</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {/* Môn học */}
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <Label>Môn học *</Label>
                  <Button
                    type="button"
                    variant="link"
                    className="h-auto p-0 text-xs"
                    onClick={() => setShowSubjectDialog(true)}
                  >
                    + Thêm môn mới
                  </Button>
                </div>
                <Select
                  value={form.watch("subject_id") || ""}
                  onValueChange={(v) => {
                    form.setValue("subject_id", v);
                    const name = localSubjects.find((s) => s.id === v)?.name || "";
                    if (name) form.setValue("subject", name);
                  }}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Chọn môn học" />
                  </SelectTrigger>
                  <SelectContent>
                    {localSubjects.map((s) => (
                      <SelectItem key={s.id} value={s.id}>
                        {s.name}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              {/* Chủ đề */}
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <Label>Chủ đề *</Label>
                  <Button
                    type="button"
                    variant="link"
                    className="h-auto p-0 text-xs"
                    onClick={() => setShowTopicDialog(true)}
                  >
                    + Thêm chủ đề
                  </Button>
                </div>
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

              {/* Khối lớp và Độ khó */}
              <div className="grid gap-4 md:grid-cols-2">
                <div className="space-y-2">
                  <Label>Khối lớp *</Label>
                  <Select
                    value={String(form.watch("grade_id") || form.watch("grade_level") || "")}
                    onValueChange={(v) => {
                      form.setValue("grade_id", Number(v));
                      form.setValue("grade_level", Number(v));
                    }}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="Chọn khối" />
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
                      <SelectItem value="REMEMBER">Remember (Nhớ)</SelectItem>
                      <SelectItem value="UNDERSTAND">Understand (Hiểu)</SelectItem>
                      <SelectItem value="APPLY">Apply (Áp dụng)</SelectItem>
                      <SelectItem value="ANALYZE">Analyze (Phân tích)</SelectItem>
                      <SelectItem value="EVALUATE">Evaluate (Đánh giá)</SelectItem>
                      <SelectItem value="CREATE">Create (Sáng tạo)</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </div>

              {/* Dạng câu hỏi */}
              <div className="space-y-2">
                <Label>Dạng câu hỏi *</Label>
                <Select
                  value={form.watch("question_type")}
                  onValueChange={(v) => {
                    const newType = v as FormValues["question_type"];
                    form.setValue("question_type", newType);
                    
                    // Tự động setup đáp án theo loại câu hỏi
                    if (newType === "TRUE_FALSE") {
                      // Đúng/Sai: tự động tạo 2 đáp án
                      form.setValue("answers", [
                        { content: "Đúng", is_correct: true },
                        { content: "Sai", is_correct: false },
                      ]);
                    } else if (newType === "ONE") {
                      // Một đáp án: tạo 2 đáp án mặc định, đáp án đầu đúng
                      form.setValue("answers", [
                        { content: "", is_correct: true },
                        { content: "", is_correct: false },
                      ]);
                    } else if (newType === "MULTI") {
                      // Nhiều đáp án: tạo 2 đáp án mặc định, cả 2 đều sai
                      form.setValue("answers", [
                        { content: "", is_correct: false },
                        { content: "", is_correct: false },
                      ]);
                    }
                  }}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Chọn dạng câu hỏi" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="TRUE_FALSE">Đúng / Sai</SelectItem>
                    <SelectItem value="ONE">Một đáp án đúng</SelectItem>
                    <SelectItem value="MULTI">Nhiều đáp án đúng</SelectItem>
                  </SelectContent>
                </Select>
                {!questionType && (
                  <p className="text-xs text-muted-foreground">
                    Vui lòng chọn dạng câu hỏi để tiếp tục
                  </p>
                )}
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Right column: Content and Answers - chỉ hiển thị khi đã chọn dạng câu hỏi */}
        {questionType && (
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">Nội dung câu hỏi</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
              {/* Nội dung */}
              <div className="space-y-2">
                <Label>Nội dung câu hỏi *</Label>
                <Textarea
                  rows={4}
                  placeholder="Nhập nội dung câu hỏi..."
                  {...form.register("content", { required: true })}
                />
              </div>

              {/* Upload ảnh */}
              <div className="space-y-2">
                <Label>Hình ảnh (tùy chọn)</Label>
                <div className="flex flex-wrap gap-2">
                  {images.map((img, idx) => (
                    <div key={idx} className="relative">
                      <img src={img} alt={`Upload ${idx + 1}`} className="h-20 w-20 rounded border object-cover" />
                      <Button
                        type="button"
                        variant="destructive"
                        size="icon"
                        className="absolute -right-2 -top-2 h-5 w-5"
                        onClick={() => removeImage(idx)}
                      >
                        <X className="h-3 w-3" />
                      </Button>
                    </div>
                  ))}
                  <label
                    className={`flex h-20 w-20 cursor-pointer items-center justify-center rounded border border-dashed hover:bg-muted ${
                      isUploadingImages ? "pointer-events-none opacity-60" : ""
                    }`}
                  >
                    <Upload className="h-6 w-6 text-muted-foreground" />
                    <input type="file" accept="image/*" className="hidden" onChange={handleImageUpload} multiple />
                  </label>
                </div>
              </div>

              {/* Đáp án - tùy chỉnh theo loại câu hỏi */}
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <Label className="text-base font-semibold">
                    Đáp án *{" "}
                    {questionType === "TRUE_FALSE" && (
                      <span className="text-xs font-normal text-muted-foreground">
                        (Đúng / Sai)
                      </span>
                    )}
                    {questionType === "ONE" && (
                      <span className="text-xs font-normal text-muted-foreground">
                        (Chọn 1 đáp án đúng)
                      </span>
                    )}
                    {questionType === "MULTI" && (
                      <span className="text-xs font-normal text-muted-foreground">
                        (Có thể chọn nhiều đáp án đúng)
                      </span>
                    )}
                  </Label>
                  {questionType !== "TRUE_FALSE" && (
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={() => append({ content: "", is_correct: false })}
                    >
                      + Thêm đáp án
                    </Button>
                  )}
                </div>

                {fields.map((field, idx) => (
                  <div key={field.id} className="rounded-lg border bg-muted/30 p-4">
                    <div className="flex items-center justify-between gap-3">
                      <div className="flex items-center gap-2">
                        {questionType === "ONE" || questionType === "TRUE_FALSE" ? (
                          // Một đáp án hoặc Đúng/Sai: dùng radio behavior (chỉ chọn 1)
                          <input
                            type="radio"
                            checked={form.watch(`answers.${idx}.is_correct`)}
                            onChange={() => {
                              // Bỏ chọn tất cả đáp án khác, chỉ chọn đáp án này
                              fields.forEach((_, i) => {
                                form.setValue(`answers.${i}.is_correct`, i === idx);
                              });
                            }}
                            className="h-4 w-4"
                          />
                        ) : (
                          // MULTI: dùng checkbox (cho phép nhiều đáp án đúng)
                          <Checkbox
                            checked={form.watch(`answers.${idx}.is_correct`)}
                            onCheckedChange={(v) => {
                              form.setValue(`answers.${idx}.is_correct`, Boolean(v));
                            }}
                          />
                        )}
                        <span className="text-sm font-medium">
                          {form.watch(`answers.${idx}.is_correct`) ? "Đáp án đúng" : "Đáp án sai"}
                        </span>
                      </div>
                      {questionType !== "TRUE_FALSE" && fields.length > 2 && (
                        <Button
                          type="button"
                          variant="ghost"
                          size="sm"
                          onClick={() => remove(idx)}
                          className="text-destructive"
                        >
                          Xóa
                        </Button>
                      )}
                    </div>
                    <div className="mt-3 space-y-2">
                      <div className="flex items-center gap-2">
                        <Input
                          placeholder={
                            questionType === "TRUE_FALSE"
                              ? idx === 0
                                ? "Đúng"
                                : "Sai"
                              : `Nội dung đáp án #${idx + 1}`
                          }
                          {...form.register(`answers.${idx}.content` as const, { required: true })}
                          disabled={questionType === "TRUE_FALSE"}
                          className="flex-1"
                        />
                      </div>
                    </div>
                  </div>
                ))}
              </div>
              </CardContent>
            </Card>
          </div>
        )}
      </div>

      {/* Submit buttons */}
      <div className="flex justify-end gap-3">
        <Button type="submit" disabled={isLoading} size="lg">
          {isLoading ? "Đang lưu..." : "Lưu câu hỏi"}
        </Button>
      </div>
    </form>
  );
}
