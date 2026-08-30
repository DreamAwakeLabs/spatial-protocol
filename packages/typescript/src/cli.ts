#!/usr/bin/env node
import { readFileSync } from "node:fs";

import { createBundledValidator } from "./node.js";
import type { DaspValidator } from "./validation.js";

const documentPath = process.argv[2];
const schemaFlag = process.argv.indexOf("--schema");
const schemaName = schemaFlag >= 0 ? process.argv[schemaFlag + 1] : undefined;

if (documentPath === undefined || documentPath === "--schema") {
  console.error("usage: dasp-validate-ts <document.json> [--schema <schema-name>]");
  process.exitCode = 2;
} else {
  try {
    const value: unknown = JSON.parse(readFileSync(documentPath, "utf8"));
    const validator: DaspValidator = createBundledValidator();
    if (schemaName === undefined) {
      validator.validateMessage(value);
    } else {
      validator.validate(value, schemaName);
    }
    console.log(`VALID ${documentPath}`);
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error);
    console.error(`INVALID ${documentPath}: ${message}`);
    process.exitCode = 1;
  }
}
