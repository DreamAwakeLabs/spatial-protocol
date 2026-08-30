#pragma once

#include <string>
#include <string_view>
#include <utility>
#include <vector>

namespace dreamawake::dasp {

struct ValidationIssue {
  std::string path;
  std::string schema_path;
  std::string message;
};

struct ValidationResult {
  std::vector<ValidationIssue> issues;

  [[nodiscard]] bool valid() const noexcept { return issues.empty(); }
};

class ITextMessageValidator {
 public:
  virtual ~ITextMessageValidator() = default;

  [[nodiscard]] virtual ValidationResult validate_message(
      std::string_view utf8_json) const = 0;

  [[nodiscard]] virtual ValidationResult validate_schema(
      std::string_view utf8_json,
      std::string_view schema_name) const = 0;
};

}  // namespace dreamawake::dasp
