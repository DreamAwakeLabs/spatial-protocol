#pragma once

#include <cmath>
#include <cstdint>
#include <optional>
#include <string>
#include <utility>
#include <vector>

namespace dreamawake::dasp {

struct Vector3 {
  double x{};
  double y{};
  double z{};
};

struct Quaternion {
  double x{};
  double y{};
  double z{};
  double w{1.0};
};

struct Transform {
  std::string frame_id;
  Vector3 position_m;
  Quaternion rotation;
};

[[nodiscard]] inline bool is_normalized(
    const Quaternion& value,
    double tolerance = 1.0e-6) noexcept {
  const double squared_norm = value.x * value.x + value.y * value.y +
                              value.z * value.z + value.w * value.w;
  return std::abs(std::sqrt(squared_norm) - 1.0) <= tolerance;
}

template <class JsonValue>
struct Envelope {
  std::string spec_version;
  std::string message_id;
  std::string kind;
  std::optional<std::string> session_id;
  std::string source;
  std::optional<std::string> target;
  std::string timestamp;
  std::optional<std::uint64_t> sequence;
  std::optional<std::string> trace_id;
  std::optional<std::string> causation_id;
  std::optional<std::string> correlation_id;
  std::optional<std::uint64_t> ttl_ms;
  std::uint32_t payload_version{1};
  JsonValue payload;
  std::optional<JsonValue> extensions;
};

struct CapabilityKey {
  std::string name;
  std::uint32_t version{1};

  friend bool operator==(const CapabilityKey&, const CapabilityKey&) = default;
};

struct StreamReference {
  std::string stream_id;
  std::string stream_type;
  std::string source_entity_id;
  std::string transport;
  std::string endpoint;
  std::string format;
  std::optional<std::string> frame_id;
  std::optional<double> nominal_rate_hz;
};

enum class ActionResultStatus {
  accepted,
  rejected,
  started,
  progress,
  completed,
  failed,
  cancelled,
  timed_out,
};

enum class ConcurrencyMode {
  parallel,
  serial,
  replace_by_key,
};

}  // namespace dreamawake::dasp
