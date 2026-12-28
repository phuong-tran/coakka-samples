import coakka.http.BodyPolicy;
import coakka.http.Handler;
import coakka.http.Header;
import coakka.http.Headers;
import coakka.http.Request;
import coakka.http.Response;
import coakka.http.Responses;
import coakka.http.Service;
import coakka.http.ServiceBuilder;
import coakka.http.StaticMount;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonElement;
import com.google.gson.JsonParseException;
import com.google.gson.Strictness;

import java.nio.ByteBuffer;
import java.nio.charset.CharacterCodingException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.sql.SQLException;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeoutException;
import java.util.regex.Pattern;

public final class CustomerApi {
    private static final String CUSTOMER_PATH = "/customers/{id}";
    private static final Pattern ID =
            Pattern.compile("[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}");
    private static final Pattern NAME_PADDING =
            Pattern.compile("\\A\\p{IsWhite_Space}+|\\p{IsWhite_Space}+\\z");
    private static final Gson JSON = new GsonBuilder().setStrictness(Strictness.STRICT).create();
    private static final Header CONTENT_TYPE = new Header("content-type", "application/json");
    private static final Headers JSON_HEADERS = Headers.of(CONTENT_TYPE);

    // Core limits the whole body before dispatch. Accept absent and ordinary
    // content types here. This example does not process forms or multipart data.
    private static final BodyPolicy BODY = new BodyPolicy(true, true, true, false, false, 4096);

    private final CustomerRepository customers;

    private CustomerApi(CustomerRepository customers) {
        this.customers = customers;
    }

    private Service start(int port) {
        ServiceBuilder builder = new ServiceBuilder().listen("127.0.0.1", port);
        String web = System.getenv("CUSTOMER_WEB");
        if (web != null && !web.isEmpty()) {
            builder.staticMount(new StaticMount(
                    "/app", Path.of(web, "app").toString(),
                    "index.html", "no-cache", "index.html", false));
            builder.staticMount(new StaticMount(
                    "/assets", Path.of(web, "assets").toString(),
                    null, "public, max-age=31536000, immutable", null, false));
        }
        return builder
                .get("/customers", handle(request -> json(200, customers.list())))
                .route("POST", "/customers", BODY, handle(this::create))
                .get(CUSTOMER_PATH, withId(this::find))
                .route("PUT", CUSTOMER_PATH, BODY, withId(this::update))
                .delete(CUSTOMER_PATH, withId(this::delete))
                .start();
    }

    private Response create(Request request) throws SQLException {
        String name = readName(request);
        if (name == null) {
            return error(400, "invalid_name");
        }
        var customer = new CustomerRepository.Customer(UUID.randomUUID().toString(), name);
        customers.insert(customer);
        var location = new Header("location", "/customers/" + customer.id());
        return Responses.bytes(
                JSON.toJson(customer).getBytes(StandardCharsets.UTF_8),
                201,
                Headers.of(CONTENT_TYPE, location));
    }

    private Response find(String id, Request request) throws SQLException {
        return customers
                .find(id)
                .map(customer -> json(200, customer))
                .orElseGet(() -> error(404, "customer_not_found"));
    }

    private Response update(String id, Request request) throws SQLException {
        String name = readName(request);
        if (name == null) {
            return error(400, "invalid_name");
        }
        var customer = new CustomerRepository.Customer(id, name);
        return customers.update(customer) ? json(200, customer) : error(404, "customer_not_found");
    }

    private Response delete(String id, Request request) throws SQLException {
        return customers.remove(id) ? Responses.empty(204) : error(404, "customer_not_found");
    }

    @FunctionalInterface
    private interface Operation {
        Response apply(Request request) throws SQLException;
    }

    private static Handler handle(Operation operation) {
        return request -> {
            try {
                return operation.apply(request);
            } catch (SQLException failure) {
                // Do not return database details or classify a failed query as a missing record.
                return error(500, "storage_error");
            }
        };
    }

    @FunctionalInterface
    private interface CustomerOperation {
        Response apply(String id, Request request) throws SQLException;
    }

    private static Handler withId(CustomerOperation operation) {
        return handle(
                request -> {
                    for (var parameter : request.getPathParameters()) {
                        if (parameter.getName().equals("id")) {
                            String id =
                                    new String(parameter.encodedValue(), StandardCharsets.US_ASCII);
                            if (ID.matcher(id).matches()) {
                                return operation.apply(id, request);
                            }
                        }
                    }
                    return error(400, "invalid_id");
                });
    }

    private static String readName(Request request) {
        try {
            // A decoding error must reject the write, even inside an otherwise valid JSON string.
            var text = StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(request.bytes()));
            var input = JSON.fromJson(text.toString(), JsonElement.class);
            if (input == null || !input.isJsonObject()) {
                return null;
            }
            var value = input.getAsJsonObject().get("name");
            if (value == null
                    || !value.isJsonPrimitive()
                    || !value.getAsJsonPrimitive().isString()) {
                return null;
            }
            // JSON escapes can produce an unpaired surrogate even after strict UTF-8 decoding.
            // Exclude NUL and replacement characters so all sample stores round-trip the name.
            String name = NAME_PADDING.matcher(value.getAsString()).replaceAll("");
            if (name.isEmpty()
                    || name.indexOf('\0') >= 0
                    || name.indexOf('\uFFFD') >= 0
                    || !StandardCharsets.UTF_8.newEncoder().canEncode(name)) {
                return null;
            }
            return name.getBytes(StandardCharsets.UTF_8).length <= 80 ? name : null;
        } catch (CharacterCodingException | JsonParseException invalid) {
            return null;
        }
    }

    private static Response json(int status, Object value) {
        return Responses.bytes(
                JSON.toJson(value).getBytes(StandardCharsets.UTF_8), status, JSON_HEADERS);
    }

    private static Response error(int status, String code) {
        return json(status, Map.of("error", code));
    }

    public static void main(String[] args)
            throws SQLException, InterruptedException, TimeoutException {
        int port = 8080;
        String database = null;
        if (args.length % 2 != 0) {
            throw new IllegalArgumentException("Usage: CustomerApi [--port PORT] [--db PATH]");
        }
        for (int i = 0; i < args.length; i += 2) {
            switch (args[i]) {
                case "--port" -> port = Integer.parseInt(args[i + 1]);
                case "--db" -> database = args[i + 1];
                default -> throw new IllegalArgumentException("Expected --port or --db");
            }
        }
        if (port < 0 || port > 65535) {
            throw new IllegalArgumentException("--port must be between 0 and 65535");
        }

        var stop = new CountDownLatch(1);
        var closed = new CountDownLatch(1);
        var customers = CustomerRepository.open(database);
        Service service;
        try {
            service = new CustomerApi(customers).start(port);
        } catch (RuntimeException | Error startupFailure) {
            try {
                customers.close();
            } catch (SQLException closeFailure) {
                startupFailure.addSuppressed(closeFailure);
            }
            throw startupFailure;
        }

        try {
            Thread shutdown =
                    new Thread(
                            () -> {
                                stop.countDown();
                                try {
                                    closed.await();
                                } catch (InterruptedException interrupted) {
                                    Thread.currentThread().interrupt();
                                }
                            },
                            "customer-api-shutdown");
            Runtime.getRuntime().addShutdownHook(shutdown);
            System.out.println("READY http://127.0.0.1:" + service.getPort());
            stop.await();
        } finally {
            try {
                // A failed service close can leave handlers using the repository.
                // Release storage only after the service drains successfully.
                service.close();
                customers.close();
                System.out.println("STOPPED");
            } finally {
                closed.countDown();
            }
        }
    }
}
