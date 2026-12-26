#include "warehouse.h"

#include <iostream>
#include <memory>
#include <stdexcept>

namespace {
using Frame = std::unique_ptr<coakka_v2_owned_frame_t, decltype(&coakka_v2_owned_frame_release)>;

class Warehouse {
  public:
    explicit Warehouse(const options &args) {
        if (!warehouse_open(&host_, &args)) {
            warehouse_close(&host_);
            throw std::runtime_error("could not start warehouse");
        }
    }
    Warehouse(const Warehouse &) = delete;
    Warehouse &operator=(const Warehouse &) = delete;
    ~Warehouse() {
        if (!closed_) {
            warehouse_close(&host_);
        }
    }

    void close() {
        closed_ = true;
        if (!warehouse_close(&host_)) {
            throw std::runtime_error("warehouse shutdown failed");
        }
    }

    const char *run(const options &args) {
        if (args.mode != WORKER) {
            return warehouse_call(&host_, &args);
        }
        std::cout << "READY " << args.address << ':' << args.first << std::endl;
        for (;;) {
            bool stop;
            if (!stop_requested(&stop)) {
                throw std::runtime_error("stdin failed");
            }
            if (stop) {
                return "STOPPED";
            }
            coakka_v2_owned_frame_t *incoming = nullptr;
            const auto status = coakka_v2_request_reader_read(host_.reader, 250, &incoming);
            if (status == COAKKA_V2_ERR_WOULD_BLOCK) {
                continue;
            }
            if (!checked(status, "read")) {
                throw std::runtime_error("reader failed");
            }
            Frame frame{incoming, coakka_v2_owned_frame_release};
            if (!warehouse_reply(&host_, frame.get(), args.label)) {
                throw std::runtime_error("reply failed");
            }
        }
    }

  private:
    warehouse host_{};
    bool closed_ = false;
};
} // namespace

int main(int argc, char **argv) try {
    options args{};
    if (!parse(argc, argv, &args)) {
        std::cerr << "usage: worker HOST PORT A|B | client|publish HOST PORT | replicas|reload "
                     "PORT_A PORT_B | file ROOT SHA256 | pressure ROOT | stream\n";
        return 2;
    }
    const char *result;
    if (args.mode == STREAM_DEMO) {
        result = stream_example();
    } else if (args.mode == FILE_DEMO || args.mode == PRESSURE) {
        result = file_example(&args);
    } else {
        Warehouse server(args);
        result = server.run(args);
        server.close();
    }
    if (!result) {
        throw std::runtime_error("warehouse check failed");
    }
    std::cout << result << std::endl;
    return 0;
} catch (const std::exception &error) {
    std::cerr << error.what() << '\n';
    return 1;
}
