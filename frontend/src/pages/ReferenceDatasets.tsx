import React, { useMemo, useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { ColumnDef } from "@tanstack/react-table";
import { Plus, Database, Trash2, Eye, Calendar, FileText, Info, Pencil } from "lucide-react";
import { format } from "date-fns";

import { Button } from "@/components/ui/button";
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
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { api } from "@/lib/api";
import { DocumentLibrary } from "@/types";
import { toast } from "sonner";
import { PageHeader, DataTable } from "@/components/patterns";
import ReferenceDatasetDetail from "./ReferenceDatasetDetail";

export default function ReferenceDatasets() {
  const queryClient = useQueryClient();

  // Dialog state
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [isEditOpen, setIsEditOpen] = useState(false);
  const [editLibraryId, setEditLibraryId] = useState<string | null>(null);
  const [editName, setEditName] = useState("");
  const [editDescription, setEditDescription] = useState("");
  const [isDetailOpen, setIsDetailOpen] = useState(false);
  const [selectedLibraryId, setSelectedLibraryId] = useState<string | null>(null);

  const { data: datasets, isLoading } = useQuery<DocumentLibrary[]>({
    queryKey: ["reference-datasets"],
    queryFn: () => api.getDocumentLibraries({ limit: 100 }),
  });

  const createMutation = useMutation({
    mutationFn: () => api.createDocumentLibrary({ name, description }),
    onSuccess: (res) => {
      toast.success("Đã tạo dataset thành công");
      queryClient.invalidateQueries({ queryKey: ["reference-datasets"] });
      setIsDialogOpen(false);
      setName("");
      setDescription("");
      setSelectedLibraryId(res.id);
      setIsDetailOpen(true);
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.deleteDocumentLibrary(id),
    onSuccess: () => {
      toast.success("Đã xóa tài liệu");
      queryClient.invalidateQueries({ queryKey: ["reference-datasets"] });
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const updateMutation = useMutation({
    mutationFn: (payload: { id: string; name: string; description?: string }) =>
      api.updateDocumentLibrary(payload.id, { name: payload.name, description: payload.description }),
    onSuccess: () => {
      toast.success("Đã cập nhật tài liệu");
      queryClient.invalidateQueries({ queryKey: ["reference-datasets"] });
      setIsEditOpen(false);
      setEditLibraryId(null);
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const columns: ColumnDef<DocumentLibrary>[] = useMemo(
    () => [
      {
        accessorKey: "name",
        header: "Tên tài liệu",
        cell: ({ row }) => (
          <div>
            <div className="font-medium">{row.original.name}</div>
            {row.original.description && (
              <div className="text-sm text-muted-foreground line-clamp-1">{row.original.description}</div>
            )}
          </div>
        ),
      },
      {
        id: "file_count",
        header: "Số file",
        cell: ({ row }) => (
          <div className="flex items-center gap-1">
            <FileText className="h-4 w-4 text-muted-foreground" />
            <span>{row.original.files ? row.original.files.length : "—"}</span>
          </div>
        ),
      },
      {
        accessorKey: "created_at",
        header: "Ngày tạo",
        cell: ({ row }) => (
          <div className="flex items-center gap-1 text-sm text-muted-foreground">
            <Calendar className="h-4 w-4" />
            {row.original.created_at ? format(new Date(row.original.created_at), "dd/MM/yyyy") : "—"}
          </div>
        ),
      },
      {
        id: "actions",
        cell: ({ row }) => (
          <div className="flex items-center justify-end gap-2">
            <Button
              variant="outline"
              size="sm"
              onClick={() => {
                setSelectedLibraryId(row.original.id);
                setIsDetailOpen(true);
              }}
            >
              <Eye className="mr-2 h-4 w-4" />
              Xem chi tiết
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={() => {
                setEditLibraryId(row.original.id);
                setEditName(row.original.name);
                setEditDescription(row.original.description || "");
                setIsEditOpen(true);
              }}
            >
              <Pencil className="mr-2 h-4 w-4" />
              Chỉnh sửa
            </Button>
            <AlertDialog>
              <AlertDialogTrigger asChild>
                <Button variant="destructive" size="sm">
                  <Trash2 className="mr-2 h-4 w-4" />
                  Xóa
                </Button>
              </AlertDialogTrigger>
              <AlertDialogContent>
                <AlertDialogHeader>
                  <AlertDialogTitle>Xác nhận xóa bộ tài liệu</AlertDialogTitle>
                  <AlertDialogDescription>
                    Bạn có chắc muốn xóa "{row.original.name}"? Thao tác này không thể hoàn tác.
                  </AlertDialogDescription>
                </AlertDialogHeader>
                <AlertDialogFooter>
                  <AlertDialogCancel>Hủy</AlertDialogCancel>
                  <AlertDialogAction
                    onClick={() => deleteMutation.mutate(row.original.id)}
                    className="bg-destructive text-destructive-foreground hover:bg-destructive/90"
                  >
                    Xóa
                  </AlertDialogAction>
                </AlertDialogFooter>
              </AlertDialogContent>
            </AlertDialog>
          </div>
        ),
      },
    ],
    [deleteMutation]
  );

  if (isLoading) {
    return (
      <div className="space-y-8 animate-in fade-in">
        <div>
          <div className="h-10 w-64 bg-muted rounded animate-pulse mb-2" />
          <div className="h-6 w-96 bg-muted rounded animate-pulse" />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-in slide-in-bottom">
      <PageHeader
        title="Ngân hàng tham khảo"
        description="Quản lý tài liệu và dữ liệu tham khảo"
        breadcrumbs={[{ label: "Dashboard", href: "/dashboard" }, { label: "Tài liệu" }]}
        actions={
          <Button onClick={() => setIsDialogOpen(true)}>
            <Plus className="mr-2 h-4 w-4" />
            Thêm tài liệu
          </Button>
        }
      />

      <DataTable
        columns={columns}
        data={datasets || []}
        searchKey="name"
        searchPlaceholder="Tìm kiếm tài liệu..."
        emptyState={{
          icon: Database,
          title: "Chưa có tài liệu nào",
          description: "Thêm tài liệu tham khảo đầu tiên",
          action: {
            label: "Thêm tài liệu",
            onClick: () => setIsDialogOpen(true),
          },
        }}
      />

      {/* Create Dataset Dialog */}
      <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
        <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2">
              <FileText className="h-5 w-5" />
              Tạo bộ dữ liệu tham khảo
            </DialogTitle>
            <DialogDescription>
              Tạo dataset cho RAG khi sinh câu hỏi hoặc đề thi
            </DialogDescription>
          </DialogHeader>

          <Alert>
            <Info className="h-4 w-4" />
            <AlertDescription>
              Sau khi tạo dataset, bạn có thể upload các file tài liệu (PDF, TXT, DOCX) để hệ thống xử lý và sử dụng cho RAG.
            </AlertDescription>
          </Alert>

          <form
            onSubmit={(e: React.FormEvent) => {
              e.preventDefault();
              createMutation.mutate();
            }}
            className="space-y-6"
          >
            <div className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="name">
                  Tên dataset <span className="text-destructive">*</span>
                </Label>
                <Input
                  id="name"
                  value={name}
                  onChange={(e: React.ChangeEvent<HTMLInputElement>) => setName(e.target.value)}
                  placeholder="VD: Tài liệu Hóa học lớp 10"
                  required
                  autoFocus
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="description">Mô tả</Label>
                <Textarea
                  id="description"
                  value={description}
                  onChange={(e: React.ChangeEvent<HTMLTextAreaElement>) => setDescription(e.target.value)}
                  placeholder="Mô tả về nội dung và mục đích sử dụng của dataset"
                  rows={5}
                />
                <p className="text-xs text-muted-foreground">
                  Thêm mô tả chi tiết giúp bạn dễ dàng quản lý và sử dụng dataset sau này
                </p>
              </div>

              <div className="rounded-lg border p-4 bg-muted/50">
                <div className="space-y-2 text-sm">
                  <p className="font-medium">Lưu ý:</p>
                  <ul className="list-disc list-inside space-y-1 text-muted-foreground">
                    <li>Dataset sẽ được sử dụng cho RAG (Retrieval-Augmented Generation)</li>
                    <li>Hỗ trợ upload file PDF, TXT, DOCX</li>
                    <li>Sau khi upload, cần xử lý dataset để sử dụng</li>
                    <li>Có thể tìm kiếm và test RAG search trực tiếp trên dataset</li>
                  </ul>
                </div>
              </div>
            </div>

            <DialogFooter>
              <Button
                type="button"
                variant="outline"
                onClick={() => setIsDialogOpen(false)}
                disabled={createMutation.isPending}
              >
                Hủy
              </Button>
              <Button
                type="submit"
                disabled={createMutation.isPending || !name.trim()}
              >
                <Plus className="mr-2 h-4 w-4" />
                {createMutation.isPending ? "Đang tạo..." : "Tạo dataset"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Edit Dataset Dialog */}
      <Dialog
        open={isEditOpen}
        onOpenChange={(open) => {
          setIsEditOpen(open);
          if (!open) {
            setEditLibraryId(null);
            setEditName("");
            setEditDescription("");
          }
        }}
      >
        <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2">
              <Pencil className="h-5 w-5" />
              Chỉnh sửa bộ tài liệu
            </DialogTitle>
            <DialogDescription>
              Cập nhật tên và mô tả của bộ tài liệu tham khảo
            </DialogDescription>
          </DialogHeader>

          <form
            onSubmit={(e: React.FormEvent) => {
              e.preventDefault();
              if (!editLibraryId) return;
              updateMutation.mutate({
                id: editLibraryId,
                name: editName,
                description: editDescription,
              });
            }}
            className="space-y-6"
          >
            <div className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="edit-name">
                  Tên dataset <span className="text-destructive">*</span>
                </Label>
                <Input
                  id="edit-name"
                  value={editName}
                  onChange={(e: React.ChangeEvent<HTMLInputElement>) => setEditName(e.target.value)}
                  placeholder="VD: Tài liệu Hóa học lớp 10"
                  required
                  autoFocus
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="edit-description">Mô tả</Label>
                <Textarea
                  id="edit-description"
                  value={editDescription}
                  onChange={(e: React.ChangeEvent<HTMLTextAreaElement>) => setEditDescription(e.target.value)}
                  placeholder="Mô tả về nội dung và mục đích sử dụng của dataset"
                  rows={5}
                />
              </div>
            </div>

            <DialogFooter>
              <Button
                type="button"
                variant="outline"
                onClick={() => setIsEditOpen(false)}
                disabled={updateMutation.isPending}
              >
                Hủy
              </Button>
              <Button
                type="submit"
                disabled={updateMutation.isPending || !editName.trim() || !editLibraryId}
              >
                {updateMutation.isPending ? "Đang lưu..." : "Lưu thay đổi"}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Detail Dialog */}
      <Dialog
        open={isDetailOpen}
        onOpenChange={(open) => {
          setIsDetailOpen(open);
          if (!open) setSelectedLibraryId(null);
        }}
      >
        <DialogContent className="max-w-4xl max-h-[80vh] overflow-y-auto p-0">
          <DialogHeader className="sr-only">
            <DialogTitle>Chi tiết bộ tài liệu</DialogTitle>
            <DialogDescription>Danh sách file và thao tác quản lý trong thư viện</DialogDescription>
          </DialogHeader>
          {selectedLibraryId && (
            <div className="p-6">
              <ReferenceDatasetDetail
                libraryId={selectedLibraryId}
                embedded
                showInfoForm={false}
                showSearch={false}
                onClose={() => setIsDetailOpen(false)}
              />
            </div>
          )}
        </DialogContent>
      </Dialog>
    </div>
  );
}
