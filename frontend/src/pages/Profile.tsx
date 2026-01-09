import { useEffect, useMemo, useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { toast } from "sonner";
import { api } from "@/lib/api";
import { User } from "@/types";
import { useAuth } from "@/hooks/useAuth";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Camera, Save, ShieldCheck, User as UserIcon, Lock, Mail, School, AlertCircle, Lightbulb, CheckCircle2 } from "lucide-react";

const profileSchema = z.object({
  name: z.string().min(2, "Tên quá ngắn"),
  school: z.string().optional(),
});

const passwordSchema = z
  .object({
    old_password: z.string().min(6, "Tối thiểu 6 ký tự"),
    new_password: z.string().min(6, "Tối thiểu 6 ký tự"),
    confirm_password: z.string().min(6),
  })
  .refine((data) => data.new_password === data.confirm_password, {
    message: "Mật khẩu xác nhận không khớp",
    path: ["confirm_password"],
  });

type ProfileForm = z.infer<typeof profileSchema>;
type PasswordForm = z.infer<typeof passwordSchema>;

export default function Profile() {
  const queryClient = useQueryClient();
  const [avatarFile, setAvatarFile] = useState<File | null>(null);
  const { refreshUser } = useAuth();

  const { data: profile, isLoading } = useQuery<User>({
    queryKey: ["profile"],
    queryFn: api.getProfile,
  });

  const profileForm = useForm<ProfileForm>({
    resolver: zodResolver(profileSchema),
    defaultValues: {
      name: "",
      school: "",
    },
    mode: "onBlur",
  });

  useEffect(() => {
    if (profile) {
      profileForm.reset({
        name: profile.name || "",
        school: profile.school || "",
      });
    }
  }, [profile, profileForm]);

  const passwordForm = useForm<PasswordForm>({
    resolver: zodResolver(passwordSchema),
    defaultValues: {
      old_password: "",
      new_password: "",
      confirm_password: "",
    },
  });

  const updateMutation = useMutation({
    mutationFn: (values: ProfileForm) => api.updateProfile(values),
    onSuccess: (user) => {
      toast.success("Đã cập nhật hồ sơ");
      queryClient.setQueryData(["profile"], user);
      refreshUser();
    },
    onError: (err: Error) => toast.error(err.message || "Không thể cập nhật"),
  });

  const avatarMutation = useMutation({
    mutationFn: (file: File) => api.uploadAvatar(file),
    onSuccess: (user) => {
      toast.success("Đã cập nhật ảnh đại diện");
      queryClient.setQueryData(["profile"], user);
      refreshUser();
      setAvatarFile(null);
    },
    onError: (err: Error) => toast.error(err.message || "Không thể tải ảnh"),
  });

  const passwordMutation = useMutation({
    mutationFn: (values: PasswordForm) =>
      api.updateProfile({ current_password: values.old_password, new_password: values.new_password }),
    onSuccess: () => {
      toast.success("Đã đổi mật khẩu");
      passwordForm.reset();
    },
    onError: (err: Error) => toast.error(err.message || "Không thể đổi mật khẩu"),
  });

  const onProfileSubmit = (values: ProfileForm) => updateMutation.mutate(values);
  const onPasswordSubmit = (values: PasswordForm) => passwordMutation.mutate(values);

  const initials = useMemo(() => {
    if (!profile?.name) return "U";
    return profile.name
      .split(" ")
      .map((n) => n[0])
      .join("")
      .slice(0, 2)
      .toUpperCase();
  }, [profile?.name]);

  const isReadOnly = profile?.role === "admin";
  const avatarSrc = useMemo(() => {
    if (avatarFile) return URL.createObjectURL(avatarFile);
    return profile?.avatar || undefined;
  }, [avatarFile, profile?.avatar]);

  const handleAvatarChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      setAvatarFile(file);
      if (!isReadOnly) {
        avatarMutation.mutate(file);
      }
    }
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div>
          <div className="h-8 w-64 bg-muted rounded-lg animate-pulse mb-2" />
          <div className="h-5 w-96 bg-muted rounded-lg animate-pulse" />
        </div>
        <div className="grid gap-6 lg:grid-cols-3">
          <div className="h-64 bg-muted rounded-xl animate-pulse" />
          <div className="lg:col-span-2 h-64 bg-muted rounded-xl animate-pulse" />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <div className="p-2 rounded-xl bg-gradient-to-br from-rose-500 to-pink-600 text-white">
              <UserIcon className="h-5 w-5" />
            </div>
            Hồ sơ cá nhân
          </h1>
          <p className="text-muted-foreground mt-1">
            Quản lý thông tin và cài đặt tài khoản của bạn
          </p>
        </div>
      </div>

      {/* Profile Overview Card */}
      <Card className="border-0 shadow-sm overflow-hidden">
        <div className="bg-gradient-to-r from-rose-500/10 to-pink-500/10 p-6">
          <div className="flex flex-col md:flex-row gap-6 items-start md:items-center">
            {/* Avatar Section */}
            <div className="relative">
              <Avatar className="h-24 w-24 border-4 border-background shadow-xl">
                <AvatarImage src={avatarSrc} />
                <AvatarFallback className="text-2xl bg-gradient-to-br from-rose-500 to-pink-600 text-white">
                  {initials}
                </AvatarFallback>
              </Avatar>
              <label
                htmlFor="avatar"
                className="absolute -bottom-2 -right-2 flex h-10 w-10 cursor-pointer items-center justify-center rounded-full bg-primary text-primary-foreground shadow-lg hover:shadow-xl transition-all hover:scale-110"
              >
                <Camera className="h-5 w-5" />
                <input
                  id="avatar"
                  type="file"
                  accept="image/*"
                  className="hidden"
                  onChange={handleAvatarChange}
                  disabled={isReadOnly}
                />
              </label>
            </div>

            {/* User Info */}
            <div className="flex-1">
              <div className="flex items-center gap-3 mb-2">
                <h2 className="text-2xl font-bold">{profile?.name}</h2>
                {profile && (
                  <Badge className={
                    profile.role === "admin"
                      ? "bg-violet-100 text-violet-700 dark:bg-violet-900 dark:text-violet-300"
                      : "bg-emerald-100 text-emerald-700 dark:bg-emerald-900 dark:text-emerald-300"
                  }>
                    {profile.role === "teacher"
                      ? "Giáo viên"
                      : profile.role === "student"
                        ? "Học sinh"
                        : "Admin"}
                  </Badge>
                )}
              </div>

              <div className="grid gap-2 text-sm">
                <div className="flex items-center gap-2 text-muted-foreground">
                  <Mail className="h-4 w-4" />
                  <span>{profile?.email}</span>
                </div>
                {profile?.school && (
                  <div className="flex items-center gap-2 text-muted-foreground">
                    <School className="h-4 w-4" />
                    <span>{profile.school}</span>
                  </div>
                )}
              </div>
            </div>

            {isReadOnly && (
              <div className="flex items-center gap-2 text-sm text-amber-700 bg-amber-100 dark:bg-amber-900/30 dark:text-amber-300 px-4 py-2 rounded-xl">
                <AlertCircle className="h-4 w-4" />
                Tài khoản admin chỉ xem thông tin
              </div>
            )}
          </div>
        </div>
      </Card>

      {/* Settings Tabs */}
      <Tabs defaultValue="profile" className="w-full">
        <TabsList className="grid w-full grid-cols-2 max-w-md">
          <TabsTrigger value="profile" className="gap-2">
            <UserIcon className="h-4 w-4" />
            Thông tin
          </TabsTrigger>
          <TabsTrigger value="security" className="gap-2">
            <Lock className="h-4 w-4" />
            Bảo mật
          </TabsTrigger>
        </TabsList>

        {/* Profile Tab */}
        <TabsContent value="profile" className="mt-6">
          <Card className="border-0 shadow-sm">
            <CardHeader className="border-b bg-muted/30">
              <CardTitle className="flex items-center gap-2 text-lg">
                <div className="p-2 rounded-lg bg-rose-500/10">
                  <UserIcon className="h-5 w-5 text-rose-600" />
                </div>
                Thông tin cá nhân
              </CardTitle>
              <CardDescription>
                Cập nhật thông tin hiển thị công khai của bạn
              </CardDescription>
            </CardHeader>
            <CardContent className="p-6">
              <form onSubmit={profileForm.handleSubmit(onProfileSubmit)} className="space-y-6">
                <div className="grid gap-6 md:grid-cols-2">
                  <div className="space-y-2">
                    <Label htmlFor="name" className="flex items-center gap-2">
                      <UserIcon className="h-4 w-4 text-muted-foreground" />
                      Họ và tên *
                    </Label>
                    <Input
                      id="name"
                      {...profileForm.register("name")}
                      disabled={isReadOnly}
                      className="h-11"
                    />
                    {profileForm.formState.errors.name && (
                      <p className="text-sm text-destructive flex items-center gap-1">
                        <AlertCircle className="h-3 w-3" />
                        {profileForm.formState.errors.name.message}
                      </p>
                    )}
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="school" className="flex items-center gap-2">
                      <School className="h-4 w-4 text-muted-foreground" />
                      Trường / Đơn vị
                    </Label>
                    <Input
                      id="school"
                      {...profileForm.register("school")}
                      placeholder="VD: THPT Nguyễn Huệ"
                      disabled={isReadOnly}
                      className="h-11"
                    />
                  </div>
                </div>

                <div className="flex justify-end pt-4 border-t">
                  <Button
                    type="submit"
                    disabled={updateMutation.isPending || isReadOnly}
                    className="min-w-32 shadow-sm"
                  >
                    {updateMutation.isPending ? (
                      "Đang lưu..."
                    ) : (
                      <>
                        <Save className="mr-2 h-4 w-4" />
                        Lưu thay đổi
                      </>
                    )}
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Security Tab */}
        <TabsContent value="security" className="mt-6 space-y-6">
          {/* Tips Card */}
          <Card className="border-0 shadow-sm bg-gradient-to-br from-amber-50/50 to-orange-50/30 dark:from-amber-950/20 dark:to-orange-950/10">
            <CardContent className="p-4 flex items-start gap-3">
              <div className="p-2 rounded-lg bg-amber-500/10">
                <Lightbulb className="h-5 w-5 text-amber-600" />
              </div>
              <div>
                <p className="font-medium text-sm text-foreground">Mẹo bảo mật</p>
                <ul className="text-sm text-muted-foreground mt-1 space-y-1">
                  <li className="flex items-center gap-2">
                    <CheckCircle2 className="h-3 w-3 text-emerald-500" />
                    Sử dụng mật khẩu mạnh với ít nhất 8 ký tự
                  </li>
                  <li className="flex items-center gap-2">
                    <CheckCircle2 className="h-3 w-3 text-emerald-500" />
                    Kết hợp chữ hoa, chữ thường, số và ký tự đặc biệt
                  </li>
                  <li className="flex items-center gap-2">
                    <CheckCircle2 className="h-3 w-3 text-emerald-500" />
                    Không sử dụng mật khẩu giống với các tài khoản khác
                  </li>
                </ul>
              </div>
            </CardContent>
          </Card>

          <Card className="border-0 shadow-sm">
            <CardHeader className="border-b bg-muted/30">
              <CardTitle className="flex items-center gap-2 text-lg">
                <div className="p-2 rounded-lg bg-amber-500/10">
                  <Lock className="h-5 w-5 text-amber-600" />
                </div>
                Đổi mật khẩu
              </CardTitle>
              <CardDescription>
                Thay đổi mật khẩu để bảo vệ tài khoản của bạn
              </CardDescription>
            </CardHeader>
            <CardContent className="p-6">
              <form onSubmit={passwordForm.handleSubmit(onPasswordSubmit)} className="space-y-6">
                <div className="space-y-4">
                  <div className="space-y-2">
                    <Label htmlFor="old_password">Mật khẩu hiện tại *</Label>
                    <Input
                      id="old_password"
                      type="password"
                      {...passwordForm.register("old_password")}
                      disabled={isReadOnly}
                      className="h-11"
                    />
                    {passwordForm.formState.errors.old_password && (
                      <p className="text-sm text-destructive flex items-center gap-1">
                        <AlertCircle className="h-3 w-3" />
                        {passwordForm.formState.errors.old_password.message}
                      </p>
                    )}
                  </div>

                  <div className="grid gap-4 md:grid-cols-2 pt-4 border-t">
                    <div className="space-y-2">
                      <Label htmlFor="new_password">Mật khẩu mới *</Label>
                      <Input
                        id="new_password"
                        type="password"
                        {...passwordForm.register("new_password")}
                        disabled={isReadOnly}
                        className="h-11"
                      />
                      {passwordForm.formState.errors.new_password && (
                        <p className="text-sm text-destructive flex items-center gap-1">
                          <AlertCircle className="h-3 w-3" />
                          {passwordForm.formState.errors.new_password.message}
                        </p>
                      )}
                      <p className="text-xs text-muted-foreground">
                        Tối thiểu 6 ký tự
                      </p>
                    </div>

                    <div className="space-y-2">
                      <Label htmlFor="confirm_password">Xác nhận mật khẩu *</Label>
                      <Input
                        id="confirm_password"
                        type="password"
                        {...passwordForm.register("confirm_password")}
                        disabled={isReadOnly}
                        className="h-11"
                      />
                      {passwordForm.formState.errors.confirm_password && (
                        <p className="text-sm text-destructive flex items-center gap-1">
                          <AlertCircle className="h-3 w-3" />
                          {passwordForm.formState.errors.confirm_password.message}
                        </p>
                      )}
                    </div>
                  </div>
                </div>

                <div className="flex justify-end pt-4 border-t">
                  <Button
                    type="submit"
                    disabled={passwordMutation.isPending || isReadOnly}
                    className="min-w-32 shadow-sm"
                  >
                    {passwordMutation.isPending ? (
                      "Đang cập nhật..."
                    ) : (
                      <>
                        <ShieldCheck className="mr-2 h-4 w-4" />
                        Đổi mật khẩu
                      </>
                    )}
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
