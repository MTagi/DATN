import { useMemo, useState, useCallback } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { ColumnDef } from "@tanstack/react-table";
import {
  Plus,
  UserCog,
  Trash2,
  MoreVertical,
  Calendar,
  Mail,
  Shield,
  UserCheck,
  UserX,
  Key,
  Activity,
  Users,
  Search,
  RefreshCw,
  CheckSquare,
  Loader2,
} from "lucide-react";
import { format } from "date-fns";

import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Label } from "@/components/ui/label";
import { Checkbox } from "@/components/ui/checkbox";
import { api } from "@/lib/api";
import { AdminManagedUser, AdminUserListResponse } from "@/types";
import { toast } from "sonner";
import { DataTable } from "@/components/patterns";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ScrollArea } from "@/components/ui/scroll-area";

type DialogMode = "create" | "edit" | "password" | "activity" | null;

export default function UserManagement() {
  const queryClient = useQueryClient();

  // Filters & Pagination
  const [page, setPage] = useState(1);
  const [pageSize] = useState(20);
  const [search, setSearch] = useState("");
  const [searchInput, setSearchInput] = useState("");
  const [roleFilter, setRoleFilter] = useState<string>("all");
  const [statusFilter, setStatusFilter] = useState<string>("all");
  const [sortBy, setSortBy] = useState("created_at");
  const [sortOrder, setSortOrder] = useState<"asc" | "desc">("desc");

  // Selection for bulk operations
  const [selectedIds, setSelectedIds] = useState<string[]>([]);

  // Dialog state
  const [dialogMode, setDialogMode] = useState<DialogMode>(null);
  const [selectedUser, setSelectedUser] = useState<AdminManagedUser | null>(null);

  // Form state for create/edit
  const [formData, setFormData] = useState({
    email: "",
    password: "",
    full_name: "",
    role: "teacher",
  });
  const [newPassword, setNewPassword] = useState("");

  // User Activity
  const [activityData, setActivityData] = useState<any[]>([]);

  // Fetch users with server-side pagination & filters
  const { data, isLoading, refetch } = useQuery<AdminUserListResponse>({
    queryKey: ["admin-users", page, pageSize, search, roleFilter, statusFilter, sortBy, sortOrder],
    queryFn: () =>
      api.getAdminUsers({
        page,
        page_size: pageSize,
        search: search || undefined,
        role: roleFilter !== "all" ? roleFilter : undefined,
        is_active: statusFilter === "all" ? undefined : statusFilter === "active",
        sort_by: sortBy,
        sort_order: sortOrder,
      }),
  });

  // Mutations
  const createUserMutation = useMutation({
    mutationFn: (payload: { email: string; password: string; full_name: string; role?: string }) =>
      api.createAdminUser(payload),
    onSuccess: () => {
      toast.success("Tạo người dùng thành công");
      queryClient.invalidateQueries({ queryKey: ["admin-users"] });
      closeDialog();
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const updateUserMutation = useMutation({
    mutationFn: ({ id, payload }: { id: string; payload: { email?: string; full_name?: string; role?: string; is_active?: boolean } }) =>
      api.updateAdminUser(id, payload),
    onSuccess: () => {
      toast.success("Cập nhật thành công");
      queryClient.invalidateQueries({ queryKey: ["admin-users"] });
      closeDialog();
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const activateMutation = useMutation({
    mutationFn: (id: string) => api.activateUser(id),
    onSuccess: () => {
      toast.success("Đã kích hoạt người dùng");
      queryClient.invalidateQueries({ queryKey: ["admin-users"] });
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const deactivateMutation = useMutation({
    mutationFn: (id: string) => api.deactivateUser(id),
    onSuccess: () => {
      toast.success("Đã vô hiệu hóa người dùng");
      queryClient.invalidateQueries({ queryKey: ["admin-users"] });
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const deleteMutation = useMutation({
    mutationFn: ({ id, hard }: { id: string; hard: boolean }) => api.deleteAdminUser(id, hard),
    onSuccess: (_, { hard }) => {
      toast.success(hard ? "Đã xóa vĩnh viễn người dùng" : "Đã vô hiệu hóa người dùng");
      queryClient.invalidateQueries({ queryKey: ["admin-users"] });
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const resetPasswordMutation = useMutation({
    mutationFn: ({ id, password }: { id: string; password: string }) => api.resetUserPassword(id, password),
    onSuccess: () => {
      toast.success("Đã reset mật khẩu");
      closeDialog();
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const bulkActivateMutation = useMutation({
    mutationFn: (ids: string[]) => api.bulkActivateUsers(ids),
    onSuccess: (res) => {
      toast.success(`Đã kích hoạt ${res.updated_count} người dùng`);
      queryClient.invalidateQueries({ queryKey: ["admin-users"] });
      setSelectedIds([]);
    },
    onError: (err: Error) => toast.error(err.message),
  });

  const bulkDeactivateMutation = useMutation({
    mutationFn: (ids: string[]) => api.bulkDeactivateUsers(ids),
    onSuccess: (res) => {
      toast.success(`Đã vô hiệu hóa ${res.updated_count} người dùng`);
      queryClient.invalidateQueries({ queryKey: ["admin-users"] });
      setSelectedIds([]);
    },
    onError: (err: Error) => toast.error(err.message),
  });

  // Dialog handlers
  const openCreateDialog = () => {
    setFormData({ email: "", password: "", full_name: "", role: "teacher" });
    setDialogMode("create");
  };

  const openEditDialog = (user: AdminManagedUser) => {
    setSelectedUser(user);
    setFormData({
      email: user.email,
      password: "",
      full_name: user.full_name || "",
      role: user.role,
    });
    setDialogMode("edit");
  };

  const openPasswordDialog = (user: AdminManagedUser) => {
    setSelectedUser(user);
    setNewPassword("");
    setDialogMode("password");
  };

  const openActivityDialog = async (user: AdminManagedUser) => {
    setSelectedUser(user);
    setActivityData([]);
    setDialogMode("activity");
    try {
      const res = await api.getUserActivity(user.id, 50);
      setActivityData(res.activities || []);
    } catch (e: any) {
      toast.error(e.message);
    }
  };

  const closeDialog = useCallback(() => {
    setDialogMode(null);
    setSelectedUser(null);
    setFormData({ email: "", password: "", full_name: "", role: "teacher" });
    setNewPassword("");
  }, []);

  // Search handler
  const handleSearch = () => {
    setPage(1);
    setSearch(searchInput);
  };

  // Selection handlers
  const toggleSelectAll = () => {
    if (!data?.users) return;
    if (selectedIds.length === data.users.length) {
      setSelectedIds([]);
    } else {
      setSelectedIds(data.users.map((u) => u.id));
    }
  };

  const toggleSelect = (id: string) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((i) => i !== id) : [...prev, id]
    );
  };

  // Table columns
  const columns: ColumnDef<AdminManagedUser>[] = useMemo(
    () => [
      {
        id: "select",
        header: () => (
          <Checkbox
            checked={data?.users && selectedIds.length === data.users.length && data.users.length > 0}
            onCheckedChange={toggleSelectAll}
          />
        ),
        cell: ({ row }) => (
          <Checkbox
            checked={selectedIds.includes(row.original.id)}
            onCheckedChange={() => toggleSelect(row.original.id)}
          />
        ),
        enableSorting: false,
      },
      {
        accessorKey: "full_name",
        header: "Người dùng",
        cell: ({ row }) => (
          <div>
            <div className="font-medium">{row.original.full_name || "—"}</div>
            <div className="flex items-center gap-1 text-sm text-muted-foreground">
              <Mail className="h-3 w-3" />
              {row.original.email}
            </div>
          </div>
        ),
      },
      {
        accessorKey: "role",
        header: "Vai trò",
        cell: ({ row }) => {
          const role = row.original.role;
          return (
            <Badge variant={role === "admin" ? "destructive" : "default"}>
              {role === "admin" ? "Admin" : "Giáo viên"}
            </Badge>
          );
        },
      },
      {
        accessorKey: "statistics",
        header: "Thống kê",
        cell: ({ row }) => (
          <div className="text-sm space-y-1">
            <div>{row.original.question_count} câu hỏi</div>
            <div>{row.original.exam_count} đề thi</div>
            <div>{row.original.library_count} thư viện</div>
          </div>
        ),
      },
      {
        accessorKey: "is_active",
        header: "Trạng thái",
        cell: ({ row }) => (
          <Badge variant={row.original.is_active ? "default" : "secondary"} className={row.original.is_active ? "bg-green-500" : ""}>
            {row.original.is_active ? "Hoạt động" : "Vô hiệu"}
          </Badge>
        ),
      },
      {
        accessorKey: "last_login",
        header: "Đăng nhập cuối",
        cell: ({ row }) => (
          <div className="text-sm text-muted-foreground">
            {row.original.last_login
              ? format(new Date(row.original.last_login), "dd/MM/yyyy HH:mm")
              : "Chưa đăng nhập"}
          </div>
        ),
      },
      {
        accessorKey: "created_at",
        header: "Ngày tạo",
        cell: ({ row }) => (
          <div className="flex items-center gap-1 text-sm text-muted-foreground">
            <Calendar className="h-4 w-4" />
            {format(new Date(row.original.created_at), "dd/MM/yyyy")}
          </div>
        ),
      },
      {
        id: "actions",
        cell: ({ row }) => (
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="ghost" size="icon">
                <MoreVertical className="h-4 w-4" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              <DropdownMenuLabel>Thao tác</DropdownMenuLabel>
              <DropdownMenuSeparator />
              <DropdownMenuItem onClick={() => openEditDialog(row.original)}>
                <UserCog className="mr-2 h-4 w-4" />
                Chỉnh sửa
              </DropdownMenuItem>
              <DropdownMenuItem onClick={() => openPasswordDialog(row.original)}>
                <Key className="mr-2 h-4 w-4" />
                Reset mật khẩu
              </DropdownMenuItem>
              <DropdownMenuItem onClick={() => openActivityDialog(row.original)}>
                <Activity className="mr-2 h-4 w-4" />
                Xem hoạt động
              </DropdownMenuItem>
              <DropdownMenuSeparator />
              {row.original.is_active ? (
                <DropdownMenuItem
                  onClick={() => deactivateMutation.mutate(row.original.id)}
                  className="text-yellow-600"
                >
                  <UserX className="mr-2 h-4 w-4" />
                  Vô hiệu hóa
                </DropdownMenuItem>
              ) : (
                <DropdownMenuItem
                  onClick={() => activateMutation.mutate(row.original.id)}
                  className="text-green-600"
                >
                  <UserCheck className="mr-2 h-4 w-4" />
                  Kích hoạt
                </DropdownMenuItem>
              )}
              <DropdownMenuItem
                onClick={() => deleteMutation.mutate({ id: row.original.id, hard: true })}
                className="text-destructive focus:text-destructive"
              >
                <Trash2 className="mr-2 h-4 w-4" />
                Xóa vĩnh viễn
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        ),
      },
    ],
    [selectedIds, data?.users, activateMutation, deactivateMutation, deleteMutation]
  );

  // Stats from response
  const stats = useMemo(() => {
    if (!data) return { total: 0, teachers: 0, admins: 0, active: 0 };
    return {
      total: data.total,
      teachers: data.users.filter((u) => u.role === "teacher").length,
      admins: data.users.filter((u) => u.role === "admin").length,
      active: data.users.filter((u) => u.is_active).length,
    };
  }, [data]);

  if (isLoading && !data) {
    return (
      <div className="space-y-6">
        <div>
          <div className="h-8 w-64 bg-muted rounded-lg animate-pulse mb-2" />
          <div className="h-5 w-96 bg-muted rounded-lg animate-pulse" />
        </div>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[...Array(4)].map((_, i) => (
            <Card key={i} className="border-0 shadow-sm">
              <CardContent className="p-4">
                <div className="h-20 bg-muted rounded-lg animate-pulse" />
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <div className="p-2 rounded-xl bg-gradient-to-br from-indigo-500 to-primary text-white">
              <Users className="h-5 w-5" />
            </div>
            Quản lý người dùng
          </h1>
          <p className="text-muted-foreground mt-1">
            Quản lý tài khoản và phân quyền người dùng trong hệ thống
          </p>
        </div>
        <Button onClick={openCreateDialog} className="shadow-sm">
          <Plus className="mr-2 h-4 w-4" />
          Thêm người dùng
        </Button>
      </div>

      {/* Stats Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card className="border-0 shadow-sm bg-gradient-to-br from-blue-50 to-white dark:from-blue-950/30 dark:to-card">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-muted-foreground uppercase tracking-wider">Tổng người dùng</p>
                <p className="text-2xl font-bold text-blue-600 mt-1">{stats.total}</p>
                <p className="text-xs text-muted-foreground">Trong hệ thống</p>
              </div>
              <div className="h-10 w-10 rounded-lg bg-blue-500/10 flex items-center justify-center">
                <Users className="h-5 w-5 text-blue-600" />
              </div>
            </div>
          </CardContent>
        </Card>
        <Card className="border-0 shadow-sm bg-gradient-to-br from-emerald-50 to-white dark:from-emerald-950/30 dark:to-card">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-muted-foreground uppercase tracking-wider">Giáo viên</p>
                <p className="text-2xl font-bold text-emerald-600 mt-1">{stats.teachers}</p>
                <p className="text-xs text-muted-foreground">Tài khoản teacher</p>
              </div>
              <div className="h-10 w-10 rounded-lg bg-emerald-500/10 flex items-center justify-center">
                <UserCog className="h-5 w-5 text-emerald-600" />
              </div>
            </div>
          </CardContent>
        </Card>
        <Card className="border-0 shadow-sm bg-gradient-to-br from-violet-50 to-white dark:from-violet-950/30 dark:to-card">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-muted-foreground uppercase tracking-wider">Admin</p>
                <p className="text-2xl font-bold text-violet-600 mt-1">{stats.admins}</p>
                <p className="text-xs text-muted-foreground">Quản trị viên</p>
              </div>
              <div className="h-10 w-10 rounded-lg bg-violet-500/10 flex items-center justify-center">
                <Shield className="h-5 w-5 text-violet-600" />
              </div>
            </div>
          </CardContent>
        </Card>
        <Card className="border-0 shadow-sm bg-gradient-to-br from-amber-50 to-white dark:from-amber-950/30 dark:to-card">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-muted-foreground uppercase tracking-wider">Đang hoạt động</p>
                <p className="text-2xl font-bold text-amber-600 mt-1">{stats.active}</p>
                <p className="text-xs text-muted-foreground">
                  {data?.users?.length ? Math.round((stats.active / data.users.length) * 100) : 0}% active
                </p>
              </div>
              <div className="h-10 w-10 rounded-lg bg-amber-500/10 flex items-center justify-center">
                <UserCheck className="h-5 w-5 text-amber-600" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Filters */}
      <Card className="border-0 shadow-sm">
        <CardHeader className="border-b bg-muted/30 pb-4">
          <CardTitle className="flex items-center gap-2 text-base">
            <Search className="h-4 w-4 text-primary" />
            Bộ lọc và tìm kiếm
          </CardTitle>
        </CardHeader>
        <CardContent className="p-4">
          <div className="flex flex-wrap gap-4 items-end">
            <div className="flex-1 min-w-[200px]">
              <Label className="mb-2 block text-sm">Tìm kiếm</Label>
              <div className="flex gap-2">
                <Input
                  placeholder="Email hoặc tên..."
                  value={searchInput}
                  onChange={(e) => setSearchInput(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && handleSearch()}
                  className="flex-1"
                />
                <Button variant="secondary" onClick={handleSearch} className="px-3">
                  <Search className="h-4 w-4" />
                </Button>
              </div>
            </div>

            <div className="w-[140px]">
              <Label className="mb-2 block text-sm">Vai trò</Label>
              <Select value={roleFilter} onValueChange={(v) => { setRoleFilter(v); setPage(1); }}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">Tất cả</SelectItem>
                  <SelectItem value="teacher">Giáo viên</SelectItem>
                  <SelectItem value="admin">Admin</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="w-[140px]">
              <Label className="mb-2 block text-sm">Trạng thái</Label>
              <Select value={statusFilter} onValueChange={(v) => { setStatusFilter(v); setPage(1); }}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">Tất cả</SelectItem>
                  <SelectItem value="active">Hoạt động</SelectItem>
                  <SelectItem value="inactive">Vô hiệu</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="w-[140px]">
              <Label className="mb-2 block text-sm">Sắp xếp</Label>
              <Select value={sortBy} onValueChange={(v) => { setSortBy(v); setPage(1); }}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="created_at">Ngày tạo</SelectItem>
                  <SelectItem value="email">Email</SelectItem>
                  <SelectItem value="full_name">Tên</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <Button variant="outline" onClick={() => refetch()}>
              <RefreshCw className="h-4 w-4 mr-2" />
              Làm mới
            </Button>
          </div>

          {/* Bulk Actions */}
          {selectedIds.length > 0 && (
            <div className="mt-4 flex items-center gap-4 p-3 rounded-xl bg-primary/5 border border-primary/20">
              <CheckSquare className="h-5 w-5 text-primary" />
              <span className="text-sm font-medium">Đã chọn {selectedIds.length} người dùng</span>
              <div className="flex gap-2 ml-auto">
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => bulkActivateMutation.mutate(selectedIds)}
                  disabled={bulkActivateMutation.isPending}
                  className="text-emerald-600 hover:text-emerald-700"
                >
                  <UserCheck className="h-4 w-4 mr-1" />
                  Kích hoạt
                </Button>
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => bulkDeactivateMutation.mutate(selectedIds)}
                  disabled={bulkDeactivateMutation.isPending}
                  className="text-amber-600 hover:text-amber-700"
                >
                  <UserX className="h-4 w-4 mr-1" />
                  Vô hiệu
                </Button>
                <Button size="sm" variant="ghost" onClick={() => setSelectedIds([])}>
                  Bỏ chọn
                </Button>
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Users Table */}
      <Card className="border-0 shadow-sm">
        <CardHeader className="border-b bg-muted/30">
          <CardTitle className="flex items-center gap-2 text-base">
            <UserCog className="h-4 w-4 text-primary" />
            Danh sách người dùng
          </CardTitle>
        </CardHeader>
        <CardContent className="p-0">
          <DataTable
            columns={columns}
            data={data?.users || []}
            searchKey="full_name"
            searchPlaceholder="Tìm kiếm người dùng..."
            emptyState={{
              icon: UserCog,
              title: "Chưa có người dùng nào",
              description: "Thêm người dùng đầu tiên vào hệ thống",
              action: {
                label: "Thêm người dùng",
                onClick: openCreateDialog,
              },
            }}
          />
        </CardContent>
      </Card>

      {/* Pagination */}
      {data && data.total_pages > 1 && (
        <div className="flex items-center justify-between p-4 rounded-xl border bg-card">
          <div className="text-sm text-muted-foreground">
            Trang {data.page} / {data.total_pages} (Tổng {data.total} người dùng)
          </div>
          <div className="flex gap-2">
            <Button
              variant="outline"
              size="sm"
              disabled={page <= 1}
              onClick={() => setPage((p) => p - 1)}
            >
              Trước
            </Button>
            <Button
              variant="outline"
              size="sm"
              disabled={page >= data.total_pages}
              onClick={() => setPage((p) => p + 1)}
            >
              Sau
            </Button>
          </div>
        </div>
      )}

      {/* Create/Edit User Dialog */}
      <Dialog open={dialogMode === "create" || dialogMode === "edit"} onOpenChange={(open) => !open && closeDialog()}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{dialogMode === "create" ? "Tạo người dùng mới" : "Chỉnh sửa người dùng"}</DialogTitle>
            <DialogDescription>
              {dialogMode === "create"
                ? "Điền thông tin để tạo tài khoản mới"
                : `Cập nhật thông tin cho ${selectedUser?.email}`}
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4 py-4">
            <div className="space-y-2">
              <Label htmlFor="email">Email</Label>
              <Input
                id="email"
                type="email"
                value={formData.email}
                onChange={(e) => setFormData((prev) => ({ ...prev, email: e.target.value }))}
                placeholder="user@example.com"
              />
            </div>
            {dialogMode === "create" && (
              <div className="space-y-2">
                <Label htmlFor="password">Mật khẩu</Label>
                <Input
                  id="password"
                  type="password"
                  value={formData.password}
                  onChange={(e) => setFormData((prev) => ({ ...prev, password: e.target.value }))}
                  placeholder="Nhập mật khẩu"
                />
              </div>
            )}
            <div className="space-y-2">
              <Label htmlFor="full_name">Họ tên</Label>
              <Input
                id="full_name"
                value={formData.full_name}
                onChange={(e) => setFormData((prev) => ({ ...prev, full_name: e.target.value }))}
                placeholder="Nguyễn Văn A"
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="role">Vai trò</Label>
              <Select value={formData.role} onValueChange={(v) => setFormData((prev) => ({ ...prev, role: v }))}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="teacher">Giáo viên</SelectItem>
                  <SelectItem value="admin">Admin</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={closeDialog}>
              Hủy
            </Button>
            <Button
              onClick={() => {
                if (dialogMode === "create") {
                  createUserMutation.mutate(formData);
                } else if (selectedUser) {
                  updateUserMutation.mutate({
                    id: selectedUser.id,
                    payload: {
                      email: formData.email,
                      full_name: formData.full_name,
                      role: formData.role,
                    },
                  });
                }
              }}
              disabled={createUserMutation.isPending || updateUserMutation.isPending}
            >
              {dialogMode === "create" ? "Tạo" : "Cập nhật"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Reset Password Dialog */}
      <Dialog open={dialogMode === "password"} onOpenChange={(open) => !open && closeDialog()}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Reset mật khẩu</DialogTitle>
            <DialogDescription>Đặt mật khẩu mới cho {selectedUser?.email}</DialogDescription>
          </DialogHeader>
          <div className="space-y-4 py-4">
            <div className="space-y-2">
              <Label htmlFor="new_password">Mật khẩu mới</Label>
              <Input
                id="new_password"
                type="password"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                placeholder="Nhập mật khẩu mới"
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={closeDialog}>
              Hủy
            </Button>
            <Button
              onClick={() => {
                if (selectedUser && newPassword) {
                  resetPasswordMutation.mutate({ id: selectedUser.id, password: newPassword });
                }
              }}
              disabled={!newPassword || resetPasswordMutation.isPending}
            >
              Reset mật khẩu
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Activity Dialog */}
      <Dialog open={dialogMode === "activity"} onOpenChange={(open) => !open && closeDialog()}>
        <DialogContent className="max-w-2xl max-h-[80vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Hoạt động gần đây</DialogTitle>
            <DialogDescription>Lịch sử hoạt động của {selectedUser?.email}</DialogDescription>
          </DialogHeader>
          <div className="py-4">
            {activityData.length === 0 ? (
              <div className="text-center text-muted-foreground py-8">Chưa có hoạt động nào</div>
            ) : (
              <div className="space-y-3">
                {activityData.map((activity: any, index: number) => (
                  <div key={index} className="flex items-start gap-3 p-3 border rounded-lg">
                    <Activity className="h-5 w-5 mt-0.5 text-muted-foreground" />
                    <div className="flex-1">
                      <div className="font-medium">{activity.action}</div>
                      <div className="text-sm text-muted-foreground">{activity.resource}</div>
                      {activity.created_at && (
                        <div className="text-xs text-muted-foreground mt-1">
                          {format(new Date(activity.created_at), "dd/MM/yyyy HH:mm:ss")}
                        </div>
                      )}
                    </div>
                  </div>
                ))}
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
