#include "operations.h"

#include <iostream>
#include <stdexcept>
#include <string>

namespace {
void check(coakka_http_host_status_t status, const char *action) {
    if (status != COAKKA_HTTP_HOST_OK) {
        throw std::runtime_error(std::string(action) + ": " + coakka_http_host_status_name(status));
    }
}

class Server {
  public:
    Server(int argc, char **argv) {
        if (!operations_create(&app_, argc, argv, &service_)) {
            throw std::runtime_error("setup failed");
        }
    }
    Server(const Server &) = delete;
    Server &operator=(const Server &) = delete;

    ~Server() {
        if (service_) {
            checked(coakka_http_host_service_destroy(&service_), "cleanup");
        }
    }

    void run() {
        if (!operations_start(&app_, service_)) {
            throw std::runtime_error("startup failed");
        }
        bool stop = false;
        while (!stop) {
            if (!operations_command(&app_, service_, &stop)) {
                throw std::runtime_error("command failed");
            }
            if (!stop) {
                dispatch();
            }
        }

        check(coakka_http_host_service_begin_drain(service_), "begin drain");
        for (;;) {
            coakka_http_host_drain_state_t state;
            const auto status = coakka_http_host_service_wait_drained(service_, 0, &state);
            if (status == COAKKA_HTTP_HOST_TIMEOUT && state == COAKKA_HTTP_HOST_DRAIN_PENDING) {
                dispatch();
                continue;
            }
            check(status, "drain");
            if (state != COAKKA_HTTP_HOST_DRAIN_COMPLETE) {
                throw std::runtime_error("incomplete drain");
            }
            break;
        }
        check(coakka_http_host_service_destroy(&service_), "close");
    }

  private:
    void dispatch() {
        coakka_http_host_request_event_t event;
        coakka_http_host_request_event_init(&event);
        const auto taken = coakka_http_host_take_request(service_, 25, &event);
        if (taken != COAKKA_HTTP_HOST_TIMEOUT) {
            check(taken, "take request");
            // The synchronous C handler cannot throw. Release the lease before
            // translating a failed operation to a C++ exception.
            const auto sent = handle_request(&app_.upload, service_, &event);
            check(coakka_http_host_release_request(service_, &event), "release request");
            if (sent != COAKKA_HTTP_HOST_STALE_EXCHANGE) {
                check(sent, "handle request");
            }
        }
        if (!app_.secure && !echo_turn(service_)) {
            throw std::runtime_error("WebSocket failed");
        }
    }

    operations app_{};
    coakka_http_host_service_t *service_ = nullptr;
};
} // namespace

int main(int argc, char **argv) try {
    Server server(argc, argv);
    server.run();
    std::cout << "STOPPED" << std::endl;
    return 0;
} catch (const std::exception &error) {
    std::cerr << error.what() << '\n';
    return 1;
}
