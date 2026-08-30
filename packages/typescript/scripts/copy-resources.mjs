import { copyFileSync, cpSync, mkdirSync, rmSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const packageRoot = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const repositoryRoot = resolve(packageRoot, "../..");
const destination = join(packageRoot, "dist", "resources");

if (!destination.endsWith(join("dist", "resources"))) {
  throw new Error(`refusing to replace unexpected resource path: ${destination}`);
}

rmSync(destination, { recursive: true, force: true });
mkdirSync(join(destination, "catalogs"), { recursive: true });
cpSync(join(repositoryRoot, "schemas"), join(destination, "schemas"), {
  recursive: true,
});
cpSync(join(repositoryRoot, "fixtures"), join(destination, "fixtures"), {
  recursive: true,
});
cpSync(
  join(repositoryRoot, "catalogs", "message-kinds.v0.1.json"),
  join(destination, "catalogs", "message-kinds.v0.1.json"),
);
copyFileSync(join(repositoryRoot, "LICENSE"), join(packageRoot, "dist", "LICENSE"));
