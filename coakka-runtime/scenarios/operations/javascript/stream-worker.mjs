// Open, use and retire both Bun stream mailboxes on this worker.
import * as runtime from "coakka-runtime-bun";
import { stream } from "./lanes.mjs";

await stream(runtime);
