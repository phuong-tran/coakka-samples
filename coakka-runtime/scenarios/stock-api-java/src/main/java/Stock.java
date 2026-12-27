import coakka.http.BodyPolicy;
import coakka.http.DrainException;
import coakka.http.DrainState;
import coakka.http.Header;
import coakka.http.Headers;
import coakka.http.Request;
import coakka.http.Response;
import coakka.http.Responses;
import coakka.http.ResultCode;
import coakka.http.Service;
import coakka.http.ServiceBuilder;
import coakka.http.ServiceStartupException;
import coakka.logger.jvm.CoakkaLoggerLevel;
import coakka.logger.jvm.CoakkaLoggerStatus;
import coakka.logger.jvm.JvmLogger;
import coakka.logger.jvm.JvmLoggerSpec;
import coakka.logger.jvm.LoggerStatusException;
import coakka.v2.connector.ConnectorOrchestrator;
import coakka.v2.connector.DeadletterException;
import coakka.v2.connector.RuntimeAskTimeoutException;
import coakka.v2.connector.RuntimeClient;
import coakka.v2.connector.RuntimeStartSpec;
import coakka.v2.connector.protocol.ConnectorDeadletterReason;
import coakka.v2.connector.protocol.ConnectorDeliveryHint;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;

public final class Stock implements AutoCloseable {
    private static final String HOST = "127.0.0.1";
    private static final String TARGET = "inventory.lookup";
    private static final String REQUEST_ID = "x-correlation-id";
    private static final String CATEGORY = "stock.lookup";
    private static final BodyPolicy BODY = new BodyPolicy(true, true, true, false, false, 64);

    private final boolean failures;
    private final Set<String> seen = new HashSet<>();
    private List<String> expectedLogs;
    private final JvmLogger logger =
            JvmLogger.start(
                    null, new JvmLoggerSpec("stock-api", 2, 64, 256, CoakkaLoggerLevel.INFO));
    private ConnectorOrchestrator runtime;
    private Service service;
    private ServiceStartupException retainedStartup;

    private Stock(boolean failures) {
        this.failures = failures;
    }

    private void start() {
        var spec =
                new RuntimeStartSpec(
                        "shop", "local-shop", List.of(RuntimeClient.localRoute(TARGET)));
        runtime = ConnectorOrchestrator.start(spec);
        runtime.registerTextHandler(TARGET, sku -> sku.equals("tea") ? "7" : "unknown");

        var builder =
                new ServiceBuilder()
                        .listen(HOST, 0)
                        .route("POST", "/stock", BODY, request -> stock(request, TARGET));
        if (failures) {
            // Only this test endpoint asks for an unregistered target.
            builder.route(
                    "POST", "/stock/missing", BODY, request -> stock(request, "inventory.missing"));
        }
        try {
            service = builder.start();
        } catch (ServiceStartupException failure) {
            // If startup cleanup was refused, the exception owns the service until close.
            retainedStartup = failure;
            throw failure;
        }
    }

    private static boolean routeMiss(Throwable cause, String target) {
        if (!(cause instanceof DeadletterException failure)) {
            return false;
        }
        var event = failure.getDeadletter();
        var request = event.getOriginalEnvelope();
        return event.getReason().equals(ConnectorDeadletterReason.ROUTE_MISS)
                && request != null
                && target.equals(request.getTarget());
    }

    // Only a generated UUID and an integer enter this JSON record.
    private static String message(String id, int status) {
        return "{\"requestId\":\"" + id + "\",\"status\":" + status + "}";
    }

    private Response stock(Request request, String target) {
        String id = UUID.randomUUID().toString();
        String sku = new String(request.bytes(), StandardCharsets.UTF_8);
        int status;
        String body;
        try {
            body =
                    runtime.getJava()
                            .askText(
                                    "stock-api",
                                    target,
                                    sku,
                                    1000,
                                    "stock",
                                    ConnectorDeliveryHint.ROUTER_DEFAULT)
                            .get(3, TimeUnit.SECONDS);
            status = body.equals("unknown") ? 404 : 200;
        } catch (ExecutionException failure) {
            Throwable cause = failure.getCause();
            if (!routeMiss(cause, target) && !(cause instanceof RuntimeAskTimeoutException)) {
                throw new IllegalStateException("Stock lookup failed", cause);
            }
            status = 503;
            body = "unavailable";
        } catch (TimeoutException stalled) {
            // The longer Java wait is a guard. Only Runtime can report a delivery timeout.
            throw new IllegalStateException("Runtime completion stalled", stalled);
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("Stock lookup interrupted", interrupted);
        }

        // A full queue loses the log record but leaves the reply intact.
        try {
            if (logger.info(CATEGORY, message(id, status)) == null) {
                throw new IllegalStateException("Unexpected INFO filter");
            }
        } catch (LoggerStatusException error) {
            if (error.getStatus() != CoakkaLoggerStatus.QUEUE_FULL) {
                throw error;
            }
        }
        return Responses.text(body, status, Headers.of(new Header(REQUEST_ID, id)));
    }

    private void check() throws IOException, InterruptedException {
        var client =
                HttpClient.newBuilder()
                        .version(HttpClient.Version.HTTP_1_1)
                        .proxy(HttpClient.Builder.NO_PROXY)
                        .connectTimeout(Duration.ofSeconds(4))
                        .build();
        if (failures) {
            post(client, "/stock", "x".repeat(65), 413, "request body too large\n");
            String missing = post(client, "/stock/missing", "tea", 503, "unavailable");
            String recovery = post(client, "/stock", "tea", 200, "7");
            expectedLogs = List.of(missing, recovery);
        } else {
            String first = post(client, "/stock", "tea", 200, "7");
            String second = post(client, "/stock", "ink", 404, "unknown");
            post(client, "/stock", "tea", 200, "7");
            // Read the first record only after the third write was refused.
            if (logger.stats().getDroppedCount() != 1 || !first.equals(readOne())) {
                throw new IllegalStateException("Expected one drop and the first stock record");
            }
            String fourth = post(client, "/stock", "tea", 200, "7");
            expectedLogs = List.of(second, fourth);
        }

        // A timeout could also yield 503. Confirm the matched route miss and the replies.
        var stats = runtime.clientStats();
        int misses = failures ? 1 : 0;
        if (runtime.stats().getRouteMissCount() != misses
                || stats.getMatchedDeadletters() != misses
                || stats.getMatchedResponses() != (failures ? 1 : 4)
                || stats.getPendingRequests() != 0) {
            throw new IllegalStateException("Unexpected Runtime delivery counters");
        }
    }

    private String post(
            HttpClient client, String path, String sku, int expected, String expectedBody)
            throws IOException, InterruptedException {
        var url = URI.create("http://" + HOST + ":" + service.getPort() + path);
        var request =
                HttpRequest.newBuilder(url)
                        .timeout(Duration.ofSeconds(4))
                        .header("content-type", "text/plain")
                        .POST(HttpRequest.BodyPublishers.ofString(sku))
                        .build();
        var response =
                client.send(request, HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
        int status = response.statusCode();
        if (response.version() != HttpClient.Version.HTTP_1_1
                || status != expected
                || !response.body().equals(expectedBody)) {
            throw new IllegalStateException(
                    "Unexpected response " + response + " " + response.body());
        }
        var ids = response.headers().allValues(REQUEST_ID);
        if (status == 413) {
            if (!ids.isEmpty()) {
                throw new IllegalStateException("Rejected body received a handler ID");
            }
            System.out.println("HTTP oversized " + status);
            return null;
        }
        if (ids.size() != 1) {
            throw new IllegalStateException("Expected one request ID");
        }
        String id = ids.get(0);
        UUID uuid = UUID.fromString(id);
        if (uuid.version() != 4 || !uuid.toString().equals(id) || !seen.add(id)) {
            throw new IllegalStateException("Invalid or repeated request ID");
        }
        System.out.println("HTTP " + sku + " " + status + " " + response.body() + " " + id);
        return message(id, status);
    }

    private String readOne() {
        var record = logger.poll();
        if (record == null || !CATEGORY.equals(record.getCategory())) {
            throw new IllegalStateException("Missing stock record");
        }
        System.out.println("LOG " + record.getMessage());
        return record.getMessage();
    }

    private void report() {
        int remaining = logger.stats().getQueueDepth();
        var actual = new ArrayList<String>();
        for (int i = 0; i < remaining; i++) {
            actual.add(readOne());
        }
        var stats = logger.stats();
        System.out.println(
                "Logger emitted="
                        + stats.getEmittedCount()
                        + " delivered="
                        + stats.getDeliveredCount()
                        + " dropped="
                        + stats.getDroppedCount());
        // Still drain on a client error. Compare the full trace only after the last response.
        if (expectedLogs != null
                && (!actual.equals(expectedLogs)
                        || stats.getQueueDepth() != 0
                        || stats.getQueueHighWatermark() != 2
                        || stats.getEmittedCount() != (failures ? 2 : 3)
                        || stats.getDeliveredCount() != stats.getEmittedCount()
                        || stats.getDroppedCount() != (failures ? 0 : 1))) {
            throw new IllegalStateException("Unexpected stock records or counters");
        }
    }

    private void stop() throws InterruptedException, TimeoutException, ExecutionException {
        // A close timeout can leave handlers using both dependencies. Retry once and keep
        // them alive if cleanup still cannot finish. DrainException follows completed cleanup.
        DrainException drainFailure = null;
        try {
            if (retainedStartup != null) {
                retainedStartup.close();
            } else if (service != null) {
                try {
                    service.close();
                } catch (TimeoutException busy) {
                    service.close();
                }
            }
        } catch (DrainException failed) {
            drainFailure = failed;
        }

        try (logger) {
            try {
                if (service != null) {
                    report();
                }
                if (drainFailure != null) {
                    throw drainFailure;
                }
                if (service != null) {
                    var drain = service.drainOutcome();
                    if (drain.getState() != DrainState.COMPLETE
                            || drain.getStatus() != ResultCode.OK) {
                        throw new IllegalStateException("Unexpected HTTP drain " + drain);
                    }
                    Throwable failure = service.pollError();
                    if (failure != null) {
                        throw new IllegalStateException("HTTP handler failed", failure);
                    }
                }
            } finally {
                if (runtime != null) {
                    runtime.getJava().shutdown().get(5, TimeUnit.SECONDS);
                }
            }
        }
    }

    @Override
    public void close() {
        try {
            stop();
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("Shutdown interrupted", interrupted);
        } catch (TimeoutException | ExecutionException failure) {
            throw new IllegalStateException("Shutdown failed", failure);
        }
    }

    public static void main(String[] args) throws IOException, InterruptedException {
        if (args.length > 1 || (args.length == 1 && !args[0].equals("--failures"))) {
            throw new IllegalArgumentException("Usage: Stock [--failures]");
        }
        try (var app = new Stock(args.length == 1)) {
            app.start();
            app.check();
        }
    }
}
