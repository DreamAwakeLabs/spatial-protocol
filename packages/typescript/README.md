# Dream Awake DASP TypeScript package

This package provides a runtime-neutral validator/client core and Node.js
resource adapters for DASP v0.1.

```typescript
import { DaspClient } from "@dreamawake/dasp";
import { createBundledValidator } from "@dreamawake/dasp/node";

const validator = createBundledValidator();
const client = new DaspClient(transport, validator);
await client.send(message);
const response = await client.receive();
```

The package tarball contains the exact schemas, message-kind catalog, and
language-neutral fixtures used by the Python package and repository CI.

From this repository:

```bash
npm --prefix packages/typescript install
npm --prefix packages/typescript test
node packages/typescript/dist/fixtures.js
```
