#include "stock.h"

#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>

namespace {
using Frame = std::unique_ptr<coakka_v2_owned_frame_t, decltype(&coakka_v2_owned_frame_release)>;
using Ticket = std::unique_ptr<coakka_v2_ask_ticket_t, decltype(&coakka_v2_ask_ticket_destroy)>;

class Inventory {
  public:
    explicit Inventory(stock_options options) : mode_(options.mode) {
        if (!stock_open(&host_, options)) {
            stock_close(&host_);
            throw std::runtime_error("could not start host");
        }
    }
    Inventory(const Inventory &) = delete;
    Inventory &operator=(const Inventory &) = delete;

    ~Inventory() {
        if (!closed_) {
            stock_close(&host_);
        }
    }

    void close() {
        closed_ = true;
        if (!stock_close(&host_)) {
            throw std::runtime_error("could not stop host");
        }
    }

    void serve() {
        for (;;) {
            bool stop;
            if (!stock_stop_requested(&stop)) {
                throw std::runtime_error("could not read stdin");
            }
            if (stop) {
                return;
            }
            handleOne();
        }
    }

    void ask(const stock_query &query) {
        coakka_v2_ask_ticket_t *pending = nullptr;
        if (!stock_begin(&host_, mode_, &query, &pending)) {
            throw std::runtime_error("ask failed");
        }
        Ticket ticket{pending, coakka_v2_ask_ticket_destroy};
        // Service the local request before awaiting its ticket on this same thread.
        if (mode_ == LOCAL) {
            handleOne();
        }
        if (!stock_verify(ticket.get(), mode_, &query)) {
            throw std::runtime_error("stock check failed");
        }
    }

  private:
    void handleOne() {
        coakka_v2_owned_frame_t *delivered = nullptr;
        const auto status =
            coakka_v2_request_reader_read(host_.reader, mode_ == LOCAL ? 3000 : 250, &delivered);
        if (mode_ != LOCAL && status == COAKKA_V2_ERR_WOULD_BLOCK) {
            return;
        }
        if (status != COAKKA_V2_OK) {
            throw std::runtime_error(std::string("read: ") + coakka_v2_status_name(status));
        }
        Frame frame{delivered, coakka_v2_owned_frame_release};
        if (!stock_reply(&host_, frame.get(), mode_ == SLOW_WORKER)) {
            throw std::runtime_error("reply failed");
        }
    }

    stock_host host_{};
    stock_mode mode_;
    bool closed_ = false;
};
} // namespace

int main(int argc, char **argv) try {
    stock_options options;
    if (!stock_parse(argc, argv, &options)) {
        std::cerr << "usage: stock-cpp local | miss | "
                     "(worker|slow-worker|client|deadline|unavailable) PORT\n";
        return 2;
    }
    Inventory inventory(options);
    if (options.mode == WORKER || options.mode == SLOW_WORKER) {
        std::cout << "READY 127.0.0.1:" << options.port << std::endl;
        inventory.serve();
    } else {
        inventory.ask(tea);
        if (options.mode == LOCAL || options.mode == CLIENT) {
            inventory.ask(ink);
        }
    }
    inventory.close();
    std::cout << stock_success(options.mode) << '\n';
    return 0;
} catch (const std::exception &error) {
    std::cerr << error.what() << '\n';
    return 1;
}
