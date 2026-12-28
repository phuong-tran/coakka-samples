import coakka.http.BodyPolicy
import coakka.http.Handler
import coakka.http.Header
import coakka.http.Headers
import coakka.http.Request
import coakka.http.Response
import coakka.http.Responses
import coakka.http.ServiceBuilder
import coakka.http.StaticMount
import com.google.gson.GsonBuilder
import com.google.gson.JsonElement
import com.google.gson.JsonParseException
import com.google.gson.Strictness
import java.nio.ByteBuffer
import java.nio.charset.CharacterCodingException
import java.nio.file.Path
import java.util.UUID
import java.util.concurrent.CountDownLatch

private const val CUSTOMER_PATH = "/customers/{id}"

private class CustomerService(
    private val repository: CustomerRepository,
) {
    fun list(): List<Customer> = repository.list()

    fun create(name: String): Customer {
        val customer = Customer(id = UUID.randomUUID().toString(), name = name)
        repository.insert(customer = customer)
        return customer
    }

    fun find(id: String): Customer? = repository.find(id = id)

    fun update(
        id: String,
        name: String,
    ): Customer? = if (repository.update(id = id, name = name)) Customer(id = id, name = name) else null

    fun remove(id: String): Boolean = repository.remove(id = id)
}

private class CustomerController(
    private val customers: CustomerService,
) {
    private val gson = GsonBuilder().setStrictness(Strictness.STRICT).create()
    private val jsonHeader = Header(name = "content-type", value = "application/json")
    private val idPattern = Regex("[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}")
    private val namePadding = Regex("""\A\p{IsWhite_Space}+|\p{IsWhite_Space}+\z""")
    private val bodyPolicy =
        BodyPolicy(
            enabled = true,
            acceptAbsent = true,
            acceptOther = true,
            maxBodyBytes = 4096,
        )

    fun register(builder: ServiceBuilder): ServiceBuilder =
        builder
            .get(pattern = "/customers", handler = Handler { json(status = 200, value = customers.list()) })
            .route(method = "POST", pattern = "/customers", policy = bodyPolicy, handler = Handler(::create))
            .get(pattern = CUSTOMER_PATH, handler = withId { id, _ -> find(id = id) })
            .route(method = "PUT", pattern = CUSTOMER_PATH, policy = bodyPolicy, handler = withId(::update))
            .delete(
                pattern = CUSTOMER_PATH,
                handler =
                    withId { id, _ ->
                        if (customers.remove(id = id)) Responses.empty(status = 204) else missing()
                    },
            )

    private fun create(request: Request): Response {
        val name = readName(request = request) ?: return invalidName()
        val customer = customers.create(name = name)
        val location = Header(name = "location", value = "/customers/" + customer.id)
        return json(status = 201, value = customer, headers = Headers.of(jsonHeader, location))
    }

    private fun find(id: String): Response = customers.find(id = id)?.let { json(status = 200, value = it) } ?: missing()

    private fun update(
        id: String,
        request: Request,
    ): Response {
        val name = readName(request = request) ?: return invalidName()
        return customers.update(id = id, name = name)?.let { json(status = 200, value = it) } ?: missing()
    }

    private fun withId(handler: (String, Request) -> Response): Handler =
        Handler { request ->
            val capture = request.pathParameters.firstOrNull { it.name == "id" }
            val id = capture?.encodedValue()?.toString(Charsets.ISO_8859_1)
            if (id != null && idPattern.matches(id)) {
                handler(id, request)
            } else {
                json(status = 400, value = mapOf("error" to "invalid_id"))
            }
        }

    private fun readName(request: Request): String? {
        val input =
            try {
                val text =
                    Charsets.UTF_8
                        .newDecoder()
                        .decode(ByteBuffer.wrap(request.bytes()))
                        .toString()
                gson.fromJson(text, JsonElement::class.java)
            } catch (_: CharacterCodingException) {
                return null
            } catch (_: JsonParseException) {
                return null
            }
        val value = input?.takeIf { it.isJsonObject }?.asJsonObject?.get("name")
        if (value == null || !value.isJsonPrimitive || !value.asJsonPrimitive.isString) return null
        // JSON escapes can introduce an unpaired surrogate after strict UTF-8 decoding.
        // Exclude NUL and replacement characters so all sample stores round-trip the name.
        val name = value.asString.replace(namePadding, "")
        if (name.isEmpty() || '\u0000' in name || '\uFFFD' in name) return null
        if (!Charsets.UTF_8.newEncoder().canEncode(name)) return null
        return name.takeIf { it.toByteArray(Charsets.UTF_8).size <= 80 }
    }

    private fun missing() = json(status = 404, value = mapOf("error" to "customer_not_found"))

    private fun invalidName() = json(status = 400, value = mapOf("error" to "invalid_name"))

    private fun json(
        status: Int,
        value: Any,
        headers: Headers = Headers.of(jsonHeader),
    ): Response = Responses.bytes(gson.toJson(value).toByteArray(Charsets.UTF_8), status = status, headers = headers)
}

fun main(args: Array<String>) {
    require(args.size % 2 == 0) { "Usage: CustomerApiKt [--port PORT] [--db PATH]" }
    val options = args.toList().chunked(2).associate { (key, value) -> key to value }
    require(options.keys.all { it == "--port" || it == "--db" }) { "Expected --port or --db" }
    val port = (options["--port"] ?: "8080").toIntOrNull()
    require(port != null && port in 0..65535) { "--port must be between 0 and 65535" }

    val repository =
        options["--db"]?.let { SqliteCustomerRepository.open(path = it) }
            ?: MemoryCustomerRepository()
    val controller = CustomerController(customers = CustomerService(repository = repository))
    val service =
        try {
            val builder = ServiceBuilder().listen("127.0.0.1", port)
            val web = System.getenv("CUSTOMER_WEB")
            if (!web.isNullOrEmpty()) {
                builder.staticMount(
                    StaticMount(
                        "/app",
                        Path.of(web, "app").toString(),
                        indexFile = "index.html",
                        spaFallbackFile = "index.html",
                        cacheControl = "no-cache",
                    ),
                )
                builder.staticMount(
                    StaticMount(
                        "/assets",
                        Path.of(web, "assets").toString(),
                        cacheControl = "public, max-age=31536000, immutable",
                    ),
                )
            }
            controller.register(builder).start()
        } catch (failure: Throwable) {
            try {
                repository.close()
            } catch (closeFailure: Throwable) {
                failure.addSuppressed(closeFailure)
            }
            throw failure
        }
    Runtime.getRuntime().addShutdownHook(
        Thread({
            // The HTTP service must finish before any handler's database is closed.
            service.close()
            repository.close()
            println("STOPPED")
        }, "customer-api-shutdown"),
    )
    println("READY http://127.0.0.1:" + service.port)
    CountDownLatch(1).await()
}
