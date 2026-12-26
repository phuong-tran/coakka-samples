#include <coakka/http/host.h>

#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <string>
#include <string_view>

namespace {
using Service = coakka_http_host_service_t;

coakka_http_host_bytes_t bytes(std::string_view text) {
    return {reinterpret_cast<const uint8_t *>(text.data()), text.size()};
}

void check(coakka_http_host_status_t status, std::string_view operation) {
    if (status != COAKKA_HTTP_HOST_OK) {
        throw std::runtime_error(std::string(operation) + ": " +
                                 coakka_http_host_status_name(status));
    }
}

// One owner for both listener profiles. Explicit close reports errors on success.
// On an earlier exception the destructor still retires the native service.
class Listener {
  public:
    Listener() = default;
    Listener(const Listener &) = delete;
    Listener &operator=(const Listener &) = delete;

    ~Listener() {
        if (service_ && coakka_http_host_service_destroy(&service_) != COAKKA_HTTP_HOST_OK) {
            std::cerr << "listener cleanup failed\n";
        }
    }

    void close() { check(coakka_http_host_service_destroy(&service_), "close listener"); }

    uint16_t start(std::string_view mode, const std::string &directory) {
        coakka_http_host_configuration_t config;
        coakka_http_host_configuration_init(&config);
        config.bind_address = bytes("127.0.0.1");
        config.port = 8080;
        std::string certificate, key;
        if (mode == "http1") {
            config.protocol = COAKKA_HTTP_HOST_PROTOCOL_HTTP_1_1;
        } else {
            if (mode == "http2") {
                config.protocol = COAKKA_HTTP_HOST_PROTOCOL_HTTP_2;
            } else if (mode == "http3") {
                config.protocol = COAKKA_HTTP_HOST_PROTOCOL_HTTP_3;
            } else if (mode != "multi") {
                throw std::invalid_argument("choose http1, http2, http3 or multi");
            }
            // Keep the path strings alive through service creation.
            certificate = directory + "/server.pem";
            key = directory + "/server.key";
            config.port = 8443;
            config.security = COAKKA_HTTP_HOST_SECURITY_TLS;
            config.credential_generation = 1;
            config.credential_id = bytes("local-example");
            config.certificate_chain_file = bytes(certificate);
            config.private_key_file = bytes(key);
        }

        coakka_http_host_route_t route;
        coakka_http_host_route_init(&route);
        route.route_id = 1;
        route.handler_binding_id = 1;
        route.method = bytes("GET");
        route.encoded_path_pattern = bytes("/hello");

        uint32_t failedRoute;
        if (mode == "multi") {
            coakka_http_host_multi_listener_api_v1_t api{};
            api.struct_size = sizeof(api);
            check(coakka_http_host_multi_listener_get_api_v1(&api), "get listener API");
            if (!(api.supported_profiles & COAKKA_HTTP_HOST_MULTI_LISTENER_HTTPS_ALL_THREE) ||
                !api.create) {
                throw std::runtime_error("MultiProtocol unavailable");
            }
            check(api.create(&config, &route, 1, &service_, &failedRoute),
                  "create shared listener");
        } else {
            check(coakka_http_host_service_create(&config, &route, 1, &service_, &failedRoute),
                  "create standalone listener");
        }
        coakka_http_host_issue_t issue;
        coakka_http_host_issue_init(&issue);
        check(coakka_http_host_service_start(service_, &issue), "start listener");
        uint16_t port;
        check(coakka_http_host_service_port(service_, &port), "read bound port");
        return port;
    }

    void serveOne() {
        const auto request = take();
        if (request.kind != COAKKA_HTTP_HOST_REQUEST || request.binding != 1) {
            throw std::runtime_error("expected GET /hello");
        }
        coakka_http_host_response_t response;
        coakka_http_host_response_init(&response);
        response.status_code = 200;
        response.body = bytes("hello");
        check(coakka_http_host_respond(service_, request.exchange, &response), "send response");
        const auto terminal = take();
        if (terminal.kind != COAKKA_HTTP_HOST_REQUEST_TERMINAL ||
            terminal.exchange.slot != request.exchange.slot ||
            terminal.exchange.generation != request.exchange.generation) {
            throw std::runtime_error("expected completion for the same request");
        }
    }

  private:
    struct Notice {
        coakka_http_host_request_event_kind_t kind;
        uint64_t binding;
        coakka_http_host_exchange_t exchange;
    };

    // Only scalar identity survives the lease. This route needs no body or headers.
    Notice take() {
        coakka_http_host_request_event_t event;
        coakka_http_host_request_event_init(&event);
        check(coakka_http_host_take_request(service_, 15000, &event), "receive event");
        const Notice value{event.kind, event.handler_binding_id, event.exchange};
        check(coakka_http_host_release_request(service_, &event), "release event");
        return value;
    }

    Service *service_ = nullptr;
};
} // namespace

int main(int argc, char **argv) try {
    if (argc != 3) {
        throw std::invalid_argument("usage: server http1|http2|http3|multi certificate-directory");
    }
    if (coakka_http_host_abi_version() != COAKKA_HTTP_HOST_ABI_VERSION) {
        throw std::runtime_error("HTTP SDK ABI mismatch");
    }
    const std::string_view mode = argv[1];
    Listener listener;
    const auto port = listener.start(mode, argv[2]);
    std::cout << "listening on 127.0.0.1:" << port << std::endl;
    for (int remaining = mode == "multi" ? 3 : 1; remaining > 0; --remaining) {
        listener.serveOne();
    }
    std::cout << "Press Enter after curl completes." << std::endl;
    std::cin.get();
    listener.close();
    return EXIT_SUCCESS;
} catch (const std::exception &error) {
    std::cerr << error.what() << '\n';
    return EXIT_FAILURE;
}
