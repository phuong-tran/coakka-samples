using System.Text;
using System.Text.Json;
using CoAkka.Http;

internal sealed class CustomerApi(ICustomerRepository customers)
{
    private enum Operation : ulong { List = 1, Create, Read, Update, Delete }

    private const string Item = "/customers/{id}";
    private static readonly BufferedBodyPolicy WritePolicy = new(4096, AcceptAbsent: true, AcceptOther: true);
    private static readonly UTF8Encoding StrictUtf8 = new(false, true);
    private static readonly JsonSerializerOptions JsonOptions = new() { PropertyNamingPolicy = JsonNamingPolicy.CamelCase };

    private static HttpRoute Route(Operation operation, string method, string path, BufferedBodyPolicy? policy = null) =>
        new((ulong)operation, (ulong)operation, method, path, policy);

    public static IReadOnlyList<HttpRoute> Routes { get; } =
    [
        Route(Operation.List, "GET", "/customers"),
        Route(Operation.Create, "POST", "/customers", WritePolicy),
        Route(Operation.Read, "GET", Item),
        Route(Operation.Update, "PUT", Item, WritePolicy),
        Route(Operation.Delete, "DELETE", Item)
    ];

    public BufferedReply Handle(RequestEvent request)
    {
        var operation = (Operation)request.BindingId;
        if (operation == Operation.List)
            return Json(200, customers.List());

        if (operation == Operation.Create)
        {
            if (ReadName(request.Body) is not { } name)
                return InvalidName();
            var customer = new Customer(Guid.NewGuid().ToString("D"), name);
            customers.Insert(customer);
            return Json(201, customer, "/customers/" + customer.Id);
        }

        string? id = request.PathParameters.FirstOrDefault(field => field.Name == "id").Value;
        if (id is null || !Guid.TryParseExact(id, "D", out var parsed) || parsed.ToString("D") != id)
            return Json(400, new { error = "invalid_id" });

        switch (operation)
        {
            case Operation.Read:
                return customers.Find(id) is { } customer ? Json(200, customer) : Missing();
            case Operation.Update:
                if (ReadName(request.Body) is not { } name)
                    return InvalidName();
                var updated = new Customer(id, name);
                return customers.Update(updated) ? Json(200, updated) : Missing();
            case Operation.Delete:
                return customers.Remove(id) ? new BufferedReply(204, []) : Missing();
            default:
                throw new InvalidOperationException("Unexpected route binding.");
        }
    }

    private sealed record CustomerInput(string? Name);

    private static string? ReadName(byte[] body)
    {
        try
        {
            // Decode the whole payload strictly, even fields that the input record ignores.
            string text = StrictUtf8.GetString(body);
            string? name = JsonSerializer.Deserialize<CustomerInput>(text, JsonOptions)?.Name?.Trim();
            // Keep names portable across readers that truncate NUL or substitute U+FFFD.
            if (name is null || name.Contains('\0') || name.Contains('\uFFFD'))
                return null;
            return StrictUtf8.GetByteCount(name) is >= 1 and <= 80 ? name : null;
        }
        catch (Exception error) when (error is JsonException or DecoderFallbackException or EncoderFallbackException)
        {
            return null;
        }
    }

    private static BufferedReply Missing() => Json(404, new { error = "customer_not_found" });

    private static BufferedReply InvalidName() => Json(400, new { error = "invalid_name" });

    public static BufferedReply Json<T>(uint status, T value, string? location = null)
    {
        var contentType = new HttpField("content-type", "application/json");
        HttpField[] headers = location is null ? [contentType] : [contentType, new("location", location)];
        return new BufferedReply(status, JsonSerializer.SerializeToUtf8Bytes(value, JsonOptions), headers);
    }
}
