import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react-swc";
import path from "path";
import { componentTagger } from "lovable-tagger";

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "");
  const hmrHost = env.VITE_HMR_HOST || "";
  const hmrPort = env.VITE_HMR_PORT ? Number(env.VITE_HMR_PORT) : undefined;
  const hmrProtocol = env.VITE_HMR_PROTOCOL || "";
  const publicOrigin = env.VITE_PUBLIC_ORIGIN || "";
  const disableHmr = env.VITE_DISABLE_HMR === "true";

  const hmrConfig = disableHmr
    ? false
    : hmrHost || hmrPort || hmrProtocol
      ? {
          host: hmrHost || undefined,
          clientPort: hmrPort,
          protocol: hmrProtocol || undefined,
        }
      : undefined;

  return {
    server: {
      host: true,
      port: 2505,
      allowedHosts: [
        "da.quang.io.vn",
        "dp.quang.io.vn",
        "localhost",
      ],
      ...(publicOrigin ? { origin: publicOrigin } : {}),
      ...(hmrConfig !== undefined ? { hmr: hmrConfig } : {}),
      proxy: {
        "/api": {
          target: "http://localhost:8000",
          changeOrigin: true,
        },
      },
    },
    preview: {
      host: true,
      port: 2505,
    },
    plugins: [react(), mode === "development" && componentTagger()].filter(Boolean),
    resolve: {
      alias: {
        "@": path.resolve(__dirname, "./src"),
      },
      dedupe: ["react", "react-dom"],
    },
    optimizeDeps: {
      include: ["react", "react-dom"],
    },
  };
});
