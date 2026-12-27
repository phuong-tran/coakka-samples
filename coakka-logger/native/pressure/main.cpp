#include <coakka/logger/native_cpp/Connector.h>

#include <array>
#include <iostream>
#include <stdexcept>
#include <string>

namespace {
using coakka::logger::native_cpp::LoggerOrchestrator;
using coakka::logger::native_cpp::StartSpec;
using coakka::logger::native_cpp::StatusError;

constexpr unsigned attempts = 8;
constexpr unsigned capacity = 2;
constexpr unsigned messageCapacity = 256;
const std::string category = "samples.logger.native.cpp.pressure";

void checkLimits(const StartSpec &spec) {
    LoggerOrchestrator logger(spec);
    try {
        logger.logInfo(category, std::string(messageCapacity + 1, 'x'));
        throw std::runtime_error("Expected a size refusal before queue admission");
    } catch (const StatusError &error) {
        if (error.status() != COAKKA_LOGGER_STATUS_RECORD_TOO_LARGE) {
            throw;
        }
        std::cout << "coakka_logger_oversized status=" << coakka_logger_status_name(error.status())
                  << " language=cpp\n";
    }
    const auto empty = logger.readStats();
    if (empty.emitted_count || empty.dropped_count || empty.queue_depth) {
        throw std::runtime_error("Size refusal changed queue counters");
    }

    // The direct DEBUG call returns zero and Core counts a below-level drop.
    if (logger.isEnabledForCategory(category, COAKKA_LOGGER_LEVEL_DEBUG) ||
        logger.logDebug(category, "filtered") != 0) {
        throw std::runtime_error("Expected DEBUG to be filtered");
    }
    const auto filtered = logger.readStats();
    if (filtered.emitted_count || filtered.queue_depth || filtered.dropped_count != 1 ||
        filtered.dropped_below_level_count != 1) {
        throw std::runtime_error("Unexpected filter counters");
    }
    logger.stop();
    std::cout << "coakka_logger_filtered belowLevel=" << filtered.dropped_below_level_count
              << " language=cpp\n";
}

void checkPressure(const StartSpec &spec) {
    LoggerOrchestrator logger(spec);
    struct Pending {
        std::uint64_t sequence;
        std::string message;
    };
    std::array<Pending, capacity> pending{};
    unsigned rejected = 0;
    for (unsigned index = 0; index < attempts; ++index) {
        const auto message = R"({"event":"pressure","index":)" + std::to_string(index) + "}";
        if (index < capacity) {
            const auto sequence = logger.logInfo(category, message);
            if (!sequence) {
                throw std::runtime_error("Expected an admitted INFO record");
            }
            pending[index] = {sequence, message};
            continue;
        }
        try {
            logger.logInfo(category, message);
            throw std::runtime_error("Expected QUEUE_FULL after the second INFO record");
        } catch (const StatusError &error) {
            if (error.status() != COAKKA_LOGGER_STATUS_QUEUE_FULL) {
                throw;
            }
            ++rejected;
        }
    }

    const auto full = logger.readStats();
    if (full.queue_capacity != capacity || full.queue_depth != capacity ||
        full.queue_high_watermark != capacity || full.delivered_count != 0 ||
        full.dropped_count != rejected) {
        throw std::runtime_error("Unexpected counters before drain");
    }
    for (const auto &expected : pending) {
        const auto record = logger.poll();
        if (!record || record->sequence != expected.sequence ||
            record->level != COAKKA_LOGGER_LEVEL_INFO || record->category != category ||
            record->message != expected.message) {
            throw std::runtime_error("Unexpected INFO record or order");
        }
    }
    const auto stats = logger.readStats();
    if (stats.queue_depth || stats.emitted_count != capacity || stats.delivered_count != capacity ||
        stats.dropped_count != rejected || stats.dropped_below_level_count != 0) {
        throw std::runtime_error("Unexpected counters after drain");
    }
    logger.stop();
    std::cout << "coakka_logger_pressure attempts=" << attempts
              << " accepted=" << stats.emitted_count << " rejected=" << rejected
              << " capacity=" << full.queue_capacity
              << " highWatermark=" << full.queue_high_watermark << " language=cpp\n";
    std::cout << "coakka_logger_stats emitted=" << stats.emitted_count
              << " delivered=" << stats.delivered_count << " dropped=" << stats.dropped_count
              << " language=cpp\n";
}
} // namespace

int main() try {
    StartSpec spec;
    spec.system_name = "native-cpp-pressure-logger";
    spec.queue_capacity = capacity;
    spec.min_level = COAKKA_LOGGER_LEVEL_INFO;
    spec.category_capacity = 96;
    spec.message_capacity = messageCapacity;

    checkLimits(spec);
    // A fresh queue keeps the six capacity refusals independent of filtering.
    checkPressure(spec);
    return 0;
} catch (const std::exception &error) {
    std::cerr << error.what() << '\n';
    return 1;
}
