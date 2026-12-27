import { createContext, useCallback, useContext, useEffect, useState } from "react";

const STORAGE_KEY = "ai-eval-theme";
const ThemeContext = createContext(null);

function resolveInitialTheme() {
  if (typeof window === "undefined") return "light";
  try {
    const saved = window.localStorage.getItem(STORAGE_KEY);
    if (saved === "light" || saved === "dark") return saved;
  } catch {
    // Bỏ qua lỗi bộ nhớ cục bộ trong môi trường hạn chế.
  }
  if (typeof window.matchMedia === "function") {
    return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  return "light";
}

export function ThemeProvider({ children }) {
  const [theme, setThemeState] = useState(resolveInitialTheme);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    try {
      window.localStorage.setItem(STORAGE_KEY, theme);
    } catch {
      // Không bắt buộc lưu nếu trình duyệt chặn storage.
    }
  }, [theme]);

  const setTheme = useCallback((nextTheme) => {
    setThemeState(nextTheme === "dark" ? "dark" : "light");
  }, []);

  const toggleTheme = useCallback((originEvent) => {
    const next = theme === "dark" ? "light" : "dark";
    const reducedMotion =
      typeof window !== "undefined" &&
      typeof window.matchMedia === "function" &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    if (
      !reducedMotion &&
      typeof document !== "undefined" &&
      typeof document.startViewTransition === "function" &&
      originEvent?.currentTarget
    ) {
      const rect = originEvent.currentTarget.getBoundingClientRect();
      const x = Math.round(rect.left + rect.width / 2);
      const y = Math.round(rect.top + rect.height / 2);
      document.documentElement.style.setProperty("--theme-reveal-x", `${x}px`);
      document.documentElement.style.setProperty("--theme-reveal-y", `${y}px`);
      document.startViewTransition(() => {
        document.documentElement.dataset.theme = next;
        setThemeState(next);
      });
      return;
    }

    setThemeState(next);
  }, [theme]);

  return (
    <ThemeContext.Provider value={{ theme, setTheme, toggleTheme }}>
      {children}
    </ThemeContext.Provider>
  );
}

export function useTheme() {
  const ctx = useContext(ThemeContext);
  if (!ctx) {
    return {
      theme: "light",
      setTheme: () => {},
      toggleTheme: () => {},
    };
  }
  return ctx;
}
