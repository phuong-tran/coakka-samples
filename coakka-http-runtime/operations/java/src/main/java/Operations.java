import coakka.http.BodyPolicy;
import coakka.http.Headers;
import coakka.http.InspectionOptions;
import coakka.http.Limits;
import coakka.http.Listener;
import coakka.http.ListenerProtocol;
import coakka.http.MonitorCategory;
import coakka.http.MonitorCollection;
import coakka.http.MonitorOptions;
import coakka.http.OutboundEndpoint;
import coakka.http.OutboundReason;
import coakka.http.OutboundRequest;
import coakka.http.OutboundStrategy;
import coakka.http.OutboundTarget;
import coakka.http.Responses;
import coakka.http.RouteControlCode;
import coakka.http.RouteRebind;
import coakka.http.ServerSentEvent;
import coakka.http.Service;
import coakka.http.ServiceBuilder;
import coakka.http.StaticMount;
import coakka.http.TlsReloadReason;
import coakka.http.TlsReloadRequest;
import coakka.http.TransportSecurity;
import coakka.http.WebSocketEventKind;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.List;
import java.util.concurrent.atomic.AtomicReference;

public final class Operations {
    private static final String HOST = "127.0.0.1";
    private static final String ORIGIN = "origin";
    private static final long REPLACEMENT = 100;

    private static Limits limits() {
        // Reserve a spare binding for a live switch. Keep the connector's other defaults.
        var defaults = new Limits();
        return new Limits(
                2,
                defaults.getMaxActiveRequests(),
                defaults.getRequestQueueCapacity(),
                defaults.getResponseQueueCapacity(),
                defaults.getMaxRequestBodyBytes(),
                defaults.getMaxResponseBodyBytes(),
                defaults.getMaxTotalRouteMetadataBytes(),
                defaults.getRequestTimeoutMillis(),
                defaults.getShutdownTimeoutMillis(),
                defaults.getResponseWriteTimeoutMillis(),
                defaults.getRequestStreamMaxRetainedItems(),
                8);
    }

    private static Service serve(Path root, int port) {
        var endpoint = new OutboundEndpoint("loopback", HOST, port, HOST + ":" + port);
        var target =
                new OutboundTarget(ORIGIN, 1, OutboundStrategy.SINGLE_OWNER, List.of(endpoint));
        var inspection =
                new InspectionOptions(root.resolve("inspect.token").toString(), 1, 1, true);
        var upload = new BodyPolicy(true, true, true, false, false, 4096);
        // Request.bytes() gives the application a copy. A concurrent download takes a single
        // snapshot.
        var stored = new AtomicReference<byte[]>();
        return new ServiceBuilder()
                .listen(HOST, 0)
                .limits(limits())
                .monitor(
                        new MonitorOptions(
                                MonitorCollection.AGGREGATES,
                                0,
                                0,
                                MonitorCategory.EXCHANGE.getBit(),
                                false,
                                false))
                .outboundTarget(target)
                .staticMount(
                        new StaticMount("/app", root.resolve("public").toString(), "index.html"))
                .get("/version", request -> Responses.text("v1"))
                .get("/api/status", request -> Responses.text("online"))
                .route(
                        "PUT",
                        "/upload",
                        upload,
                        request -> {
                            stored.set(request.bytes());
                            return Responses.empty(204);
                        })
                .get(
                        "/download",
                        request -> {
                            byte[] bytes = stored.get();
                            return bytes == null ? Responses.empty(404) : Responses.bytes(bytes);
                        })
                .get(
                        "/events",
                        request ->
                                Responses.serverSentEvents(
                                        writer ->
                                                writer.write(
                                                        new ServerSentEvent(
                                                                "ready"
                                                                        .getBytes(
                                                                                StandardCharsets
                                                                                        .UTF_8)))))
                .webSocket(
                        "/socket",
                        request ->
                                Responses.webSocket(
                                        (session, event) -> {
                                            if (event.getKind() == WebSocketEventKind.TEXT) {
                                                session.sendText(
                                                        new String(
                                                                event.bytes(),
                                                                StandardCharsets.UTF_8));
                                            }
                                        }))
                .start(inspection);
    }

    private static Service secure(Path credentials) {
        var listener =
                new Listener(
                        HOST,
                        0,
                        ListenerProtocol.HTTP_1_1,
                        TransportSecurity.MUTUAL_TLS,
                        1,
                        "server-a",
                        credentials.resolve("server.pem").toString(),
                        credentials.resolve("server.key").toString(),
                        credentials.resolve("ca.pem").toString());
        return new ServiceBuilder()
                .listener(listener)
                .get("/api/status", request -> Responses.text("online"))
                .start();
    }

    private static void rotate(Service service, Path credentials) {
        var outcome =
                service.reloadTlsCredentials(
                        new TlsReloadRequest(
                                TransportSecurity.MUTUAL_TLS,
                                1,
                                2,
                                "server-b",
                                credentials.resolve("server.pem").toString(),
                                credentials.resolve("server.key").toString(),
                                credentials.resolve("ca.pem").toString()));
        if (outcome.getReason() != TlsReloadReason.APPLIED
                || !outcome.getChanged()
                || outcome.getEffective().getGeneration() != 2) {
            throw new IllegalStateException("Credential reload failed: " + outcome.getReason());
        }
        System.out.println("ROTATED");
    }

    private static void fetch(Service service) {
        var call =
                service.submitOutbound(
                        new OutboundRequest(
                                ORIGIN, "GET", "/source", new Headers(), new byte[0], 3000));
        // One command at a time. Local wait expiry is not a terminal from the runtime.
        var terminal = service.takeOutbound(5000);
        if (terminal == null || !call.equals(terminal.getCall())) {
            throw new IllegalStateException("Missing or mismatched outbound terminal");
        }
        if (terminal.getReason() == OutboundReason.RESPONSE) {
            if (terminal.getResponseStatus() != 200
                    || !Arrays.equals(
                            terminal.responseBody(), "origin".getBytes(StandardCharsets.UTF_8))) {
                throw new IllegalStateException("Unexpected upstream response");
            }
            System.out.println("FETCH origin");
        } else if (terminal.getReason() == OutboundReason.PROVIDER_FAILURE
                || terminal.getReason() == OutboundReason.DEADLINE_EXCEEDED) {
            System.out.printf(
                    "Outbound %s phase=%s provider=%d%n",
                    terminal.getReason(), terminal.getPhase(), terminal.getProviderCode());
            System.out.println("FETCH failed");
        } else {
            throw new IllegalStateException("Unexpected outbound result: " + terminal.getReason());
        }
    }

    private static void stats(Service service) {
        var health = service.health();
        var stats = service.monitorSnapshot();
        if (!health.getReady() || !stats.getCollecting()) {
            throw new IllegalStateException("Service or monitor is not ready");
        }
        System.out.printf(
                "connections=%d admitted=%d completed=%d%n",
                health.getActiveConnections(),
                stats.getAdmittedRequests(),
                stats.getExchangeCompleted());
        System.out.println("STATS ready");
    }

    private static final class VersionSwitch {
        private final long generation;
        private final long revision;
        private long activation;

        VersionSwitch(Service service) {
            // /version is the first registered route. Retain its initial revision to demonstrate
            // stale writes.
            var initial = service.getRoutes();
            generation = initial.getRouteGeneration();
            revision =
                    initial.getRoutes().stream()
                            .filter(route -> route.getRouteId() == 1)
                            .findFirst()
                            .orElseThrow()
                            .getBindingRevision();
            service.prepareHandler(REPLACEMENT, request -> Responses.text("v2"));
        }

        void apply(Service service) {
            var result =
                    service.rebindHandler(
                            new RouteRebind(++activation, generation, 1, revision, REPLACEMENT));
            if (result.getCode() == RouteControlCode.APPLIED && result.getChanged()) {
                System.out.println("SWITCHED");
            } else if (result.getCode() == RouteControlCode.REVISION_MISMATCH
                    && !result.getChanged()) {
                System.out.println("STALE");
            } else {
                throw new IllegalStateException("Unexpected rebind result: " + result.getCode());
            }
        }
    }

    public static void main(String[] args) throws Exception {
        boolean secure = args.length == 2 && args[0].equals("secure");
        if (!secure && !(args.length == 3 && args[0].equals("serve"))) {
            throw new IllegalArgumentException(
                    "Usage: Operations serve ROOT UPSTREAM_PORT | secure ROOT");
        }
        Path root = Path.of(args[1]).toAbsolutePath().normalize();
        var input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        var service = secure ? secure(root.resolve("a")) : serve(root, Integer.parseInt(args[2]));
        try {
            var version = secure ? null : new VersionSwitch(service);
            if (!secure && service.effectiveLimits().getMaxConnections() != 2) {
                throw new IllegalStateException("Unexpected connection limit");
            }
            System.out.printf(
                    "READY %s://%s:%d%n", secure ? "https" : "http", HOST, service.getPort());
            System.out.flush();
            String command;
            while ((command = input.readLine()) != null && !command.equals("stop")) {
                if (secure && command.equals("rotate")) {
                    rotate(service, root.resolve("b"));
                } else if (!secure && command.equals("fetch")) {
                    fetch(service);
                } else if (!secure && command.equals("stats")) {
                    stats(service);
                } else if (version != null && command.equals("switch")) {
                    version.apply(service);
                } else {
                    throw new IllegalArgumentException("Unknown command for this mode");
                }
                System.out.flush();
            }
        } finally {
            service.close();
        }
        System.out.println("STOPPED");
    }
}
