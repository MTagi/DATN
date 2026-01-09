import { useAuth } from "@/hooks/useAuth";
import Dashboard from "./Dashboard";
import AdminOverview from "./AdminOverview";

export default function RoleAwareDashboard() {
  const { user } = useAuth();

  if (user?.role === "admin") {
    return <AdminOverview />;
  }

  // Default to teacher dashboard
  return <Dashboard />;
}
