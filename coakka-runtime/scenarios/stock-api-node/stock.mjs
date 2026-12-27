import * as http from "coakka-http-runtime-node";
import * as messaging from "coakka-runtime-node";
import * as logging from "coakka-logger-node";
import { runStock } from "./application.mjs";

await runStock(http, messaging, logging);
