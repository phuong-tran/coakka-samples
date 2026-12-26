import coakka.v2.connector.ConnectorOrchestrator;
import coakka.v2.connector.DeadletterException;
import coakka.v2.connector.RuntimeAskTimeoutException;
import coakka.v2.connector.RuntimeClient;
import coakka.v2.connector.RuntimeEndpointFlags;
import coakka.v2.connector.RuntimeEndpointSpec;
import coakka.v2.connector.RuntimeNetworkConfig;
import coakka.v2.connector.RuntimeRouteFlags;
import coakka.v2.connector.RuntimeRouteSpec;
import coakka.v2.connector.RuntimeRouteStrategy;
import coakka.v2.connector.RuntimeStartSpec;
import coakka.v2.connector.protocol.ConnectorDeadletterReason;
import coakka.v2.connector.protocol.ConnectorDeliveryHint;

import java.io.IOException;
import java.util.List;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.TimeUnit;

public final class StockCheck {
    private static final String HOST = "127.0.0.1";
    private static final String TARGET = "inventory.stock";
    private static final String MISSING = "inventory.missing";
    private static final String USAGE =
            "Usage: StockCheck local|miss or StockCheck"
                    + " client|worker|slow-worker|unavailable|deadline PORT";

    private static String stock(String request) {
        return request.equals("sku:tea") ? "available:7" : "unknown-sku";
    }

    private static RuntimeStartSpec configuration(String mode, int port) {
        if (mode.equals("local") || mode.equals("miss")) {
            return new RuntimeStartSpec(
                    "stock-demo", "stock-client", List.of(RuntimeClient.localRoute(TARGET)));
        }
        if (mode.equals("worker") || mode.equals("slow-worker")) {
            return networked(
                    "stock-worker",
                    RuntimeClient.localRoute(TARGET, port),
                    RuntimeNetworkConfig.networkNode(HOST, port, HOST, port));
        }
        var worker = new RuntimeEndpointSpec(HOST, port, 1, RuntimeEndpointFlags.NONE);
        var route =
                new RuntimeRouteSpec(
                        TARGET,
                        List.of(worker),
                        RuntimeRouteStrategy.SINGLE_OWNER,
                        "",
                        RuntimeRouteFlags.NONE);
        return networked("stock-client", route, RuntimeNetworkConfig.outboundOnly());
    }

    private static RuntimeStartSpec networked(
            String node, RuntimeRouteSpec route, RuntimeNetworkConfig network) {
        // Java's network overload also takes the earlier constructor arguments.
        // Keep their package defaults and supply only the network choice.
        var spec = new RuntimeStartSpec("stock-demo", node, List.of(route));
        return new RuntimeStartSpec(
                spec.getSystemName(),
                spec.getNodeId(),
                spec.getQueueCapacity(),
                spec.getStrictNoDrop(),
                spec.getGeneration(),
                spec.getOverloadPolicy(),
                spec.getRoutes(),
                spec.getConnectionStrategy(),
                spec.getSecurity(),
                network);
    }

    private static String slowStock(String request) {
        // Only this demonstration holds the handler beyond the caller's budget.
        System.out.println("HANDLING");
        System.out.flush();
        try {
            Thread.sleep(1200);
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("Stock check interrupted", interrupted);
        }
        return stock(request);
    }

    private static void worker(ConnectorOrchestrator runtime, boolean slow) throws IOException {
        runtime.registerTextHandler(TARGET, slow ? StockCheck::slowStock : StockCheck::stock);
        var network = runtime.networkConfig();
        System.out.println("READY " + network.getBindHost() + ":" + network.getBindPort());
        System.out.flush();
        int next;
        do {
            next = System.in.read();
        } while (next != -1 && next != '\n');
    }

    private static String ask(
            ConnectorOrchestrator runtime, String target, String request, long timeoutMs)
            throws Exception {
        // Only Runtime's typed outcome proves expiry. This longer Java wait
        // protects the example against a stalled completion and must fail it.
        return runtime.getJava()
                .askText(
                        "store",
                        target,
                        request,
                        timeoutMs,
                        "stock",
                        ConnectorDeliveryHint.ROUTER_DEFAULT)
                .get(5, TimeUnit.SECONDS);
    }

    private static void verifyStock(ConnectorOrchestrator runtime) throws Exception {
        String tea = ask(runtime, TARGET, "sku:tea", 3000);
        String ink = ask(runtime, TARGET, "sku:ink", 3000);
        if (!tea.equals("available:7") || !ink.equals("unknown-sku")) {
            throw new IllegalStateException("Unexpected stock replies");
        }
        System.out.println("sku:tea -> " + tea);
        System.out.println("sku:ink -> " + ink);
    }

    private static void verifyFailure(ConnectorOrchestrator runtime, String mode) throws Exception {
        String target = mode.equals("miss") ? MISSING : TARGET;
        try {
            ask(runtime, target, "sku:tea", mode.equals("deadline") ? 350 : 3000);
            throw new IllegalStateException("Expected failure for " + mode);
        } catch (ExecutionException failure) {
            Throwable cause = failure.getCause();
            if (cause instanceof RuntimeAskTimeoutException && !mode.equals("miss")) {
                System.out.println("RuntimeAskTimeoutException target=" + target);
                return;
            }
            if (cause instanceof DeadletterException delivery) {
                var deadletter = delivery.getDeadletter();
                var reason = deadletter.getReason();
                boolean expected =
                        switch (mode) {
                            case "miss" -> reason.equals(ConnectorDeadletterReason.ROUTE_MISS);
                            case "unavailable" ->
                                    reason.equals(ConnectorDeadletterReason.REMOTE_TRANSPORT_FAILED)
                                            || reason.equals(
                                                    ConnectorDeadletterReason.ENDPOINT_UNAVAILABLE)
                                            || reason.equals(
                                                    ConnectorDeadletterReason.REMOTE_REPLY_TIMEOUT);
                            case "deadline" ->
                                    reason.equals(ConnectorDeadletterReason.REMOTE_REPLY_TIMEOUT);
                            default -> false;
                        };
                var original = deadletter.getOriginalEnvelope();
                if (expected && original != null && target.equals(original.getTarget())) {
                    System.out.println(
                            "Deadletter target=" + target + " reason=" + reason.getValue());
                    return;
                }
            }
            throw failure;
        }
    }

    public static void main(String[] args) throws Exception {
        String mode = args.length > 0 ? args[0] : "";
        boolean local = mode.equals("local") || mode.equals("miss");
        boolean worker = mode.equals("worker") || mode.equals("slow-worker");
        boolean caller =
                mode.equals("client") || mode.equals("unavailable") || mode.equals("deadline");
        if ((!local && !worker && !caller) || args.length != (local ? 1 : 2)) {
            throw new IllegalArgumentException(USAGE);
        }
        int port = local ? 0 : Integer.parseInt(args[1]);
        if (!local && (port < 1 || port > 65535)) {
            throw new IllegalArgumentException("PORT must be between 1 and 65535");
        }

        var runtime = ConnectorOrchestrator.start(configuration(mode, port));
        Throwable primary = null;
        try {
            if (local) {
                runtime.registerTextHandler(TARGET, StockCheck::stock);
            }
            switch (mode) {
                case "worker", "slow-worker" -> worker(runtime, mode.equals("slow-worker"));
                case "local", "client" -> verifyStock(runtime);
                default -> verifyFailure(runtime, mode);
            }
        } catch (Exception | Error failure) {
            primary = failure;
            throw failure;
        } finally {
            // The Java facade reports completion asynchronously. Preserve any
            // delivery failure if shutdown also fails.
            try {
                runtime.getJava().shutdown().get(5, TimeUnit.SECONDS);
            } catch (Exception | Error cleanup) {
                if (primary == null) {
                    throw cleanup;
                }
                primary.addSuppressed(cleanup);
            }
        }
        String label = mode.equals("local") || mode.equals("client") ? "stock" : mode;
        System.out.println(worker ? "STOPPED" : "PASS " + label);
    }
}
