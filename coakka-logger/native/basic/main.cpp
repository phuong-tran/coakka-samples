#include <coakka/logger/native_cpp/Connector.h>

#include <chrono>
#include <iostream>
#include <stdexcept>
#include <string>

int main() try {
    using coakka::logger::native_cpp::LoggerOrchestrator;
    using coakka::logger::native_cpp::StartSpec;
    using namespace std::chrono_literals;

    const auto info = LoggerOrchestrator::readLoggerInfo();
    std::cout << "coakka_logger_info abi=" << info.abi_version
              << " version=" << info.runtime_version << " git=" << info.git_commit
              << " language=cpp\n";
    StartSpec spec;
    spec.system_name = "native-cpp-basic-logger";
    spec.min_level = COAKKA_LOGGER_LEVEL_INFO;
    spec.queue_capacity = 8;
    spec.category_capacity = 96;
    spec.message_capacity = 160;
    LoggerOrchestrator logger(spec);

    const std::string category = "samples.logger.native.cpp.basic";
    const std::string message = R"({"event":"hello","language":"cpp"})";
    const auto sequence = logger.logInfo(category, message);
    const auto record = logger.await(1000ms);
    if (!record || sequence != 1 || record->sequence != sequence ||
        record->level != COAKKA_LOGGER_LEVEL_INFO || record->category != category ||
        record->message != message) {
        throw std::runtime_error("Missing or incorrect INFO record");
    }
    const auto stats = logger.readStats();
    if (stats.emitted_count != 1 || stats.delivered_count != 1 || stats.dropped_count != 0 ||
        stats.queue_depth != 0) {
        throw std::runtime_error("Unexpected Logger counters");
    }
    logger.stop();
    std::cout << "coakka_logger_record sequence=" << record->sequence
              << " level=" << record->level_name << " category=" << record->category
              << " message=" << record->message << '\n';
    std::cout << "coakka_logger_stats emitted=" << stats.emitted_count
              << " delivered=" << stats.delivered_count << " dropped=" << stats.dropped_count
              << " language=cpp\n";
    return 0;
} catch (const std::exception &error) {
    std::cerr << error.what() << '\n';
    return 1;
}
