import { useMemo, useState, useCallback } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  Plus,
  FolderOpen,
  Trash2,
  Upload,
  FileText,
  Search,
  MoreVertical,
  RefreshCw,
  AlertCircle,
  CheckCircle,
  Clock,
  Loader2,
  X,
  ChevronDown,
  ChevronUp,
  MessageSquare,
} from "lucide-react";
import { format } from "date-fns";

import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Progress } from "@/components/ui/progress";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { api } from "@/lib/api";
import { DocumentLibrary, DocumentFile } from "@/types";
import { toast } from "sonner";
import { PageHeader } from "@/components/patterns";
import { StatsCard, GridSkeleton } from "@/components/data-viz";

type DialogMode = "create" | "upload" | "query" | null;

function getStatusBadge(status: string) {
  const map: Record<string, { variant: "default" | "secondary" | "destructive"; icon: React.ReactNode; label: string }> = {
    pending: { variant: "secondary", icon: <Clock className="h-3 w-3" />, label: "Chờ xử lý" },
    processing: { variant: "default", icon: <Loader2 className="h-3 w-3 animate-spin" />, label: "Đang xử lý" },
    ready: { variant: "default", icon: <CheckCircle className="h-3 w-3" />, label: "Sẵn sàng" },
    indexed: { variant: "default", icon: <CheckCircle className="h-3 w-3" />, label: "Đã index" },
    error: { variant: "destructive", icon: <AlertCircle className="h-3 w-3" />, label: "Lỗi" },
  };
  const config = map[status] || map.pending;
  return (
    <Badge variant={config.variant} className="gap-1">
      {config.icon}
      {config.label}
    </Badge>
  );
}

function formatFileSize(bytes: number): string {
  if (bytes === 0) return "0 B";
  const k = 1024;
  const sizes = ["B", "KB", "MB", "GB"];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + " " + sizes[i];
}

export default function DocumentLibraries() {
  const queryClient = useQueryClient();

  // State
  const [expandedLibrary, setExpandedLibrary] = useState<string | null>(null);
  const [dialogMode, setDialogMode] = useState<DialogMode>(null);
  const [selectedLibrary, setSelectedLibrary] = useState<DocumentLibrary | null>(null);
  const [formData, setFormData] = useState({ name: "", description: "" });
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [queryText, setQueryText] = useState("");
  const [queryResult, setQueryResult] = useState<string | null>(null);

  // Fetch libraries
  const { data: libraries, isLoading, refetch } = useQuery<DocumentLibrary[]>({
    queryKey: ["document-libraries"],
    queryFn: () => api.getDocumentLibraries({ limit: 100 }),
  });

  // Fetch files for expanded library
  const { data: libraryFiles } = useQuery<DocumentFile[]>({
    queryKey: ["document-files", expandedLibrary],
    queryFn: () => api.getDocumentFiles(expandedLibrary || "", { limit: 100 }),
    enabled: !!expandedLibrary,
  });

  // Mutations
  const createMutation = useMutation({
    mutationFn: (payload: { name: string; description?: string }) => api.createDocumentLibrary(payload),
    onSuccess: () => {
      toast.success("Tạo thư viện thành công");
      queryClient.invalidateQueries({ queryKey: ["document-libraries"] });
      closeDialog();
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.deleteDocumentLibrary(id),
    onSuccess: () => {
      toast.success("Đã xóa thư viện");
      queryClient.invalidateQueries({ queryKey: ["document-libraries"] });
      if (expandedLibrary === selectedLibrary?.id) setExpandedLibrary(null);
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const uploadMutation = useMutation({
    mutationFn: ({ libraryId, file }: { libraryId: string; file: File }) => api.uploadDocumentFile(libraryId, file),
    onSuccess: () => {
      toast.success("Upload file thành công");
      queryClient.invalidateQueries({ queryKey: ["document-files", selectedLibrary?.id] });
      queryClient.invalidateQueries({ queryKey: ["document-libraries"] });
      closeDialog();
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const deleteFileMutation = useMutation({
    mutationFn: ({ libraryId, fileId }: { libraryId: string; fileId: string }) =>
      api.deleteDocumentFile(libraryId, fileId),
    onSuccess: () => {
      toast.success("Đã xóa file");
      queryClient.invalidateQueries({ queryKey: ["document-files", expandedLibrary] });
      queryClient.invalidateQueries({ queryKey: ["document-libraries"] });
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const queryMutation = useMutation({
    mutationFn: ({ libraryId, query }: { libraryId: string; query: string }) =>
      api.queryDocumentLibrary(libraryId, { query, top_k: 5 }),
    onSuccess: (res) => {
      setQueryResult(res.context);
    },
    onError: (err: Error) => toast.error(err.message),
  });

  // Dialog handlers
  const openCreateDialog = () => {
    setFormData({ name: "", description: "" });
    setDialogMode("create");
  };

  const openUploadDialog = (library: DocumentLibrary) => {
    setSelectedLibrary(library);
    setUploadFile(null);
    setDialogMode("upload");
  };

  const openQueryDialog = (library: DocumentLibrary) => {
    setSelectedLibrary(library);
    setQueryText("");
    setQueryResult(null);
    setDialogMode("query");
  };

  const closeDialog = useCallback(() => {
    setDialogMode(null);
    setSelectedLibrary(null);
    setFormData({ name: "", description: "" });
    setUploadFile(null);
    setQueryText("");
    setQueryResult(null);
  }, []);

  const toggleExpand = (libraryId: string) => {
    setExpandedLibrary((prev) => (prev === libraryId ? null : libraryId));
  };

  // Stats
  const stats = useMemo(() => {
    if (!libraries) return { total: 0, files: 0, ready: 0, processing: 0 };
    let files = 0;
    let ready = 0;
    let processing = 0;
    libraries.forEach((lib) => {
      if (lib.files) files += lib.files.length;
      if (lib.graph_status === "ready") ready++;
      if (lib.graph_status === "processing") processing++;
    });
    return { total: libraries.length, files, ready, processing };
  }, [libraries]);

  if (isLoading) {
    return (
      <div className="space-y-8 animate-in fade-in">
        <div>
          <div className="h-10 w-64 bg-muted rounded animate-pulse mb-2" />
          <div className="h-6 w-96 bg-muted rounded animate-pulse" />
        </div>
        <GridSkeleton columns={4} rows={1} />
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-in slide-in-from-bottom">
      <PageHeader
        title="Thư viện tài liệu"
        description="Quản lý tài liệu và sử dụng GraphRAG để tìm kiếm thông tin"
        breadcrumbs={[{ label: "Dashboard", href: "/dashboard" }, { label: "Tài liệu" }]}
        actions={
          <div className="flex gap-2">
            <Button variant="outline" onClick={() => refetch()}>
              <RefreshCw className="h-4 w-4 mr-2" />
              Làm mới
            </Button>
            <Button onClick={openCreateDialog}>
              <Plus className="mr-2 h-4 w-4" />
              Tạo thư viện
            </Button>
          </div>
        }
      />

      {/* Stats Cards */}
      <div className="grid gap-6 md:grid-cols-4">
        <StatsCard title="Tổng thư viện" value={stats.total} icon={FolderOpen} description="Thư viện tài liệu" />
        <StatsCard title="Tổng file" value={stats.files} icon={FileText} description="Tất cả file đã upload" />
        <StatsCard title="Sẵn sàng" value={stats.ready} icon={CheckCircle} description="Đã index xong" />
        <StatsCard title="Đang xử lý" value={stats.processing} icon={Clock} description="Đang index" />
      </div>

      {/* Libraries List */}
      <div className="space-y-4">
        {libraries?.length === 0 && (
          <Card>
            <CardContent className="flex flex-col items-center justify-center py-12">
              <FolderOpen className="h-12 w-12 text-muted-foreground mb-4" />
              <h3 className="text-lg font-semibold mb-2">Chưa có thư viện nào</h3>
              <p className="text-muted-foreground mb-4">Tạo thư viện đầu tiên để bắt đầu upload tài liệu</p>
              <Button onClick={openCreateDialog}>
                <Plus className="mr-2 h-4 w-4" />
                Tạo thư viện
              </Button>
            </CardContent>
          </Card>
        )}

        {libraries?.map((library) => (
          <Card key={library.id} className="overflow-hidden">
            <CardHeader className="cursor-pointer" onClick={() => toggleExpand(library.id)}>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <FolderOpen className="h-5 w-5 text-primary" />
                  <div>
                    <CardTitle className="text-lg">{library.name}</CardTitle>
                    {library.description && (
                      <CardDescription className="mt-1">{library.description}</CardDescription>
                    )}
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  {getStatusBadge(library.graph_status)}
                  <Badge variant="outline">{library.files?.length || 0} files</Badge>
                  <div className="text-sm text-muted-foreground">
                    {library.created_at && format(new Date(library.created_at), "dd/MM/yyyy")}
                  </div>
                  <DropdownMenu>
                    <DropdownMenuTrigger asChild onClick={(e) => e.stopPropagation()}>
                      <Button variant="ghost" size="icon">
                        <MoreVertical className="h-4 w-4" />
                      </Button>
                    </DropdownMenuTrigger>
                    <DropdownMenuContent align="end">
                      <DropdownMenuLabel>Thao tác</DropdownMenuLabel>
                      <DropdownMenuSeparator />
                      <DropdownMenuItem onClick={() => openUploadDialog(library)}>
                        <Upload className="mr-2 h-4 w-4" />
                        Upload file
                      </DropdownMenuItem>
                      <DropdownMenuItem onClick={() => openQueryDialog(library)}>
                        <MessageSquare className="mr-2 h-4 w-4" />
                        Tìm kiếm
                      </DropdownMenuItem>
                      <DropdownMenuSeparator />
                      <DropdownMenuItem
                        onClick={() => deleteMutation.mutate(library.id)}
                        className="text-destructive"
                      >
                        <Trash2 className="mr-2 h-4 w-4" />
                        Xóa thư viện
                      </DropdownMenuItem>
                    </DropdownMenuContent>
                  </DropdownMenu>
                  {expandedLibrary === library.id ? (
                    <ChevronUp className="h-5 w-5 text-muted-foreground" />
                  ) : (
                    <ChevronDown className="h-5 w-5 text-muted-foreground" />
                  )}
                </div>
              </div>
              {library.graph_error && (
                <Alert variant="destructive" className="mt-3">
                  <AlertCircle className="h-4 w-4" />
                  <AlertDescription>{library.graph_error}</AlertDescription>
                </Alert>
              )}
            </CardHeader>

            {expandedLibrary === library.id && (
              <CardContent className="border-t bg-muted/30 pt-4">
                <div className="flex items-center justify-between mb-4">
                  <h4 className="font-medium">Danh sách file</h4>
                  <Button size="sm" variant="outline" onClick={() => openUploadDialog(library)}>
                    <Upload className="h-4 w-4 mr-2" />
                    Upload
                  </Button>
                </div>

                {libraryFiles?.length === 0 && (
                  <div className="text-center text-muted-foreground py-8">
                    Chưa có file nào. Nhấn "Upload" để thêm tài liệu.
                  </div>
                )}

                <div className="space-y-2">
                  {libraryFiles?.map((file) => (
                    <div
                      key={file.id}
                      className="flex items-center justify-between p-3 border rounded-lg bg-background"
                    >
                      <div className="flex items-center gap-3">
                        <FileText className="h-5 w-5 text-muted-foreground" />
                        <div>
                          <div className="font-medium">{file.file_name}</div>
                          <div className="text-sm text-muted-foreground">
                            {formatFileSize(file.file_size)} • {file.file_type}
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center gap-3">
                        {getStatusBadge(file.processing_status)}
                        {file.processing_error && (
                          <span className="text-xs text-destructive max-w-[200px] truncate" title={file.processing_error}>
                            {file.processing_error}
                          </span>
                        )}
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => deleteFileMutation.mutate({ libraryId: library.id, fileId: file.id })}
                        >
                          <Trash2 className="h-4 w-4 text-destructive" />
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            )}
          </Card>
        ))}
      </div>

      {/* Create Library Dialog */}
      <Dialog open={dialogMode === "create"} onOpenChange={(open) => !open && closeDialog()}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Tạo thư viện mới</DialogTitle>
            <DialogDescription>Nhập thông tin cho thư viện tài liệu mới</DialogDescription>
          </DialogHeader>
          <div className="space-y-4 py-4">
            <div className="space-y-2">
              <Label htmlFor="name">Tên thư viện</Label>
              <Input
                id="name"
                value={formData.name}
                onChange={(e) => setFormData((prev) => ({ ...prev, name: e.target.value }))}
                placeholder="VD: Tài liệu Vật lý 10"
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="description">Mô tả (tùy chọn)</Label>
              <Textarea
                id="description"
                value={formData.description}
                onChange={(e) => setFormData((prev) => ({ ...prev, description: e.target.value }))}
                placeholder="Mô tả ngắn về nội dung thư viện"
                rows={3}
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={closeDialog}>
              Hủy
            </Button>
            <Button
              onClick={() => createMutation.mutate(formData)}
              disabled={!formData.name || createMutation.isPending}
            >
              {createMutation.isPending && <Loader2 className="h-4 w-4 mr-2 animate-spin" />}
              Tạo thư viện
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Upload File Dialog */}
      <Dialog open={dialogMode === "upload"} onOpenChange={(open) => !open && closeDialog()}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Upload file</DialogTitle>
            <DialogDescription>
              Upload tài liệu vào thư viện "{selectedLibrary?.name}"
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4 py-4">
            <div className="space-y-2">
              <Label>Chọn file</Label>
              <div className="border-2 border-dashed rounded-lg p-6 text-center">
                <input
                  type="file"
                  id="file-upload"
                  className="hidden"
                  accept=".pdf,.doc,.docx,.txt,.md"
                  onChange={(e) => setUploadFile(e.target.files?.[0] || null)}
                />
                <label htmlFor="file-upload" className="cursor-pointer">
                  <Upload className="h-8 w-8 mx-auto mb-2 text-muted-foreground" />
                  <p className="text-sm text-muted-foreground">
                    Nhấn để chọn file hoặc kéo thả vào đây
                  </p>
                  <p className="text-xs text-muted-foreground mt-1">
                    Hỗ trợ: PDF, DOC, DOCX, TXT, MD
                  </p>
                </label>
              </div>
              {uploadFile && (
                <div className="flex items-center justify-between p-3 border rounded-lg bg-muted/50">
                  <div className="flex items-center gap-2">
                    <FileText className="h-5 w-5" />
                    <span className="font-medium">{uploadFile.name}</span>
                    <span className="text-sm text-muted-foreground">
                      ({formatFileSize(uploadFile.size)})
                    </span>
                  </div>
                  <Button variant="ghost" size="icon" onClick={() => setUploadFile(null)}>
                    <X className="h-4 w-4" />
                  </Button>
                </div>
              )}
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={closeDialog}>
              Hủy
            </Button>
            <Button
              onClick={() => {
                if (selectedLibrary && uploadFile) {
                  uploadMutation.mutate({ libraryId: selectedLibrary.id, file: uploadFile });
                }
              }}
              disabled={!uploadFile || uploadMutation.isPending}
            >
              {uploadMutation.isPending && <Loader2 className="h-4 w-4 mr-2 animate-spin" />}
              Upload
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Query Dialog */}
      <Dialog open={dialogMode === "query"} onOpenChange={(open) => !open && closeDialog()}>
        <DialogContent className="max-w-2xl">
          <DialogHeader>
            <DialogTitle>Tìm kiếm trong thư viện</DialogTitle>
            <DialogDescription>
              Tìm kiếm thông tin trong "{selectedLibrary?.name}" bằng GraphRAG
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4 py-4">
            <div className="space-y-2">
              <Label>Câu hỏi / Từ khóa</Label>
              <Textarea
                value={queryText}
                onChange={(e) => setQueryText(e.target.value)}
                placeholder="Nhập câu hỏi hoặc từ khóa cần tìm..."
                rows={3}
              />
            </div>
            <Button
              onClick={() => {
                if (selectedLibrary && queryText) {
                  queryMutation.mutate({ libraryId: selectedLibrary.id, query: queryText });
                }
              }}
              disabled={!queryText || queryMutation.isPending}
            >
              {queryMutation.isPending && <Loader2 className="h-4 w-4 mr-2 animate-spin" />}
              <Search className="h-4 w-4 mr-2" />
              Tìm kiếm
            </Button>

            {queryResult && (
              <div className="space-y-2">
                <Label>Kết quả</Label>
                <div className="p-4 border rounded-lg bg-muted/50 max-h-[300px] overflow-y-auto">
                  <p className="whitespace-pre-wrap text-sm">{queryResult}</p>
                </div>
              </div>
            )}
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={closeDialog}>
              Đóng
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
