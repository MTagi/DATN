import TeacherDashboard from "./TeacherDashboard";
import { useAuth } from "@/hooks/useAuth";

export default function Dashboard() {
  const { user } = useAuth();

  // For teacher role, use the new simplified dashboard
  if (user?.role === "teacher" || user?.role === "teacher") {
    return <TeacherDashboard />;
  }

  // For other roles (admin, student), keep original or redirect
  return <TeacherDashboard />;
}
