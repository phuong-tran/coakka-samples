import coakka.v2.connector.ConnectorOrchestrator;
import coakka.v2.connector.RuntimeClient;
import coakka.v2.connector.RuntimeEndpointFlags;
import coakka.v2.connector.RuntimeEndpointSpec;
import coakka.v2.connector.RuntimeNetworkConfig;
import coakka.v2.connector.RuntimeRouteFlags;
import coakka.v2.connector.RuntimeRouteSpec;
import coakka.v2.connector.RuntimeRouteStrategy;
import coakka.v2.connector.RuntimeStartSpec;
import coakka.v2.connector.protocol.ConnectorDeliveryHint;

import java.nio.file.Path;
import java.util.HexFormat;
import java.util.List;
import java.util.concurrent.TimeUnit;

public final class Warehouse {
    private static final String TARGET = "warehouse.bin";
    private static final String NOTICE = "stock.changed:tea:7";
    private static final String LOCAL = "127.0.0.1";
    private static final String USAGE =
            "Usage: Warehouse worker HOST PORT A|B, client|publish HOST PORT, replicas|reload"
                    + " PORT_A PORT_B, file ROOT SHA256HEX, pressure ROOT, or stream";

    private static ConnectorOrchestrator start(
            String node, RuntimeRouteSpec route, RuntimeNetworkConfig network) {
        // The Java network constructor requires the preceding arguments. Retain their package
        // defaults.
        var base = new RuntimeStartSpec("warehouse-demo", node, List.of(route));
        return ConnectorOrchestrator.start(
                new RuntimeStartSpec(
                        base.getSystemName(),
                        node,
                        base.getQueueCapacity(),
                        base.getStrictNoDrop(),
                        base.getGeneration(),
                        base.getOverloadPolicy(),
                        base.getRoutes(),
                        base.getConnectionStrategy(),
                        base.getSecurity(),
                        network));
    }

    private static int port(String input) {
        int port = Integer.parseInt(input);
        if (port < 1 || port > 65535)
            throw new IllegalArgumentException("PORT must be between 1 and 65535");
        return port;
    }

    private static RuntimeEndpointSpec endpoint(String host, String number) {
        return new RuntimeEndpointSpec(host, port(number), 1, RuntimeEndpointFlags.NONE);
    }

    private static RuntimeRouteSpec route(RuntimeEndpointSpec... endpoints) {
        var strategy =
                endpoints.length == 1
                        ? RuntimeRouteStrategy.SINGLE_OWNER
                        : RuntimeRouteStrategy.WEIGHTED_ROUND_ROBIN;
        return new RuntimeRouteSpec(
                TARGET, List.of(endpoints), strategy, "", RuntimeRouteFlags.NONE);
    }

    private static String handle(String request, String label) {
        if (request.equals("locate")) return label;
        if (request.equals(NOTICE)) {
            // The log is the sample's record of this notification. Acknowledge it after recording.
            System.out.println("RECEIVED " + request);
            System.out.flush();
            return "recorded";
        }
        return "unknown";
    }

    private static void worker(String host, int port, String label) throws Exception {
        if (!List.of("A", "B").contains(label)) throw new IllegalArgumentException(USAGE);
        var network = RuntimeNetworkConfig.networkNode(host, port, host, port);
        var runtime = start("bin-" + label, RuntimeClient.localRoute(TARGET, port), network);
        try {
            runtime.registerTextHandler(TARGET, request -> handle(request, label));
            var active = runtime.networkConfig();
            System.out.println("READY " + active.getBindHost() + ":" + active.getBindPort());
            System.out.flush();
            int next;
            do {
                next = System.in.read();
            } while (next != -1 && next != '\n');
        } finally {
            runtime.getJava().shutdown().get(5, TimeUnit.SECONDS);
        }
    }

    private static String ask(ConnectorOrchestrator runtime, String request) throws Exception {
        return runtime.getJava()
                .askText(
                        "store",
                        TARGET,
                        request,
                        3000,
                        "warehouse",
                        ConnectorDeliveryHint.ROUTER_DEFAULT)
                .get(5, TimeUnit.SECONDS);
    }

    private static String locate(ConnectorOrchestrator runtime) throws Exception {
        String label = ask(runtime, "locate");
        if (!List.of("A", "B").contains(label))
            throw new IllegalStateException("Unexpected bin: " + label);
        return label;
    }

    private static void replicas(ConnectorOrchestrator runtime) throws Exception {
        int countA = 0;
        for (int i = 0; i < 4; i++) {
            String bin = locate(runtime);
            System.out.println("BIN " + bin);
            if (bin.equals("A")) countA++;
        }
        if (countA != 2) throw new IllegalStateException("Expected two replies from each bin");
    }

    private static void reload(
            ConnectorOrchestrator runtime, RuntimeRouteSpec first, RuntimeRouteSpec second)
            throws Exception {
        if (!locate(runtime).equals("A")) throw new IllegalStateException("Expected bin A");
        runtime.applySnapshot(2, List.of(second), "store");
        if (!locate(runtime).equals("B")) throw new IllegalStateException("Expected bin B");
        var before = runtime.stats();
        try {
            runtime.applySnapshot(1, List.of(first), "store");
        } catch (IllegalStateException refused) {
            // JVM 3.4.1 has no structured cause on this exception. Verify Core's rejection and
            // active route.
            var after = runtime.stats();
            if (before.getAppliedGeneration() != 2
                    || after.getAppliedGeneration() != 2
                    || after.getControlRejectedCount() != before.getControlRejectedCount() + 1
                    || !locate(runtime).equals("B")) throw refused;
            System.out.println(
                    "generation="
                            + after.getAppliedGeneration()
                            + " rejected="
                            + after.getControlRejectedCount());
            return;
        }
        throw new IllegalStateException("Stale snapshot was accepted");
    }

    private static String caller(String mode, String first, String second) throws Exception {
        boolean pair = mode.equals("replicas") || mode.equals("reload");
        var a = pair ? endpoint(LOCAL, first) : endpoint(first, second);
        var b = pair ? endpoint(LOCAL, second) : null;
        var initial = mode.equals("replicas") ? route(a, b) : route(a);
        var runtime = start("store-client", initial, RuntimeNetworkConfig.outboundOnly());
        try {
            switch (mode) {
                case "client" -> {
                    return "BIN " + locate(runtime);
                }
                case "publish" -> {
                    if (!ask(runtime, NOTICE).equals("recorded"))
                        throw new IllegalStateException("No acknowledgment");
                }
                case "replicas" -> replicas(runtime);
                case "reload" -> reload(runtime, initial, route(b));
                default -> throw new IllegalArgumentException(USAGE);
            }
        } finally {
            runtime.getJava().shutdown().get(5, TimeUnit.SECONDS);
        }
        return "PASS " + mode;
    }

    public static void main(String[] args) throws Exception {
        String mode = args.length == 0 ? "" : args[0];
        int expected =
                switch (mode) {
                    case "worker" -> 4;
                    case "client", "publish", "replicas", "reload", "file" -> 3;
                    case "pressure" -> 2;
                    case "stream" -> 1;
                    default -> throw new IllegalArgumentException(USAGE);
                };
        if (args.length != expected) throw new IllegalArgumentException(USAGE);
        switch (mode) {
            case "worker" -> {
                worker(args[1], port(args[2]), args[3]);
                System.out.println("STOPPED");
            }
            case "client", "publish", "replicas", "reload" ->
                    System.out.println(caller(mode, args[1], args[2]));
            case "file" -> {
                Transfers.file(Path.of(args[1]).toAbsolutePath(), HexFormat.of().parseHex(args[2]));
                System.out.println("PASS file");
            }
            case "pressure" -> {
                Transfers.pressure(Path.of(args[1]).toAbsolutePath());
                System.out.println("PASS pressure");
            }
            case "stream" -> {
                Frames.run();
                System.out.println("PASS stream");
            }
        }
    }
}
