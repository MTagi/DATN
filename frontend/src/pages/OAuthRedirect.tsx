import { useEffect } from "react";
import { api } from "@/lib/api";
import { Card, CardContent } from "@/components/ui/card";
import { Loader2, ArrowRight } from "lucide-react";

const OAuthRedirect = () => {
  useEffect(() => {
    // Force full-page redirect to backend OAuth endpoint (avoid SPA 404s)
    api.loginWithGoogle();
  }, []);

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-primary/10 via-background to-accent/10">
      <Card className="w-full max-w-md mx-4 shadow-lg">
        <CardContent className="pt-8 pb-8 text-center space-y-6">
          <div className="flex justify-center">
            <div className="rounded-full bg-primary/10 p-6 animate-pulse">
              <Loader2 className="h-12 w-12 text-primary animate-spin" />
            </div>
          </div>

          <div className="space-y-2">
            <h1 className="text-2xl font-semibold text-foreground">Đang chuyển tới Google</h1>
            <p className="text-muted-foreground flex items-center justify-center gap-2">
              Đang chuyển hướng đến Google OAuth
              <ArrowRight className="h-4 w-4 animate-bounce" />
            </p>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default OAuthRedirect;
