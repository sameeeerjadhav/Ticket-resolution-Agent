import { Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import { AuthProvider, useAuth } from "./hooks/useAuth";
import Chat from "./pages/Chat";
import Dashboard from "./pages/Dashboard";
import Evaluation from "./pages/Evaluation";
import Knowledge from "./pages/Knowledge";
import Login from "./pages/Login";
import Tickets from "./pages/Tickets";

function Protected({ children, roles }: { children: JSX.Element; roles?: string[] }) {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="app-shell flex min-h-screen items-center justify-center">
        <div className="panel rounded-2xl px-6 py-4 text-sm text-ink-500">Loading workspace…</div>
      </div>
    );
  }
  if (!user) return <Navigate to="/login" replace />;
  if (roles && !roles.includes(user.role)) return <Navigate to="/chat" replace />;
  return children;
}

export default function App() {
  return (
    <AuthProvider>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route
          path="/"
          element={
            <Protected>
              <Layout />
            </Protected>
          }
        >
          <Route index element={<Navigate to="/chat" replace />} />
          <Route path="chat" element={<Chat />} />
          <Route
            path="dashboard"
            element={
              <Protected roles={["admin", "support_agent"]}>
                <Dashboard />
              </Protected>
            }
          />
          <Route path="tickets" element={<Tickets />} />
          <Route
            path="knowledge"
            element={
              <Protected roles={["admin", "support_agent"]}>
                <Knowledge />
              </Protected>
            }
          />
          <Route
            path="evaluation"
            element={
              <Protected roles={["admin"]}>
                <Evaluation />
              </Protected>
            }
          />
        </Route>
      </Routes>
    </AuthProvider>
  );
}
