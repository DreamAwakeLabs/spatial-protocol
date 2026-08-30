#!/usr/bin/env node
import { readFileSync, realpathSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

import { bundledResourceDirectory, createBundledValidator } from "./node.js";

interface FixtureCase {
  name: string;
  schema: string;
  instance: string;
  valid: boolean;
}

interface FixtureManifest {
  cases: FixtureCase[];
}

export interface FixtureFailure {
  name: string;
  instance: string;
  reason: string;
}

export interface FixtureSummary {
  total: number;
  valid: number;
  invalid: number;
  failures: FixtureFailure[];
}

function readJson(path: string): unknown {
  return JSON.parse(readFileSync(path, "utf8"));
}

export function runBundledFixtures(): FixtureSummary {
  const fixtureRoot = join(bundledResourceDirectory(), "fixtures");
  const manifest = readJson(join(fixtureRoot, "manifest.json")) as FixtureManifest;
  const validator = createBundledValidator();
  const failures: FixtureFailure[] = [];
  let valid = 0;
  let invalid = 0;

  for (const fixture of manifest.cases) {
    const instance = readJson(join(fixtureRoot, fixture.instance));
    const issues = validator.issues(instance, fixture.schema);
    if (fixture.valid) {
      valid += 1;
      if (issues.length > 0) {
        failures.push({
          name: fixture.name,
          instance: fixture.instance,
          reason: issues.map((issue) => `${issue.path}: ${issue.message}`).join("; "),
        });
      }
    } else {
      invalid += 1;
      if (issues.length === 0) {
        failures.push({
          name: fixture.name,
          instance: fixture.instance,
          reason: "invalid fixture unexpectedly passed",
        });
      }
    }
  }

  return { total: manifest.cases.length, valid, invalid, failures };
}

if (
  process.argv[1] !== undefined &&
  realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)
) {
  const summary = runBundledFixtures();
  for (const failure of summary.failures) {
    console.error(`FAIL ${failure.instance}: ${failure.reason}`);
  }
  console.log(
    `DASP fixtures: ${summary.total} total, ${summary.valid} valid, ` +
      `${summary.invalid} invalid, ${summary.failures.length} failures`,
  );
  process.exitCode = summary.failures.length === 0 ? 0 : 1;
}
