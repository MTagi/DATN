import { useEffect, useState, useRef } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { setTokens, getAuthToken } from "@/lib/api";
import { useAuth } from "@/hooks/useAuth";
import { FileQuestion, Loader2, CheckCircle2, XCircle } from "lucide-react";
import { toast } from "sonner";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

type Status = "idle" | "loading" | "success" | "error";

export default function AuthCallback() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { refreshUser } = useAuth();
  const [status, setStatus] = useState<Status>("idle");
  const [message, setMessage] = useState("Đang xác thực với Google...");
  const hasProcessed = useRef(false);

  useEffect(() => {
    // Check if already authenticated
    const existingToken = getAuthToken();
    if (existingToken) {
      setStatus("success");
      setMessage("Đã đăng nhập. Đang chuyển hướng...");
      setTimeout(() => {
        navigate("/dashboard");
      }, 500);
      return;
    }

    // Prevent multiple calls
    if (hasProcessed.current) {
      return;
    }

    const code = searchParams.get("code");

    if (!code) {
      setStatus("error");
      setMessage("Thiếu code từ Google.");
      return;
    }

    hasProcessed.current = true;

    const exchange = async () => {
      setStatus("loading");
      try {
        // Use /api/v1/auth/google/callback for API call
        const res = await fetch(`/api/v1/auth/google/callback?code=${code}`);
        if (!res.ok) {
          const err = await res.json().catch(() => ({}));
          // If code already used, check if we're already authenticated
          const currentToken = getAuthToken();
          if (res.status === 400 && currentToken) {
            setStatus("success");
            setMessage("Đã đăng nhập. Đang chuyển hướng...");
            setTimeout(() => {
              navigate("/dashboard");
            }, 500);
            return;
          }
          throw new Error(err.detail || "Không thể đăng nhập bằng Google");
        }
        const data = await res.json();
        setTokens(data.access_token, data.user);

        setStatus("success");
        setMessage("Đăng nhập Google thành công. Đang chuyển hướng...");
        toast.success("Đăng nhập Google thành công");

        // Fetch user info
        const currentUser = await refreshUser();
        setTimeout(() => {
          navigate("/dashboard");
        }, 800);
      } catch (err: any) {
        // Check if we're already authenticated (code might have been used but auth succeeded)
        const currentToken = getAuthToken();
        if (currentToken) {
          setStatus("success");
          setMessage("Đã đăng nhập. Đang chuyển hướng...");
          setTimeout(() => {
            navigate("/dashboard");
          }, 500);
          return;
        }
        
        // Reset flag on error so user can retry
        hasProcessed.current = false;
        setStatus("error");
        setMessage(err.message || "Đăng nhập Google thất bại");
        toast.error(err.message || "Đăng nhập Google thất bại");
      }
    };

    exchange();
  }, [searchParams, navigate, refreshUser]);

  const retry = () => {
    navigate("/auth");
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-primary/10 via-background to-accent/10 p-4">
      <Card className="w-full max-w-md shadow-lg">
        <CardHeader className="text-center space-y-2">
          <CardTitle className="text-xl font-semibold">Đăng nhập Google</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col items-center gap-4">
          {status === "loading" && <Loader2 className="w-8 h-8 animate-spin text-blue-600" />}
          {status === "success" && <CheckCircle2 className="w-10 h-10 text-green-600" />}
          {status === "error" && <XCircle className="w-10 h-10 text-red-600" />}
          <p className="text-center text-sm text-gray-700">{message}</p>
          {status === "error" && (
            <Button onClick={retry} variant="outline">
              Thử lại
            </Button>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
