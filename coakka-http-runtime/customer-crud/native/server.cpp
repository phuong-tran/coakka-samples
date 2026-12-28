#include "customers.h"

#include <array>
#include <cstdlib>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <string_view>

namespace {
void check(coakka_http_host_status_t status, std::string_view operation) {
    if (status != COAKKA_HTTP_HOST_OK) {
        throw std::runtime_error(std::string(operation) + ": " +
                                 coakka_http_host_status_name(status));
    }
}

class Server {
  public:
    explicit Server(const customer_options_t &options) {
        coakka_http_host_configuration_t config;
        coakka_http_host_configuration_init(&config);
        constexpr std::string_view address = "127.0.0.1";
        config.bind_address = {reinterpret_cast<const uint8_t *>(address.data()), address.size()};
        config.port = options.port;
        customer_web(&options, &config);
        std::array<coakka_http_host_route_t, CUSTOMER_ROUTE_COUNT> routes;
        customer_routes(routes.data());
        uint32_t failedRoute;
        check(coakka_http_host_service_create(&config, routes.data(), routes.size(), &service_,
                                              &failedRoute),
              "create");
    }

    Server(const Server &) = delete;
    Server &operator=(const Server &) = delete;

    ~Server() {
        if (service_ && coakka_http_host_service_destroy(&service_) != COAKKA_HTTP_HOST_OK) {
            std::cerr << "listener cleanup failed\n";
        }
    }

    void close() { check(coakka_http_host_service_destroy(&service_), "close listener"); }

    void run(customer_store_t &store) {
        coakka_http_host_issue_t issue;
        coakka_http_host_issue_init(&issue);
        check(coakka_http_host_service_start(service_, &issue), "start");
        coakka_http_host_limits_t limits;
        coakka_http_host_limits_init(&limits);
        check(coakka_http_host_service_limits(service_, &limits), "read accepted limits");
        uint16_t port;
        check(coakka_http_host_service_port(service_, &port), "read bound port");
        std::cout << "READY http://127.0.0.1:" << port << std::endl;

        while (!customer_stopping()) {
            dispatch(store, limits.max_response_body_bytes);
        }
        check(coakka_http_host_service_begin_drain(service_), "begin drain");
        // Continue accepting events for already admitted work until Core quiesces.
        for (;;) {
            coakka_http_host_drain_state_t state;
            const auto status = coakka_http_host_service_wait_drained(service_, 0, &state);
            if (status == COAKKA_HTTP_HOST_TIMEOUT && state == COAKKA_HTTP_HOST_DRAIN_PENDING) {
                dispatch(store, limits.max_response_body_bytes);
                continue;
            }
            check(status, "drain");
            if (state != COAKKA_HTTP_HOST_DRAIN_COMPLETE) {
                throw std::runtime_error("incomplete drain");
            }
            return;
        }
    }

  private:
    void dispatch(customer_store_t &store, uint64_t responseLimit) {
        coakka_http_host_request_event_t event;
        coakka_http_host_request_event_init(&event);
        const auto taken = coakka_http_host_take_request(service_, 250, &event);
        if (taken == COAKKA_HTTP_HOST_TIMEOUT) {
            return;
        }
        check(taken, "receive event");

        // The C handler cannot throw. Return the lease before reporting a failure.
        const auto result = event.kind == COAKKA_HTTP_HOST_REQUEST
                                ? customer_handle(&store, service_, &event, responseLimit)
                                : COAKKA_HTTP_HOST_OK;
        check(coakka_http_host_release_request(service_, &event), "release event");
        if (result != COAKKA_HTTP_HOST_STALE_EXCHANGE) {
            check(result, "respond");
        }
    }

    coakka_http_host_service_t *service_ = nullptr;
};
} // namespace

int main(int argc, char **argv) try {
    customer_options_t options;
    if (!customer_options(argc, argv, &options)) {
        throw std::invalid_argument("usage: customer-cpp [--port PORT] [--db PATH]");
    }
    if (coakka_http_host_abi_version() != COAKKA_HTTP_HOST_ABI_VERSION) {
        throw std::runtime_error("HTTP SDK ABI mismatch");
    }

    // Declare the store first so it outlives the listener on exceptions too.
    std::unique_ptr<customer_store_t, decltype(&customer_close)> store(
        customer_open(options.database), customer_close);
    if (!store) {
        throw std::runtime_error("cannot open customer store");
    }
    Server server(options);
    server.run(*store);
    server.close();
    if (!customer_close(store.release())) {
        throw std::runtime_error("customer store close failed");
    }
    std::cout << "STOPPED\n";
    return EXIT_SUCCESS;
} catch (const std::exception &error) {
    std::cerr << error.what() << '\n';
    return EXIT_FAILURE;
}
