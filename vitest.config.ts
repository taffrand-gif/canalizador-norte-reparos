import { defineConfig } from "vitest/config";
import path from "path";

const templateRoot = path.resolve(import.meta.dirname);

export default defineConfig({
 root: templateRoot,
 resolve: {
 alias: {
 "@": path.resolve(templateRoot, "client", "src"),
 "@shared": path.resolve(templateRoot, "shared"),
 "@assets": path.resolve(templateRoot, "attached_assets")}},
 test: {
 environment: "node",
 include: ["server/**/*.test.ts", "server/**/*.spec.ts"],
 // Backend tRPC retiré (server/_core supprimé): ces tests importent des modules absents
 // et empêchaient toute la suite vitest de démarrer. Retirer de l'exclusion = corriger d'abord.
 exclude: ["**/node_modules/**", "**/.git/**", "server/auth.logout.test.ts", "server/chat.test.ts",
 "server/newsletter.test.ts", "server/quotes.test.ts"]}});
