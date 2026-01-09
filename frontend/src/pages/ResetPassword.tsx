import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation } from "@tanstack/react-query";
import { Link, useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { ShieldCheck, FileQuestion } from "lucide-react";

const schema = z
  .object({
    token: z.string().min(10, "Token không hợp lệ"),
    new_password: z.string().min(6, "Mật khẩu tối thiểu 6 ký tự"),
    confirm_password: z.string().min(6),
  })
  .refine((data) => data.new_password === data.confirm_password, {
    message: "Mật khẩu xác nhận không khớp",
    path: ["confirm_password"],
  });

type FormValues = z.infer<typeof schema>;

export default function ResetPassword() {
  const navigate = useNavigate();
  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      token: "",
      new_password: "",
      confirm_password: "",
    },
  });

  const mutation = useMutation({
    mutationFn: (values: FormValues) => api.resetPassword(values.token, values.new_password, values.confirm_password),
    onSuccess: () => {
      toast.success("Đặt lại mật khẩu thành công, vui lòng đăng nhập lại.");
      navigate("/auth");
    },
    onError: (err: Error) => toast.error(err.message || "Không thể đặt lại mật khẩu"),
  });

  const onSubmit = (values: FormValues) => {
    mutation.mutate(values);
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-primary/10 via-background to-accent/10 p-4">
      <div className="w-full max-w-xl space-y-6">
        <div className="text-center">
          <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-primary to-accent">
            <FileQuestion className="h-10 w-10 text-white" />
          </div>
          <h1 className="text-3xl font-bold">Đặt lại mật khẩu</h1>
          <p className="text-muted-foreground">Nhập token và mật khẩu mới để tiếp tục.</p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>Thông tin đặt lại</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="token">Token</Label>
                <Input id="token" {...form.register("token")} placeholder="Dán token nhận được qua email" />
                {form.formState.errors.token && (
                  <p className="text-sm text-destructive">{form.formState.errors.token.message}</p>
                )}
              </div>
              <div className="grid gap-3 md:grid-cols-2">
                <div className="space-y-2">
                  <Label htmlFor="new_password">Mật khẩu mới</Label>
                  <Input id="new_password" type="password" {...form.register("new_password")} />
                  {form.formState.errors.new_password && (
                    <p className="text-sm text-destructive">{form.formState.errors.new_password.message}</p>
                  )}
                </div>
                <div className="space-y-2">
                  <Label htmlFor="confirm_password">Xác nhận mật khẩu</Label>
                  <Input id="confirm_password" type="password" {...form.register("confirm_password")} />
                  {form.formState.errors.confirm_password && (
                    <p className="text-sm text-destructive">{form.formState.errors.confirm_password.message}</p>
                  )}
                </div>
              </div>
              <Button type="submit" className="w-full" disabled={mutation.isPending}>
                <ShieldCheck className="mr-2 h-4 w-4" />
                Đặt lại mật khẩu
              </Button>
            </form>
            <div className="flex items-center justify-between text-sm text-muted-foreground">
              <Link to="/auth" className="text-primary hover:underline">
                Quay lại đăng nhập
              </Link>
              <Link to="/forgot-password" className="hover:underline">
                Gửi lại email?
              </Link>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
