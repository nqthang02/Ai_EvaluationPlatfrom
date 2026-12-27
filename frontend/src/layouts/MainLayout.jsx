import { NavLink, Outlet } from "react-router-dom";

import BackendStatus from "../components/BackendStatus.jsx";
import {
  BenchmarkIcon,
  BrandMark,
  ChatIcon,
  DashboardIcon,
  DatasetIcon,
  DocumentIcon,
  EvaluationIcon,
  LogOutIcon,
  SecurityIcon,
} from "../components/Icons.jsx";
import ThemeToggle from "../components/ThemeToggle.jsx";
import { useAuth } from "../hooks/useAuth.js";

const NAV_GROUPS = [
  {
    label: "Không gian RAG",
    items: [
      { to: "/documents", label: "Tài liệu", icon: DocumentIcon },
      { to: "/chat", label: "Hỏi đáp", icon: ChatIcon },
    ],
  },
  {
    label: "Đo lường & Kiểm thử",
    items: [
      { to: "/datasets", label: "Dataset", icon: DatasetIcon },
      { to: "/evaluations", label: "Đánh giá", icon: EvaluationIcon },
      { to: "/security", label: "Bảo mật", icon: SecurityIcon },
      { to: "/benchmarks", label: "Benchmark", icon: BenchmarkIcon },
      { to: "/dashboard", label: "Dashboard", icon: DashboardIcon },
    ],
  },
];

export default function MainLayout() {
  const { user, logout } = useAuth();

  return (
    <div className="app-shell">
      <aside className="app-sidebar">
        <div className="app-sidebar__top">
          <div className="app-header__brand">
            <BrandMark size={24} />
            <div className="app-brand__text">
              <span className="app-brand__name">AI Evaluation</span>
              <span className="app-brand__sub">RAG &amp; Security Lab</span>
            </div>
          </div>
          <ThemeToggle />
        </div>

        <nav className="app-header__nav" aria-label="Điều hướng chính">
          {NAV_GROUPS.map((group) => (
            <div key={group.label} className="nav-group">
              <span className="nav-group__label" aria-hidden="true">
                {group.label}
              </span>
              <div className="nav-group__links">
                {group.items.map(({ to, label, icon: Icon }) => (
                  <NavLink key={to} to={to} className="nav-link">
                    <Icon size={16} />
                    <span>{label}</span>
                  </NavLink>
                ))}
              </div>
            </div>
          ))}
        </nav>

        <div className="app-sidebar__footer">
          <div className="app-sidebar__status">
            <BackendStatus />
          </div>
          <div className="app-header__user">
            <span className="user-email" title={user?.email}>
              {user?.email}
            </span>
            <button
              type="button"
              className="button button--ghost button--small logout-btn"
              onClick={logout}
            >
              <LogOutIcon size={14} />
              <span>Đăng xuất</span>
            </button>
          </div>
        </div>
      </aside>

      <div className="app-content">
        <main className="app-main">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
