import { readFileSync, readdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

import {
  DaspValidator,
  type JsonObject,
  type MessageKindCatalog,
} from "./validation.js";

const resourceRoot = join(dirname(fileURLToPath(import.meta.url)), "resources");

function readJson(path: string): unknown {
  return JSON.parse(readFileSync(path, "utf8"));
}

export function bundledResourceDirectory(): string {
  return resourceRoot;
}

export function createBundledValidator(): DaspValidator {
  const schemaDirectory = join(resourceRoot, "schemas");
  const schemas: Record<string, JsonObject> = {};
  for (const name of readdirSync(schemaDirectory).sort()) {
    if (name.endsWith(".schema.json")) {
      schemas[name] = readJson(join(schemaDirectory, name)) as JsonObject;
    }
  }
  const catalog = readJson(
    join(resourceRoot, "catalogs", "message-kinds.v0.1.json"),
  ) as MessageKindCatalog;
  return new DaspValidator(schemas, catalog);
}
