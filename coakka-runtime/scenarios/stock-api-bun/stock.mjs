import * as http from "coakka-http-runtime-bun";
import * as messaging from "coakka-runtime-bun";
import * as logging from "coakka-logger-bun";
import { runStock } from "../stock-api-node/application.mjs";

await runStock(http, messaging, logging);
