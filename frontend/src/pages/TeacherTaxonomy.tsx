import { useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus, BookOpen, GraduationCap, Tags, Pencil, Trash2 } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import { Badge } from "@/components/ui/badge";
import { api } from "@/lib/api";
import { Grade, Subject, Topic } from "@/types";
import { toast } from "sonner";

export default function TeacherTaxonomy() {
  const queryClient = useQueryClient();

  const [selectedGradeId, setSelectedGradeId] = useState<string | null>(null);
  const [selectedSubjectId, setSelectedSubjectId] = useState<string | null>(null);

  const [isAddGradeOpen, setIsAddGradeOpen] = useState(false);
  const [isAddSubjectOpen, setIsAddSubjectOpen] = useState(false);
  const [isAddTopicOpen, setIsAddTopicOpen] = useState(false);
  const [isEditGradeOpen, setIsEditGradeOpen] = useState(false);
  const [isEditSubjectOpen, setIsEditSubjectOpen] = useState(false);
  const [isEditTopicOpen, setIsEditTopicOpen] = useState(false);
  const [gradeName, setGradeName] = useState("");
  const [subjectName, setSubjectName] = useState("");
  const [topicName, setTopicName] = useState("");
  const [gradeDraftName, setGradeDraftName] = useState("");
  const [subjectDraftName, setSubjectDraftName] = useState("");
  const [topicDraftName, setTopicDraftName] = useState("");
  const [editingGrade, setEditingGrade] = useState<Grade | null>(null);
  const [editingSubject, setEditingSubject] = useState<Subject | null>(null);
  const [editingTopic, setEditingTopic] = useState<Topic | null>(null);

  const { data: subjects } = useQuery<Subject[]>({
    queryKey: ["subjects"],
    queryFn: api.getSubjects,
  });
  const { data: grades } = useQuery<Grade[]>({
    queryKey: ["grades"],
    queryFn: api.getGrades,
  });
  const { data: topics } = useQuery<Topic[]>({
    queryKey: ["topics", "all"],
    queryFn: () => api.getTopics(),
  });

  const selectedGrade = useMemo(() => {
    if (!selectedGradeId) {
      return null;
    }
    return grades?.find((g) => String(g.id) === selectedGradeId) || null;
  }, [grades, selectedGradeId]);
  const selectedSubject = useMemo(
    () => subjects?.find((s) => s.id === selectedSubjectId) || null,
    [subjects, selectedSubjectId],
  );

  const subjectsForGrade = useMemo(
    () => (selectedGradeId ? subjects || [] : []),
    [subjects, selectedGradeId],
  );

  const topicsForGrade = useMemo(
    () =>
      selectedGradeId
        ? (topics || []).filter((t) => String(t.grade_id) === selectedGradeId)
        : [],
    [topics, selectedGradeId],
  );

  const topicsForSubject = useMemo(
    () => (selectedSubjectId ? topicsForGrade.filter((t) => t.subject_id === selectedSubjectId) : []),
    [topicsForGrade, selectedSubjectId],
  );

  const topicCountBySubject = useMemo(() => {
    const counts = new Map<string, number>();
    topicsForGrade.forEach((topic) => {
      counts.set(topic.subject_id, (counts.get(topic.subject_id) || 0) + 1);
    });
    return counts;
  }, [topicsForGrade]);

  const addGrade = useMutation({
    mutationFn: () => api.createGrade({ name: gradeName.trim() }),
    onSuccess: (res) => {
      toast.success("Đã thêm khối lớp");
      queryClient.invalidateQueries({ queryKey: ["grades"] });
      setGradeName("");
      setIsAddGradeOpen(false);
      setSelectedGradeId(String(res.id));
      setSelectedSubjectId(null);
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const updateGrade = useMutation({
    mutationFn: ({ id, name }: { id: string; name: string }) => api.updateGrade(id, { name }),
    onSuccess: () => {
      toast.success("Đã cập nhật khối lớp");
      queryClient.invalidateQueries({ queryKey: ["grades"] });
      setIsEditGradeOpen(false);
      setEditingGrade(null);
      setGradeDraftName("");
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const deleteGrade = useMutation({
    mutationFn: (id: string) => api.deleteGrade(id),
    onSuccess: (_data, id) => {
      toast.success("Đã xóa khối lớp");
      queryClient.invalidateQueries({ queryKey: ["grades"] });
      queryClient.invalidateQueries({ queryKey: ["topics"] });
      if (selectedGradeId === id) {
        setSelectedGradeId(null);
        setSelectedSubjectId(null);
      }
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const addSubject = useMutation({
    mutationFn: () => api.createSubject(subjectName),
    onSuccess: (res) => {
      toast.success("Đã thêm môn học");
      queryClient.invalidateQueries({ queryKey: ["subjects"] });
      setSubjectName("");
      setIsAddSubjectOpen(false);
      setSelectedSubjectId(res.id);
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const updateSubject = useMutation({
    mutationFn: ({ id, name }: { id: string; name: string }) => api.updateSubject(id, name),
    onSuccess: () => {
      toast.success("Đã cập nhật môn học");
      queryClient.invalidateQueries({ queryKey: ["subjects"] });
      setIsEditSubjectOpen(false);
      setEditingSubject(null);
      setSubjectDraftName("");
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const deleteSubject = useMutation({
    mutationFn: (id: string) => api.deleteSubject(id),
    onSuccess: (_data, id) => {
      toast.success("Đã xóa môn học");
      queryClient.invalidateQueries({ queryKey: ["subjects"] });
      if (selectedSubjectId === id) {
        setSelectedSubjectId(null);
      }
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const addTopic = useMutation({
    mutationFn: () =>
      api.createTopic({
        name: topicName,
        subject_id: selectedSubjectId as string,
        grade_id: selectedGradeId as string,
      }),
    onSuccess: () => {
      toast.success("Đã thêm chủ đề");
      queryClient.invalidateQueries({ queryKey: ["topics"] });
      setTopicName("");
      setIsAddTopicOpen(false);
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const updateTopic = useMutation({
    mutationFn: (payload: {
      id: string;
      name: string;
      subject_id: string;
      parent_id?: string | null;
      grade_id?: string | null;
    }) =>
      api.updateTopic(payload.id, {
        name: payload.name,
        subject_id: payload.subject_id,
        parent_id: payload.parent_id ?? undefined,
        grade_id: payload.grade_id ? String(payload.grade_id) : undefined,
      }),
    onSuccess: () => {
      toast.success("Đã cập nhật chủ đề");
      queryClient.invalidateQueries({ queryKey: ["topics"] });
      setIsEditTopicOpen(false);
      setEditingTopic(null);
      setTopicDraftName("");
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const deleteTopic = useMutation({
    mutationFn: (id: string) => api.deleteTopic(id),
    onSuccess: () => {
      toast.success("Đã xóa chủ đề");
      queryClient.invalidateQueries({ queryKey: ["topics"] });
    },
    onError: (err: Error) => toast.error(err.message),
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <div className="p-2 rounded-xl bg-gradient-to-br from-teal-500 to-emerald-600 text-white">
              <Tags className="h-5 w-5" />
            </div>
            Quản lý Môn học & Chủ đề
          </h1>
          <p className="text-muted-foreground mt-1">
            Chọn khối lớp để xem môn học, sau đó chọn môn học để quản lý chủ đề
          </p>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Grades */}
        <Card className="border-0 shadow-sm">
          <CardHeader className="border-b bg-gradient-to-r from-emerald-500/10 to-teal-500/10">
            <div className="flex items-center justify-between gap-2">
              <CardTitle className="flex items-center gap-2 text-lg">
                <div className="p-2 rounded-lg bg-emerald-500/20">
                  <GraduationCap className="h-5 w-5 text-emerald-600" />
                </div>
                Khối lớp
              </CardTitle>
              <Button size="sm" onClick={() => setIsAddGradeOpen(true)}>
                <Plus className="mr-2 h-4 w-4" />
                Thêm khối lớp
              </Button>
            </div>
            <CardDescription>Chọn khối lớp để xem môn học</CardDescription>
          </CardHeader>
          <CardContent className="p-4">
            <div className="space-y-2 max-h-[420px] overflow-y-auto">
              {grades?.map((grade) => {
                const gradeId = String(grade.id);
                const isActive = gradeId === selectedGradeId;
                return (
                  <div
                    key={grade.id}
                    role="button"
                    tabIndex={0}
                    onClick={() => {
                      setSelectedGradeId(gradeId);
                      setSelectedSubjectId(null);
                    }}
                    onKeyDown={(event) => {
                      if (event.key === "Enter" || event.key === " ") {
                        event.preventDefault();
                        setSelectedGradeId(gradeId);
                        setSelectedSubjectId(null);
                      }
                    }}
                    className={`w-full flex items-center justify-between rounded-xl border p-3 text-left transition-colors cursor-pointer ${
                      isActive
                        ? "bg-emerald-50 border-emerald-200"
                        : "bg-card hover:bg-muted/30"
                    }`}
                  >
                    <div className="flex items-center gap-2 min-w-0">
                      <span className="font-medium truncate">Khối {grade.name}</span>
                      {isActive && <Badge variant="secondary">Đang chọn</Badge>}
                    </div>
                    <div className="flex items-center gap-1">
                      <Button
                        type="button"
                        variant="ghost"
                        size="icon"
                        className="h-8 w-8"
                        aria-label={`Sửa khối lớp ${grade.name}`}
                        onClick={(event) => {
                          event.stopPropagation();
                          setEditingGrade(grade);
                          setGradeDraftName(grade.name);
                          setIsEditGradeOpen(true);
                        }}
                      >
                        <Pencil className="h-4 w-4" />
                      </Button>
                      <AlertDialog>
                        <AlertDialogTrigger asChild>
                          <Button
                            type="button"
                            variant="ghost"
                            size="icon"
                            className="h-8 w-8"
                            aria-label={`Xóa khối lớp ${grade.name}`}
                            onClick={(event) => event.stopPropagation()}
                          >
                            <Trash2 className="h-4 w-4 text-destructive" />
                          </Button>
                        </AlertDialogTrigger>
                        <AlertDialogContent>
                          <AlertDialogHeader>
                            <AlertDialogTitle>Xác nhận xóa khối lớp</AlertDialogTitle>
                            <AlertDialogDescription>
                              Bạn có chắc muốn xóa khối {grade.name}? Hành động này có thể ảnh hưởng đến các chủ đề liên quan.
                            </AlertDialogDescription>
                          </AlertDialogHeader>
                          <AlertDialogFooter>
                            <AlertDialogCancel>Hủy</AlertDialogCancel>
                            <AlertDialogAction
                              onClick={() => {
                                deleteGrade.mutate(gradeId);
                              }}
                              className="bg-destructive text-destructive-foreground hover:bg-destructive/90"
                            >
                              Xóa
                            </AlertDialogAction>
                          </AlertDialogFooter>
                        </AlertDialogContent>
                      </AlertDialog>
                    </div>
                  </div>
                );
              })}
              {!grades?.length && (
                <div className="flex flex-col items-center justify-center py-8 text-center">
                  <GraduationCap className="h-10 w-10 text-muted-foreground/50 mb-3" />
                  <p className="text-sm text-muted-foreground">Chưa có khối lớp nào</p>
                </div>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Subjects */}
        <Card className="border-0 shadow-sm">
          <CardHeader className="border-b bg-gradient-to-r from-blue-500/10 to-cyan-500/10">
            <div className="flex items-center justify-between gap-2">
              <CardTitle className="flex items-center gap-2 text-lg">
                <div className="p-2 rounded-lg bg-blue-500/20">
                  <BookOpen className="h-5 w-5 text-blue-600" />
                </div>
                Môn học
              </CardTitle>
              <Button
                size="sm"
                onClick={() => setIsAddSubjectOpen(true)}
                disabled={!selectedGradeId}
              >
                <Plus className="mr-2 h-4 w-4" />
                Thêm môn học
              </Button>
            </div>
            <CardDescription>
              {selectedGrade
                ? `Danh sách môn học cho khối ${selectedGrade.name}`
                : "Chọn khối lớp để xem môn học"}
            </CardDescription>
          </CardHeader>
          <CardContent className="p-4">
            {!selectedGradeId ? (
              <div className="flex flex-col items-center justify-center py-10 text-center">
                <BookOpen className="h-10 w-10 text-muted-foreground/50 mb-3" />
                <p className="text-sm text-muted-foreground">Chọn khối lớp để hiển thị môn học</p>
              </div>
            ) : (
              <div className="space-y-2 max-h-[420px] overflow-y-auto">
                {subjectsForGrade.map((subject) => {
                  const isActive = subject.id === selectedSubjectId;
                  const count = topicCountBySubject.get(subject.id) || 0;
                  return (
                    <div
                      key={subject.id}
                      role="button"
                      tabIndex={0}
                      onClick={() => setSelectedSubjectId(subject.id)}
                      onKeyDown={(event) => {
                        if (event.key === "Enter" || event.key === " ") {
                          event.preventDefault();
                          setSelectedSubjectId(subject.id);
                        }
                      }}
                      className={`w-full flex items-center justify-between rounded-xl border p-3 text-left transition-colors cursor-pointer ${
                        isActive
                          ? "bg-blue-50 border-blue-200"
                          : "bg-card hover:bg-muted/30"
                      }`}
                    >
                      <div className="flex items-center gap-2 min-w-0">
                        <span className="font-medium truncate">{subject.name}</span>
                        <Badge variant="outline" className="text-xs">
                          {count} chủ đề
                        </Badge>
                      </div>
                      <div className="flex items-center gap-1">
                        <Button
                          type="button"
                          variant="ghost"
                          size="icon"
                          className="h-8 w-8"
                          aria-label={`Sửa môn học ${subject.name}`}
                          onClick={(event) => {
                            event.stopPropagation();
                            setEditingSubject(subject);
                            setSubjectDraftName(subject.name);
                            setIsEditSubjectOpen(true);
                          }}
                        >
                          <Pencil className="h-4 w-4" />
                        </Button>
                        <AlertDialog>
                          <AlertDialogTrigger asChild>
                            <Button
                              type="button"
                              variant="ghost"
                              size="icon"
                              className="h-8 w-8"
                              aria-label={`Xóa môn học ${subject.name}`}
                              onClick={(event) => event.stopPropagation()}
                            >
                              <Trash2 className="h-4 w-4 text-destructive" />
                            </Button>
                          </AlertDialogTrigger>
                          <AlertDialogContent>
                            <AlertDialogHeader>
                              <AlertDialogTitle>Xác nhận xóa môn học</AlertDialogTitle>
                              <AlertDialogDescription>
                                Bạn có chắc muốn xóa môn "{subject.name}"? Hành động này có thể ảnh hưởng đến các chủ đề liên quan.
                              </AlertDialogDescription>
                            </AlertDialogHeader>
                            <AlertDialogFooter>
                              <AlertDialogCancel>Hủy</AlertDialogCancel>
                              <AlertDialogAction
                                onClick={() => deleteSubject.mutate(subject.id)}
                                className="bg-destructive text-destructive-foreground hover:bg-destructive/90"
                              >
                                Xóa
                              </AlertDialogAction>
                            </AlertDialogFooter>
                          </AlertDialogContent>
                        </AlertDialog>
                      </div>
                    </div>
                  );
                })}
                {!subjectsForGrade.length && (
                  <div className="flex flex-col items-center justify-center py-8 text-center">
                    <BookOpen className="h-10 w-10 text-muted-foreground/50 mb-3" />
                    <p className="text-sm text-muted-foreground">Chưa có môn học nào</p>
                  </div>
                )}
              </div>
            )}
          </CardContent>
        </Card>

        {/* Topics */}
        <Card className="border-0 shadow-sm">
          <CardHeader className="border-b bg-gradient-to-r from-violet-500/10 to-purple-500/10">
            <div className="flex items-center justify-between gap-2">
              <CardTitle className="flex items-center gap-2 text-lg">
                <div className="p-2 rounded-lg bg-violet-500/20">
                  <Tags className="h-5 w-5 text-violet-600" />
                </div>
                Chủ đề
              </CardTitle>
              <Button
                size="sm"
                onClick={() => setIsAddTopicOpen(true)}
                disabled={!selectedGradeId || !selectedSubjectId}
              >
                <Plus className="mr-2 h-4 w-4" />
                Thêm chủ đề
              </Button>
            </div>
            <CardDescription>
              {selectedGrade && selectedSubject
                ? `Chủ đề môn ${selectedSubject.name} (khối ${selectedGrade.name})`
                : "Chọn môn học để xem chủ đề"}
            </CardDescription>
          </CardHeader>
          <CardContent className="p-4">
            {!selectedSubjectId ? (
              <div className="flex flex-col items-center justify-center py-10 text-center">
                <Tags className="h-10 w-10 text-muted-foreground/50 mb-3" />
                <p className="text-sm text-muted-foreground">Chọn môn học để hiển thị chủ đề</p>
              </div>
            ) : (
              <div className="space-y-2 max-h-[420px] overflow-y-auto">
                {topicsForSubject.map((topic) => (
                  <div key={topic.id} className="flex items-center justify-between rounded-xl border p-3 bg-card">
                    <span className="font-medium truncate">{topic.name}</span>
                    <div className="flex items-center gap-1">
                      <Button
                        type="button"
                        variant="ghost"
                        size="icon"
                        className="h-8 w-8"
                        aria-label={`Sửa chủ đề ${topic.name}`}
                        onClick={() => {
                          setEditingTopic(topic);
                          setTopicDraftName(topic.name);
                          setIsEditTopicOpen(true);
                        }}
                      >
                        <Pencil className="h-4 w-4" />
                      </Button>
                      <AlertDialog>
                        <AlertDialogTrigger asChild>
                          <Button
                            type="button"
                            variant="ghost"
                            size="icon"
                            className="h-8 w-8"
                            aria-label={`Xóa chủ đề ${topic.name}`}
                          >
                            <Trash2 className="h-4 w-4 text-destructive" />
                          </Button>
                        </AlertDialogTrigger>
                        <AlertDialogContent>
                          <AlertDialogHeader>
                            <AlertDialogTitle>Xác nhận xóa chủ đề</AlertDialogTitle>
                            <AlertDialogDescription>
                              Bạn có chắc muốn xóa chủ đề "{topic.name}"?
                            </AlertDialogDescription>
                          </AlertDialogHeader>
                          <AlertDialogFooter>
                            <AlertDialogCancel>Hủy</AlertDialogCancel>
                            <AlertDialogAction
                              onClick={() => deleteTopic.mutate(topic.id)}
                              className="bg-destructive text-destructive-foreground hover:bg-destructive/90"
                            >
                              Xóa
                            </AlertDialogAction>
                          </AlertDialogFooter>
                        </AlertDialogContent>
                      </AlertDialog>
                    </div>
                  </div>
                ))}
                {!topicsForSubject.length && (
                  <div className="flex flex-col items-center justify-center py-8 text-center">
                    <Tags className="h-10 w-10 text-muted-foreground/50 mb-3" />
                    <p className="text-sm text-muted-foreground">Chưa có chủ đề nào</p>
                  </div>
                )}
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Add Grade Dialog */}
      <Dialog open={isAddGradeOpen} onOpenChange={setIsAddGradeOpen}>
        <DialogContent className="max-w-lg">
          <DialogHeader>
            <DialogTitle>Thêm khối lớp</DialogTitle>
            <DialogDescription>Nhập tên khối lớp mới</DialogDescription>
          </DialogHeader>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              addGrade.mutate();
            }}
            className="space-y-4"
          >
            <div className="space-y-2">
              <Label htmlFor="grade-name">Tên khối lớp</Label>
              <Input
                id="grade-name"
                value={gradeName}
                onChange={(e) => setGradeName(e.target.value)}
                placeholder="VD: 10, 11, 12..."
                autoFocus
              />
            </div>
            <DialogFooter>
              <Button type="button" variant="outline" onClick={() => setIsAddGradeOpen(false)}>
                Hủy
              </Button>
              <Button type="submit" disabled={!gradeName.trim() || addGrade.isPending}>
                {addGrade.isPending ? "Đang thêm..." : "Thêm khối lớp"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Edit Grade Dialog */}
      <Dialog
        open={isEditGradeOpen}
        onOpenChange={(open) => {
          setIsEditGradeOpen(open);
          if (!open) {
            setEditingGrade(null);
            setGradeDraftName("");
          }
        }}
      >
        <DialogContent className="max-w-lg">
          <DialogHeader>
            <DialogTitle>Chỉnh sửa khối lớp</DialogTitle>
            <DialogDescription>
              {editingGrade ? `Cập nhật tên khối ${editingGrade.name}` : "Cập nhật tên khối lớp"}
            </DialogDescription>
          </DialogHeader>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (!editingGrade) {
                return;
              }
              updateGrade.mutate({ id: String(editingGrade.id), name: gradeDraftName.trim() });
            }}
            className="space-y-4"
          >
            <div className="space-y-2">
              <Label htmlFor="grade-edit-name">Tên khối lớp</Label>
              <Input
                id="grade-edit-name"
                value={gradeDraftName}
                onChange={(e) => setGradeDraftName(e.target.value)}
                placeholder="VD: 10, 11, 12..."
                autoFocus
              />
            </div>
            <DialogFooter>
              <Button type="button" variant="outline" onClick={() => setIsEditGradeOpen(false)}>
                Hủy
              </Button>
              <Button
                type="submit"
                disabled={!gradeDraftName.trim() || updateGrade.isPending || !editingGrade}
              >
                {updateGrade.isPending ? "Đang lưu..." : "Lưu thay đổi"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Add Subject Dialog */}
      <Dialog open={isAddSubjectOpen} onOpenChange={setIsAddSubjectOpen}>
        <DialogContent className="max-w-lg">
          <DialogHeader>
            <DialogTitle>Thêm môn học</DialogTitle>
            <DialogDescription>
              {selectedGrade
                ? `Thêm môn học cho khối ${selectedGrade.name}`
                : "Chọn khối lớp trước khi thêm môn học"}
            </DialogDescription>
          </DialogHeader>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              addSubject.mutate();
            }}
            className="space-y-4"
          >
            <div className="space-y-2">
              <Label htmlFor="subject-name">Tên môn học</Label>
              <Input
                id="subject-name"
                value={subjectName}
                onChange={(e) => setSubjectName(e.target.value)}
                placeholder="VD: Toán, Vật lý, Hóa học..."
                autoFocus
              />
            </div>
            <DialogFooter>
              <Button type="button" variant="outline" onClick={() => setIsAddSubjectOpen(false)}>
                Hủy
              </Button>
              <Button
                type="submit"
                disabled={!subjectName.trim() || addSubject.isPending || !selectedGradeId}
              >
                {addSubject.isPending ? "Đang thêm..." : "Thêm môn học"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Edit Subject Dialog */}
      <Dialog
        open={isEditSubjectOpen}
        onOpenChange={(open) => {
          setIsEditSubjectOpen(open);
          if (!open) {
            setEditingSubject(null);
            setSubjectDraftName("");
          }
        }}
      >
        <DialogContent className="max-w-lg">
          <DialogHeader>
            <DialogTitle>Chỉnh sửa môn học</DialogTitle>
            <DialogDescription>
              {editingSubject ? `Cập nhật tên môn "${editingSubject.name}"` : "Cập nhật tên môn học"}
            </DialogDescription>
          </DialogHeader>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (!editingSubject) {
                return;
              }
              updateSubject.mutate({ id: editingSubject.id, name: subjectDraftName.trim() });
            }}
            className="space-y-4"
          >
            <div className="space-y-2">
              <Label htmlFor="subject-edit-name">Tên môn học</Label>
              <Input
                id="subject-edit-name"
                value={subjectDraftName}
                onChange={(e) => setSubjectDraftName(e.target.value)}
                placeholder="VD: Toán, Vật lý, Hóa học..."
                autoFocus
              />
            </div>
            <DialogFooter>
              <Button type="button" variant="outline" onClick={() => setIsEditSubjectOpen(false)}>
                Hủy
              </Button>
              <Button
                type="submit"
                disabled={!subjectDraftName.trim() || updateSubject.isPending || !editingSubject}
              >
                {updateSubject.isPending ? "Đang lưu..." : "Lưu thay đổi"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Add Topic Dialog */}
      <Dialog open={isAddTopicOpen} onOpenChange={setIsAddTopicOpen}>
        <DialogContent className="max-w-lg">
          <DialogHeader>
            <DialogTitle>Thêm chủ đề</DialogTitle>
            <DialogDescription>
              {selectedGrade && selectedSubject
                ? `Thêm chủ đề cho môn ${selectedSubject.name} (khối ${selectedGrade.name})`
                : "Chọn khối lớp và môn học trước khi thêm chủ đề"}
            </DialogDescription>
          </DialogHeader>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              addTopic.mutate();
            }}
            className="space-y-4"
          >
            <div className="space-y-2">
              <Label htmlFor="topic-name">Tên chủ đề</Label>
              <Input
                id="topic-name"
                value={topicName}
                onChange={(e) => setTopicName(e.target.value)}
                placeholder="VD: Hàm số bậc nhất, Điện học..."
                autoFocus
              />
            </div>
            <DialogFooter>
              <Button type="button" variant="outline" onClick={() => setIsAddTopicOpen(false)}>
                Hủy
              </Button>
              <Button
                type="submit"
                disabled={!topicName.trim() || addTopic.isPending || !selectedGradeId || !selectedSubjectId}
              >
                {addTopic.isPending ? "Đang thêm..." : "Thêm chủ đề"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Edit Topic Dialog */}
      <Dialog
        open={isEditTopicOpen}
        onOpenChange={(open) => {
          setIsEditTopicOpen(open);
          if (!open) {
            setEditingTopic(null);
            setTopicDraftName("");
          }
        }}
      >
        <DialogContent className="max-w-lg">
          <DialogHeader>
            <DialogTitle>Chỉnh sửa chủ đề</DialogTitle>
            <DialogDescription>
              {editingTopic ? `Cập nhật tên chủ đề "${editingTopic.name}"` : "Cập nhật tên chủ đề"}
            </DialogDescription>
          </DialogHeader>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (!editingTopic) {
                return;
              }
              updateTopic.mutate({
                id: editingTopic.id,
                name: topicDraftName.trim(),
                subject_id: editingTopic.subject_id,
                grade_id: editingTopic.grade_id ? String(editingTopic.grade_id) : undefined,
                parent_id: editingTopic.parent_id ?? undefined,
              });
            }}
            className="space-y-4"
          >
            <div className="space-y-2">
              <Label htmlFor="topic-edit-name">Tên chủ đề</Label>
              <Input
                id="topic-edit-name"
                value={topicDraftName}
                onChange={(e) => setTopicDraftName(e.target.value)}
                placeholder="VD: Hàm số bậc nhất, Điện học..."
                autoFocus
              />
            </div>
            <DialogFooter>
              <Button type="button" variant="outline" onClick={() => setIsEditTopicOpen(false)}>
                Hủy
              </Button>
              <Button
                type="submit"
                disabled={!topicDraftName.trim() || updateTopic.isPending || !editingTopic}
              >
                {updateTopic.isPending ? "Đang lưu..." : "Lưu thay đổi"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
}
