import { useState } from "react";
import { useForm } from "react-hook-form";
import { Wand2, Sparkles, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { api } from "@/lib/api";
import { Subject, Topic } from "@/types";
import { toast } from "sonner";
import { useNavigate } from "react-router-dom";

type AIExamGeneratorProps = {
  subjects?: Subject[];
  topics?: Topic[];
  onExamGenerated?: (examId: string) => void;
};

type DifficultyDistribution = {
  remember: number;
  understand: number;
  apply: number;
  analyze: number;
  evaluate: number;
  create: number;
};

type FormValues = {
  title: string;
  subject_id: string;
  topic_ids: string[];
  grade_id: number;
  num_questions: number;
  description?: string;
  difficulty_distribution: DifficultyDistribution;
};

export function AIExamGenerator({
  subjects = [],
  topics = [],
  onExamGenerated,
}: AIExamGeneratorProps) {
  const navigate = useNavigate();
  const [isGenerating, setIsGenerating] = useState(false);

  const form = useForm<FormValues>({
    defaultValues: {
      title: "",
      subject_id: "",
      topic_ids: [],
      grade_id: 10,
      num_questions: 20,
      description: "",
      difficulty_distribution: {
        remember: 4,
        understand: 6,
        apply: 8,
        analyze: 2,
        evaluate: 0,
        create: 0,
      },
    },
  });

  const subjectId = form.watch("subject_id");
  const numQuestions = form.watch("num_questions");
  const filteredTopics = subjectId ? topics.filter((t) => t.subject_id === subjectId) : topics;

  const handleGenerate = async (values: FormValues) => {
    if (!values.subject_id || values.topic_ids.length === 0) {
      toast.error("Vui lòng chọn môn học và ít nhất một chủ đề");
      return;
    }

    if (!values.title) {
      toast.error("Vui lòng nhập tên đề thi");
      return;
    }

    // Validate difficulty distribution
    const totalDistribution = Object.values(values.difficulty_distribution).reduce((a, b) => a + b, 0);
    if (totalDistribution !== values.num_questions) {
      toast.error(`Tổng phân bố độ khó phải bằng ${values.num_questions}`);
      return;
    }

    setIsGenerating(true);
    try {
      // Build generation parameters matching backend API
      const params = {
        title: values.title,
        subject_id: values.subject_id,
        topic_ids: values.topic_ids,
        grade_id: values.grade_id,
        num_questions: values.num_questions,
        description: values.description || `Đề thi ${values.num_questions} câu - AI generated`,
        difficulty_distribution: values.difficulty_distribution,
      };

      const exam = await api.aiGenerateExam(params);
      toast.success(`Đã tạo đề thi "${exam.title}" thành công với ${values.num_questions} câu hỏi`);

      if (onExamGenerated) {
        onExamGenerated(exam.id);
      }

      // Navigate to exam center
      navigate("/exam-center");
    } catch (error: any) {
      toast.error(error.message || "Không thể tạo đề thi. Vui lòng thử lại.");
    } finally {
      setIsGenerating(false);
    }
  };

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center gap-2">
          <Wand2 className="h-5 w-5 text-primary" />
          <CardTitle>Tạo đề thi bằng AI</CardTitle>
        </div>
        <CardDescription>
          AI sẽ tự động chọn câu hỏi phù hợp từ ngân hàng câu hỏi để tạo đề thi
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={form.handleSubmit(handleGenerate)} className="space-y-6">
          {/* Basic Information */}
          <div className="space-y-2">
            <Label>Tên đề thi *</Label>
            <Input
              placeholder="VD: Đề kiểm tra Toán 10 - Học kỳ 1"
              {...form.register("title", { required: true })}
            />
          </div>

          <div className="grid gap-4 md:grid-cols-2">
            <div className="space-y-2">
              <Label>Môn học *</Label>
              <Select
                value={form.watch("subject_id") || ""}
                onValueChange={(v) => {
                  form.setValue("subject_id", v);
                  form.setValue("topic_ids", []); // Reset topics when subject changes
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
              <Label>Khối lớp *</Label>
              <Select
                value={String(form.watch("grade_id"))}
                onValueChange={(v) => form.setValue("grade_id", Number(v))}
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
          </div>

          {/* Topics - Multi-select */}
          <div className="space-y-2">
            <Label>Chủ đề * (chọn nhiều)</Label>
            <div className="flex flex-wrap gap-2 rounded-md border p-2 min-h-[80px]">
              {filteredTopics.length > 0 ? (
                filteredTopics.map((topic) => {
                  const isSelected = form.watch("topic_ids").includes(topic.id);
                  return (
                    <Button
                      key={topic.id}
                      type="button"
                      variant={isSelected ? "default" : "outline"}
                      size="sm"
                      onClick={() => {
                        const current = form.watch("topic_ids");
                        if (isSelected) {
                          form.setValue("topic_ids", current.filter((id) => id !== topic.id));
                        } else {
                          form.setValue("topic_ids", [...current, topic.id]);
                        }
                      }}
                    >
                      {topic.name}
                    </Button>
                  );
                })
              ) : (
                <span className="text-sm text-muted-foreground">
                  {subjectId ? "Không có chủ đề nào" : "Chọn môn học trước"}
                </span>
              )}
            </div>
          </div>

          {/* Number of Questions */}
          <div className="space-y-2">
            <Label>Số lượng câu hỏi *</Label>
            <Input
              type="number"
              min={1}
              max={50}
              {...form.register("num_questions", {
                required: true,
                min: 1,
                max: 50,
                valueAsNumber: true,
              })}
            />
          </div>

          {/* Description */}
          <div className="space-y-2">
            <Label>Mô tả đề thi (tùy chọn)</Label>
            <Textarea
              rows={2}
              placeholder="VD: Đề thi 45 phút, kiểm tra giữa kỳ..."
              {...form.register("description")}
            />
          </div>

          {/* Difficulty Distribution */}
          <div className="space-y-3 rounded-lg border bg-muted/30 p-4">
            <Label className="text-base">Phân bố độ khó (Bloom's Taxonomy)</Label>
            <div className="grid gap-3 md:grid-cols-3">
              <div className="space-y-1">
                <Label className="text-sm font-normal">Remember (Nhớ)</Label>
                <Input
                  type="number"
                  min={0}
                  {...form.register("difficulty_distribution.remember", { valueAsNumber: true })}
                />
              </div>
              <div className="space-y-1">
                <Label className="text-sm font-normal">Understand (Hiểu)</Label>
                <Input
                  type="number"
                  min={0}
                  {...form.register("difficulty_distribution.understand", { valueAsNumber: true })}
                />
              </div>
              <div className="space-y-1">
                <Label className="text-sm font-normal">Apply (Áp dụng)</Label>
                <Input
                  type="number"
                  min={0}
                  {...form.register("difficulty_distribution.apply", { valueAsNumber: true })}
                />
              </div>
              <div className="space-y-1">
                <Label className="text-sm font-normal">Analyze (Phân tích)</Label>
                <Input
                  type="number"
                  min={0}
                  {...form.register("difficulty_distribution.analyze", { valueAsNumber: true })}
                />
              </div>
              <div className="space-y-1">
                <Label className="text-sm font-normal">Evaluate (Đánh giá)</Label>
                <Input
                  type="number"
                  min={0}
                  {...form.register("difficulty_distribution.evaluate", { valueAsNumber: true })}
                />
              </div>
              <div className="space-y-1">
                <Label className="text-sm font-normal">Create (Sáng tạo)</Label>
                <Input
                  type="number"
                  min={0}
                  {...form.register("difficulty_distribution.create", { valueAsNumber: true })}
                />
              </div>
            </div>
            <p className="text-xs text-muted-foreground">
              Tổng: {Object.values(form.watch("difficulty_distribution")).reduce((a, b) => a + b, 0)} / {numQuestions}
            </p>
          </div>

          {/* Generate Button */}
          <div className="flex flex-col gap-4">
            <Alert>
              <Sparkles className="h-4 w-4" />
              <AlertDescription>
                AI sẽ tự động chọn {numQuestions} câu hỏi phù hợp từ ngân hàng câu hỏi theo phân bố độ khó bạn đã chọn.
              </AlertDescription>
            </Alert>
            <Button type="submit" disabled={isGenerating} size="lg" className="w-full">
              {isGenerating ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Đang tạo đề thi...
                </>
              ) : (
                <>
                  <Wand2 className="mr-2 h-4 w-4" />
                  Tạo đề thi bằng AI
                </>
              )}
            </Button>
          </div>
        </form>
      </CardContent>
    </Card>
  );
}
