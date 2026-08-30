import {
  Ajv2020,
  type ErrorObject,
  type ValidateFunction,
} from "ajv/dist/2020.js";
import addFormatsImport, { type FormatsPlugin } from "ajv-formats";

const addFormats = addFormatsImport as unknown as FormatsPlugin;

export type JsonObject = Record<string, unknown>;

export interface MessageKindEntry {
  kind: string;
  schema: string;
}

export interface MessageKindCatalog {
  catalogVersion: number;
  specVersion: string;
  messageKinds: MessageKindEntry[];
}

export interface ValidationIssue {
  path: string;
  schemaPath: string;
  message: string;
}

export class DaspValidationError extends Error {
  readonly schemaName: string;
  readonly issues: readonly ValidationIssue[];

  constructor(schemaName: string, issues: ValidationIssue[]) {
    const detail = issues.map((issue) => `${issue.path}: ${issue.message}`).join("; ");
    super(`${schemaName} validation failed: ${detail}`);
    this.name = "DaspValidationError";
    this.schemaName = schemaName;
    this.issues = issues;
  }
}

function toIssue(error: ErrorObject): ValidationIssue {
  return {
    path: error.instancePath || "/",
    schemaPath: error.schemaPath,
    message: error.message ?? "schema validation failed",
  };
}

export class DaspValidator {
  readonly messageSchemas: ReadonlyMap<string, string>;
  private readonly validators = new Map<string, ValidateFunction>();

  constructor(schemas: Record<string, JsonObject>, catalog: MessageKindCatalog) {
    const ajv = new Ajv2020({
      allErrors: true,
      strict: true,
      strictRequired: false,
      strictTypes: false,
    });
    addFormats(ajv);

    for (const schema of Object.values(schemas)) {
      ajv.addSchema(schema);
    }
    for (const [name, schema] of Object.entries(schemas)) {
      const schemaId = schema.$id;
      if (typeof schemaId !== "string") {
        throw new Error(`DASP schema has no $id: ${name}`);
      }
      const validator = ajv.getSchema(schemaId);
      if (validator === undefined) {
        throw new Error(`DASP schema did not compile: ${name}`);
      }
      this.validators.set(name, validator);
    }
    this.messageSchemas = new Map(
      catalog.messageKinds.map((entry) => [entry.kind, entry.schema]),
    );
  }

  issues(instance: unknown, schemaName: string): ValidationIssue[] {
    const validator = this.validators.get(schemaName);
    if (validator === undefined) {
      throw new Error(`unknown DASP schema: ${schemaName}`);
    }
    if (validator(instance)) {
      return [];
    }
    return (validator.errors ?? []).map(toIssue);
  }

  validate(instance: unknown, schemaName: string): void {
    const issues = this.issues(instance, schemaName);
    if (issues.length > 0) {
      throw new DaspValidationError(schemaName, issues);
    }
  }

  validateMessage(message: unknown): asserts message is JsonObject {
    if (typeof message !== "object" || message === null || Array.isArray(message)) {
      this.validate(message, "envelope.schema.json");
      return;
    }

    const kind = (message as JsonObject).kind;
    if (typeof kind !== "string") {
      this.validate(message, "envelope.schema.json");
      return;
    }

    const schemaName = this.messageSchemas.get(kind);
    if (schemaName !== undefined) {
      this.validate(message, schemaName);
      return;
    }
    if (kind.startsWith("x.")) {
      this.validate(message, "envelope.schema.json");
      return;
    }
    throw new DaspValidationError("message-kinds.v0.1.json", [
      {
        path: "/kind",
        schemaPath: "/messageKinds",
        message: `unknown non-extension message kind: ${kind}`,
      },
    ]);
  }

  parseMessage(text: string): JsonObject {
    let value: unknown;
    try {
      value = JSON.parse(text);
    } catch (error) {
      const message = error instanceof Error ? error.message : "invalid JSON";
      throw new DaspValidationError("JSON", [
        { path: "/", schemaPath: "/", message },
      ]);
    }
    this.validateMessage(value);
    return value;
  }
}
