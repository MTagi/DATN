import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { Link, useNavigate } from "react-router-dom";
import { useMutation } from "@tanstack/react-query";
import { toast } from "sonner";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Mail, FileQuestion } from "lucide-react";

const schema = z.object({
  email: z.string().email("Email không hợp lệ"),
});

type FormValues = z.infer<typeof schema>;

export default function ForgotPassword() {
  const navigate = useNavigate();
  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { email: "" },
  });

  const mutation = useMutation({
    mutationFn: (values: FormValues) => api.forgotPassword(values.email),
    onSuccess: (res) => {
      const message =
        "Mã reset mật khẩu đã được gửi đến mail của bạn. Hãy kiểm tra và nhập để cập nhật mật khẩu.";
      console.info(message);
      toast.success(message);
      navigate("/reset-password");
    },
    onError: (err: Error) => {
      console.error("Forgot password error:", err.message);
      toast.error(err.message || "Không thể gửi yêu cầu");
    },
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
          <h1 className="text-3xl font-bold">Quên mật khẩu</h1>
          <p className="text-muted-foreground">Nhập email để nhận liên kết đặt lại mật khẩu.</p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>Gửi email đặt lại</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="email">Email</Label>
                <Input
                  id="email"
                  type="email"
                  placeholder="email@example.com"
                  {...form.register("email")}
                />
                {form.formState.errors.email && (
                  <p className="text-sm text-destructive">{form.formState.errors.email.message}</p>
                )}
              </div>
              <Button type="submit" className="w-full" disabled={mutation.isPending}>
                <Mail className="mr-2 h-4 w-4" />
                Gửi liên kết đặt lại
              </Button>
            </form>
            <div className="flex items-center justify-between text-sm text-muted-foreground">
              <Link to="/auth" className="text-primary hover:underline">
                Quay lại đăng nhập
              </Link>
              <Link to="/reset-password" className="hover:underline">
                Đã có token?
              </Link>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
