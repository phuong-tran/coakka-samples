# Spring Boot to Go Customer CRUD

The web service uses JVM Runtime 2.5.2. For the current 3.4.1
[Spring Boot example](../framework-registry/README.md#spring-boot), use the registry build.

This scenario runs:

| Service | Language | Role | HTTP | Runtime target | Runtime endpoint |
| --- | --- | --- | --- | --- | --- |
| `customer-web` | JVM / Spring Boot | browser UI and HTTP API | `8081` | `samples.customer.frontend` | `127.0.0.1:19121` |
| `customer-store-go` | Go | headless in-memory customer table | none | `samples.customer.store` | `127.0.0.1:19122` |

The Spring Boot web service reuses the same customer UI/API from the
Spring-to-Spring scenario. The Go store uses the published
`github.com/phuong-tran/coakka-runtime-go` module at `v1.7.1` and runs as a
headless message handler.

## Runtime Transport Note

This scenario expects a runtime with cross-process delivery enabled v2 artifact. The web service
sends business requests only through the runtime route. There is no Go store
REST fallback, so delivery failures are returned explicitly instead of being
hidden by HTTP fallback behavior.

The web UI is shared with the Spring-to-Spring scenario. Store state is visible
only through the web service list action, which is also a runtime message.

## Run

Use Bash on a POSIX system with JDK 17 and Go 1.22 or later.
Startup requires Python 3 (`python3` or the interpreter set in `COAKKA_PYTHON`).
The `dev` command checks ports 8081, 19121 and 19122 before building. If a
port is occupied, startup stops and names the port. Leave its owner running
and retry when the port is free.

To check the build, run this from the sample directory.

```sh
bash run.sh
```

The default command is `check`: it builds the Spring Boot web jar and compiles
the Go store against the published connector package without keeping servers
running.

To start the services, run:

```sh
bash run.sh dev
```

This prepares the Go store, builds the Spring Boot web jar, and starts both
processes. To run services manually, use separate terminals:

```sh
bash run.sh store
bash run.sh web
```

Open:

- Customer Web: `http://localhost:8081`

## Smoke

With both services running:

```sh
bash run.sh smoke
```

The smoke creates, updates, lists, and deletes a customer through the web API.
It also verifies diagnostics and the intentional route-miss behavior.

## Check Without Running Servers

```sh
bash run.sh check
```

This builds the Spring Boot web jar and formats/compiles the Go store against
the published connector package inside a temporary workspace.

## Stop

Press Ctrl+C in the terminal running `bash run.sh dev`. If you launched the
services separately, press Ctrl+C in each terminal, starting with `web`,
then `store`. The standalone `stop` command only prints instructions.
It never stops a process by port.
