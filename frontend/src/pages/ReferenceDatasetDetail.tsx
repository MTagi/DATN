import { useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { UploadCloud, Trash2, Save, ArrowLeft, FileText, Search } from "lucide-react";
import { PageHeader } from "@/components/patterns";
import { StatsCard, GridSkeleton } from "@/components/data-viz";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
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
import { toast } from "sonner";
import { api } from "@/lib/api";
import { DocumentLibrary, DocumentFile } from "@/types";

type ReferenceDatasetDetailProps = {
  libraryId?: string;
  embedded?: boolean;
  showInfoForm?: boolean;
  showSearch?: boolean;
  onClose?: () => void;
};

export default function ReferenceDatasetDetail({
  libraryId,
  embedded = false,
  showInfoForm = true,
  showSearch = true,
  onClose,
}: ReferenceDatasetDetailProps) {
  const routeParams = useParams<{ id: string }>();
  const id = libraryId || routeParams.id;
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const handleClose = () => {
    if (onClose) {
      onClose();
      return;
    }
    navigate("/reference-datasets");
  };

  const { data: dataset, isLoading } = useQuery<DocumentLibrary>({
    queryKey: ["reference-dataset", id],
    queryFn: () => api.getDocumentLibrary(id!),
    enabled: !!id,
  });

  const { data: files, refetch: refetchFiles } = useQuery<DocumentFile[]>({
    queryKey: ["reference-files", id],
    queryFn: () => api.getDocumentFiles(id!),
    enabled: !!id,
  });

  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [query, setQuery] = useState("");
  const [topK, setTopK] = useState(5);
  const [context, setContext] = useState<string | null>(null);

  useEffect(() => {
    if (dataset) {
      setName(dataset.name);
      setDescription(dataset.description || "");
    }
  }, [dataset]);

  const updateMutation = useMutation({
    mutationFn: () => api.updateDocumentLibrary(id!, { name, description }),
    onSuccess: (res) => {
      toast.success("Đã lưu thay đổi");
      queryClient.invalidateQueries({ queryKey: ["reference-dataset", id] });
      setName(res.name);
      setDescription(res.description || "");
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const uploadMutation = useMutation({
    mutationFn: async (file: File) => api.uploadDocumentFile(id!, file),
    onSuccess: () => {
      toast.success("Đã upload file thành công");
      refetchFiles();
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const deleteFileMutation = useMutation({
    mutationFn: (fileId: string) => api.deleteDocumentFile(id!, fileId),
    onSuccess: () => {
      toast.success("Đã xóa file");
      refetchFiles();
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const searchMutation = useMutation({
    mutationFn: () => api.queryDocumentLibrary(id!, { query, top_k: topK }),
    onSuccess: (res) => {
      setContext(res.context);
      toast.success("Đã lấy kết quả từ thư viện");
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const disabled = !name.trim();

  if (isLoading || !dataset) {
    return (
      <div className="space-y-8 animate-in fade-in">
        <div>
          <div className="h-10 w-64 bg-muted rounded animate-pulse mb-2" />
          <div className="h-6 w-96 bg-muted rounded animate-pulse" />
        </div>
        <GridSkeleton columns={3} rows={1} />
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-in slide-in-bottom">
      <PageHeader
        title={dataset.name}
        description="Quản lý tài liệu tham khảo cho RAG"
        breadcrumbs={
          embedded
            ? undefined
            : [
                { label: "Datasets", href: "/reference-datasets" },
                { label: dataset.name },
              ]
        }
        actions={
          <div className="flex gap-2">
            <Button variant="outline" size="sm" onClick={handleClose}>
              <ArrowLeft className="mr-2 h-4 w-4" />
              {embedded ? "Đóng" : "Quay lại"}
            </Button>
          </div>
        }
      />

      <div className="grid gap-6 md:grid-cols-2">
        <StatsCard title="Tổng files" value={files?.length || 0} icon={FileText} description="Tài liệu đã upload" />
        <StatsCard
          title="Dung lượng"
          value={`${((files?.reduce((sum, f) => sum + f.file_size, 0) || 0) / 1024 / 1024).toFixed(2)} MB`}
          icon={FileText}
          description="Tổng dung lượng"
        />
      </div>

      {showInfoForm && (
        <Card>
          <CardHeader>
            <CardTitle>Thông tin Dataset</CardTitle>
            <CardDescription>
              Chỉnh sửa thông tin cơ bản của dataset
            </CardDescription>
          </CardHeader>
          <CardContent>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                updateMutation.mutate();
              }}
              className="space-y-6"
            >
              <div className="space-y-2">
                <Label htmlFor="name">
                  Tên dataset <span className="text-destructive">*</span>
                </Label>
                <Input
                  id="name"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="description">Mô tả</Label>
                <Textarea
                  id="description"
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  rows={4}
                  placeholder="Mô tả nội dung và mục đích sử dụng của dataset"
                />
              </div>

              <div className="flex justify-end gap-2 pt-4">
                <Button type="button" variant="outline" onClick={handleClose}>
                  Hủy
                </Button>
                <Button type="submit" disabled={disabled || updateMutation.isPending}>
                  <Save className="mr-2 h-4 w-4" />
                  Lưu thay đổi
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <FileText className="h-5 w-5" />
            Files ({files?.length || 0})
          </CardTitle>
          <CardDescription>
            Upload và quản lý các tài liệu tham khảo
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <input
              ref={fileInputRef}
              type="file"
              className="hidden"
              accept=".pdf,.txt,.doc,.docx"
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) uploadMutation.mutate(file);
              }}
            />
            <Button
              variant="outline"
              onClick={() => fileInputRef.current?.click()}
              disabled={uploadMutation.isPending}
            >
              <UploadCloud className="mr-2 h-4 w-4" />
              {uploadMutation.isPending ? "Đang upload..." : "Upload file"}
            </Button>

            <div className="space-y-3">
              {files && files.length > 0 ? (
                files.map((f) => (
                  <div key={f.id} className="flex items-center justify-between rounded-lg border p-4">
                    <div className="flex-1">
                      <div className="flex items-center gap-2">
                        <FileText className="h-4 w-4 text-muted-foreground" />
                        <p className="font-medium">{f.file_name}</p>
                      </div>
                      <div className="flex gap-3 mt-1 text-sm text-muted-foreground">
                        <Badge variant="outline">{f.file_type}</Badge>
                        <span>{(f.file_size / 1024).toFixed(1)} KB</span>
                      </div>
                    </div>
                    <AlertDialog>
                      <AlertDialogTrigger asChild>
                        <Button variant="ghost" size="sm">
                          <Trash2 className="h-4 w-4 text-destructive" />
                        </Button>
                      </AlertDialogTrigger>
                      <AlertDialogContent>
                        <AlertDialogHeader>
                          <AlertDialogTitle>Xác nhận xóa file</AlertDialogTitle>
                          <AlertDialogDescription>
                            Bạn có chắc muốn xóa file "{f.file_name}"?
                          </AlertDialogDescription>
                        </AlertDialogHeader>
                        <AlertDialogFooter>
                          <AlertDialogCancel>Hủy</AlertDialogCancel>
                          <AlertDialogAction
                            onClick={() => deleteFileMutation.mutate(f.id)}
                            className="bg-destructive text-destructive-foreground hover:bg-destructive/90"
                          >
                            Xóa
                          </AlertDialogAction>
                        </AlertDialogFooter>
                      </AlertDialogContent>
                    </AlertDialog>
                  </div>
                ))
              ) : (
                <div className="text-center text-muted-foreground py-8 border-2 border-dashed rounded-lg">
                  Chưa có file nào. Nhấn nút "Upload file" để thêm tài liệu.
                </div>
              )}
            </div>
          </div>
        </CardContent>
      </Card>

      {showSearch && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Search className="h-5 w-5" />
              RAG Search
            </CardTitle>
            <CardDescription>
              Truy vấn nội dung trong thư viện tài liệu
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-6">
              <div className="space-y-4">
                <div className="space-y-2">
                  <Label htmlFor="query">Nội dung tìm kiếm</Label>
                  <Textarea
                    id="query"
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    placeholder="Nhập câu hỏi hoặc mô tả để tìm kiếm trong thư viện"
                    rows={3}
                  />
                </div>

                <div className="flex items-center gap-4">
                  <div className="flex items-center gap-2">
                    <Label htmlFor="topk" className="whitespace-nowrap">Top K kết quả:</Label>
                    <Input
                      id="topk"
                      type="number"
                      min={1}
                      max={20}
                      value={topK}
                      onChange={(e) => setTopK(Number(e.target.value) || 5)}
                      className="w-24"
                    />
                  </div>
                  <Button
                    onClick={() => searchMutation.mutate()}
                    disabled={!query.trim() || searchMutation.isPending}
                  >
                    <Search className="mr-2 h-4 w-4" />
                    {searchMutation.isPending ? "Đang tìm..." : "Tìm kiếm"}
                  </Button>
                </div>
              </div>

              {context && (
                <div className="space-y-3 pt-4 border-t">
                  <h4 className="font-medium">Kết quả</h4>
                  <p className="text-sm whitespace-pre-line bg-muted rounded p-3">
                    {context}
                  </p>
                </div>
              )}

              {query && !context && !searchMutation.isPending && (
                <div className="text-center text-muted-foreground py-8">
                  Chưa có kết quả. Nhấn "Tìm kiếm" để bắt đầu.
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
