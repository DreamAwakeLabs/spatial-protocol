import { DaspValidator, type JsonObject } from "./validation.js";

export interface JsonTextTransport {
  send(data: string): Promise<void> | void;
  receive(): Promise<string | Uint8Array>;
  close(): Promise<void> | void;
}

export class DaspTransportError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "DaspTransportError";
  }
}

export class DaspClient {
  constructor(
    readonly transport: JsonTextTransport,
    readonly validator: DaspValidator,
  ) {}

  async send(message: JsonObject): Promise<void> {
    this.validator.validateMessage(message);
    await this.transport.send(JSON.stringify(message));
  }

  async receive(): Promise<JsonObject> {
    const encoded = await this.transport.receive();
    if (typeof encoded !== "string") {
      throw new DaspTransportError("DASP WebSocket messages must use UTF-8 text frames");
    }
    return this.validator.parseMessage(encoded);
  }

  async close(): Promise<void> {
    await this.transport.close();
  }
}
