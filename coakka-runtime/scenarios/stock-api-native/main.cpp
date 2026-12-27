#include "stock.h"

#include <chrono>
#include <coakka/logger/native_cpp/Connector.h>
#include <iostream>
#include <stdexcept>
#include <string_view>

namespace {
namespace native = coakka::logger::native_cpp;
using namespace std::chrono_literals;

// Explicit close reports failures. An exception still retires the listener
// and Runtime before the caller's LoggerOrchestrator leaves scope.
class Service {
  public:
    explicit Service(bool failures) {
        if (!stock_open(&service_, failures)) {
            stock_close(&service_);
            throw std::runtime_error("Stock API startup failed");
        }
    }
    Service(const Service &) = delete;
    Service &operator=(const Service &) = delete;
    ~Service() {
        if (!closed_) {
            stock_close(&service_);
        }
    }

    void close() {
        closed_ = true;
        if (!stock_close(&service_)) {
            throw std::runtime_error("Runtime shutdown failed");
        }
    }

    void serveOne(native::LoggerOrchestrator &logger) {
        stock_result result{};
        if (!stock_lookup(&service_, &result)) {
            throw std::runtime_error("Stock lookup failed");
        }
        try {
            logger.logInfo("stock.lookup", result.record);
        } catch (const native::StatusError &error) {
            if (error.status() != COAKKA_LOGGER_STATUS_QUEUE_FULL) {
                throw;
            }
        }
        if (!stock_respond(&service_, &result)) {
            throw std::runtime_error("HTTP response failed");
        }
    }

    void drain(bool failures) {
        if (!stock_drain(&service_, failures)) {
            throw std::runtime_error("HTTP drain or Runtime outcome check failed");
        }
    }

  private:
    stock_service service_{};
    bool closed_ = false;
};

void readOne(native::LoggerOrchestrator &logger) {
    auto entry = logger.await(1000ms);
    if (!entry || entry->level != COAKKA_LOGGER_LEVEL_INFO || entry->category != "stock.lookup") {
        throw std::runtime_error("Missing stock record");
    }
    std::cout << "LOG " << entry->message << std::endl;
}
} // namespace

int main(int argc, char **argv) try {
    if (argc > 2 || (argc == 2 && std::string_view(argv[1]) != "--failures")) {
        std::cerr << "usage: stock-cpp [--failures]\n";
        return 2;
    }
    const bool failures = argc == 2;
    native::StartSpec spec;
    spec.system_name = "stock-api";
    spec.queue_capacity = 2;
    spec.min_level = COAKKA_LOGGER_LEVEL_INFO;
    native::LoggerOrchestrator logger(spec);
    Service service(failures);
    const int count = failures ? 2 : 4;
    for (int call = 1; call <= count; ++call) {
        service.serveOne(logger);
        if (call == 3) {
            readOne(logger);
        }
    }
    service.drain(failures);
    readOne(logger);
    readOne(logger);
    const auto stats = logger.readStats();
    std::cout << "Logger emitted=" << stats.emitted_count << " delivered=" << stats.delivered_count
              << " dropped=" << stats.dropped_count << '\n';
    service.close();
    logger.stop();
    return stats.queue_depth == 0 && stats.queue_high_watermark == 2 ? 0 : 1;
} catch (const std::exception &error) {
    std::cerr << error.what() << '\n';
    return 1;
}
