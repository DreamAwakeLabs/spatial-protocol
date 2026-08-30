import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import test from "node:test";

import {
  DaspClient,
  DaspTransportError,
  DaspValidationError,
} from "../dist/index.js";
import { runBundledFixtures } from "../dist/fixtures.js";
import { createBundledValidator } from "../dist/node.js";

const repositoryRoot = resolve(import.meta.dirname, "../../..");

function loadFixture(relativePath) {
  return JSON.parse(readFileSync(join(repositoryRoot, "fixtures", relativePath), "utf8"));
}

class MemoryTransport {
  constructor(incoming = []) {
    this.incoming = [...incoming];
    this.sent = [];
    this.closed = false;
  }

  send(data) {
    this.sent.push(data);
  }

  async receive() {
    return this.incoming.shift();
  }

  close() {
    this.closed = true;
  }
}

test("validates core and extension messages", () => {
  const validator = createBundledValidator();
  const message = loadFixture("valid/action-request-look-at.json");
  validator.validateMessage(message);
  validator.validateMessage({ ...message, kind: "x.dreamawake.experimental" });
});

test("rejects invalid and unknown core messages", () => {
  const validator = createBundledValidator();
  assert.throws(
    () => validator.validateMessage(loadFixture("invalid/action-request-missing-ttl.json")),
    DaspValidationError,
  );
  const message = loadFixture("valid/action-request-look-at.json");
  assert.throws(
    () => validator.validateMessage({ ...message, kind: "future.message" }),
    DaspValidationError,
  );
});

test("runs every shared fixture", () => {
  const summary = runBundledFixtures();
  assert.equal(summary.total, summary.valid + summary.invalid);
  assert.equal(summary.failures.length, 0);
  assert.ok(summary.valid >= 20);
  assert.ok(summary.invalid >= 20);
});

test("validates client send and receive", async () => {
  const message = loadFixture("valid/action-request-look-at.json");
  const transport = new MemoryTransport([JSON.stringify(message)]);
  const client = new DaspClient(transport, createBundledValidator());

  await client.send(message);
  assert.deepEqual(await client.receive(), message);
  assert.deepEqual(JSON.parse(transport.sent[0]), message);
  await client.close();
  assert.equal(transport.closed, true);
});

test("rejects binary transport frames", async () => {
  const transport = new MemoryTransport([new Uint8Array()]);
  const client = new DaspClient(transport, createBundledValidator());
  await assert.rejects(() => client.receive(), DaspTransportError);
});
