import { Toaster } from "@/components/ui/toaster";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import NewMainLayout from "./components/layouts/NewMainLayout";
import ProtectedRoute from "./components/ProtectedRoute";
import RoleAwareDashboard from "./pages/RoleAwareDashboard";
import QuestionBank from "./pages/QuestionBank";
import QuestionDetail from "./pages/QuestionDetail";
import TeacherTaxonomy from "./pages/TeacherTaxonomy";
import Auth from "./pages/Auth";
import AuthCallback from "./pages/AuthCallback";
import ForgotPassword from "./pages/ForgotPassword";
import ResetPassword from "./pages/ResetPassword";
import NotFound from "./pages/NotFound";
import Index from "./pages/Index";
import UserManagement from "./pages/UserManagement";
import Unauthorized from "./pages/Unauthorized";
import Profile from "./pages/Profile";
import ExamCenter from "./pages/ExamCenter";
import Contact from "./pages/Contact";
import InfoPage from "./pages/Info";
import ReferenceDatasets from "./pages/ReferenceDatasets";
import ReferenceDatasetDetail from "./pages/ReferenceDatasetDetail";
import { AuthProvider } from "./hooks/useAuth";
import { UserRole } from "./types";

const queryClient = new QueryClient();
const TEACHER_ONLY: UserRole[] = ["teacher"];
const ADMIN_ONLY: UserRole[] = ["admin"];

const App = () => (
  <QueryClientProvider client={queryClient}>
    <TooltipProvider>
      <Toaster />
      <Sonner />
      <BrowserRouter>
        <AuthProvider>
          <Routes>
            {/* Public routes */}
            <Route path="/auth" element={<Auth />} />
            <Route path="/auth/callback" element={<AuthCallback />} />
            <Route path="/auth/google/callback" element={<AuthCallback />} />
            {/* Fallback routes to avoid SPA 404 when deep-linking OAuth paths */}
            {/* <Route path="/auth/google" element={<OAuthRedirect />} />
            <Route path="/api/auth/google" element={<OAuthRedirect />} /> */}
            <Route path="/forgot-password" element={<ForgotPassword />} />
            <Route path="/reset-password" element={<ResetPassword />} />
            <Route path="/" element={<Index />} />

            {/* Protected routes */}
            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <NewMainLayout>
                    <RoleAwareDashboard />
                  </NewMainLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/profile"
              element={
                <ProtectedRoute>
                  <NewMainLayout>
                    <Profile />
                  </NewMainLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/contact"
              element={
                <ProtectedRoute>
                  <NewMainLayout>
                    <Contact />
                  </NewMainLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/info"
              element={
                <ProtectedRoute>
                  <NewMainLayout>
                    <InfoPage />
                  </NewMainLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/question-bank"
              element={
                <ProtectedRoute allowedRoles={TEACHER_ONLY}>
                  <NewMainLayout>
                    <QuestionBank />
                  </NewMainLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/exam-center"
              element={
                <ProtectedRoute allowedRoles={TEACHER_ONLY}>
                  <NewMainLayout>
                    <ExamCenter />
                  </NewMainLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/teacher-taxonomy"
              element={
                <ProtectedRoute allowedRoles={TEACHER_ONLY}>
                  <NewMainLayout>
                    <TeacherTaxonomy />
                  </NewMainLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/reference-datasets"
              element={
                <ProtectedRoute allowedRoles={TEACHER_ONLY}>
                  <NewMainLayout>
                    <ReferenceDatasets />
                  </NewMainLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/reference-datasets/:id"
              element={
                <ProtectedRoute allowedRoles={TEACHER_ONLY}>
                  <NewMainLayout>
                    <ReferenceDatasetDetail />
                  </NewMainLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin/users"
              element={
                <ProtectedRoute allowedRoles={ADMIN_ONLY}>
                  <NewMainLayout>
                    <UserManagement />
                  </NewMainLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/questions/:id"
              element={
                <ProtectedRoute allowedRoles={TEACHER_ONLY}>
                  <NewMainLayout>
                    <QuestionDetail />
                  </NewMainLayout>
                </ProtectedRoute>
              }
            />
            <Route path="/unauthorized" element={<Unauthorized />} />
            {/* 404 */}
            <Route path="*" element={<NotFound />} />
          </Routes>
        </AuthProvider>
      </BrowserRouter>
    </TooltipProvider>
  </QueryClientProvider>
);

export default App;
