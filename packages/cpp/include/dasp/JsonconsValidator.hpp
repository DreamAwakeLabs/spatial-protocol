#pragma once

#include <filesystem>
#include <fstream>
#include <map>
#include <stdexcept>
#include <string>
#include <string_view>
#include <utility>

#include <jsoncons/json.hpp>
#include <jsoncons_ext/jsonschema/jsonschema.hpp>

#include "dasp/Validation.hpp"

namespace dreamawake::dasp {

namespace jsonschema = jsoncons::jsonschema;

class JsonconsValidator final : public ITextMessageValidator {
 public:
  JsonconsValidator(std::filesystem::path schema_directory,
                    std::filesystem::path message_catalog)
      : schema_directory_(std::move(schema_directory)) {
    const auto catalog = read_json(message_catalog);
    for (const auto& entry : catalog.at("messageKinds").array_range()) {
      message_schemas_.emplace(entry.at("kind").as<std::string>(),
                               entry.at("schema").as<std::string>());
    }
  }

  [[nodiscard]] ValidationResult validate_message(
      std::string_view utf8_json) const override {
    try {
      const auto instance = jsoncons::json::parse(utf8_json);
      if (!instance.is_object() || !instance.contains("kind") ||
          !instance.at("kind").is_string()) {
        return validate(instance, "envelope.schema.json");
      }

      const auto kind = instance.at("kind").as<std::string>();
      if (const auto found = message_schemas_.find(kind);
          found != message_schemas_.end()) {
        return validate(instance, found->second);
      }
      if (kind.starts_with("x.")) {
        return validate(instance, "envelope.schema.json");
      }
      return ValidationResult{{ValidationIssue{
          "/kind", "/messageKinds",
          "unknown non-extension message kind: " + kind}}};
    } catch (const std::exception& error) {
      return parse_failure(error.what());
    }
  }

  [[nodiscard]] ValidationResult validate_schema(
      std::string_view utf8_json,
      std::string_view schema_name) const override {
    try {
      return validate(jsoncons::json::parse(utf8_json), schema_name);
    } catch (const std::exception& error) {
      return parse_failure(error.what());
    }
  }

 private:
  using Json = jsoncons::json;

  static Json read_json(const std::filesystem::path& path) {
    std::ifstream input(path);
    if (!input) {
      throw std::runtime_error("unable to open JSON resource: " + path.string());
    }
    return Json::parse(input);
  }

  [[nodiscard]] ValidationResult validate(
      const Json& instance,
      std::string_view schema_name) const {
    const auto schema_path = schema_directory_ / std::string(schema_name);
    auto schema = read_json(schema_path);
    auto resolver = [this](const jsoncons::uri& uri) -> Json {
      const auto name = std::filesystem::path(uri.path()).filename();
      const auto path = schema_directory_ / name;
      if (!std::filesystem::is_regular_file(path)) {
        return Json::null();
      }
      return read_json(path);
    };
    const auto options = jsonschema::evaluation_options{}
                             .require_format_validation(true);
    const auto compiled = jsonschema::make_json_schema(
        std::move(schema), resolver, options);

    ValidationResult result;
    auto reporter = [&result](
                        const jsonschema::validation_message& message)
        -> jsonschema::walk_state {
      result.issues.push_back(ValidationIssue{
          message.instance_location().string(),
          message.schema_location().string(),
          message.message(),
      });
      return jsonschema::walk_state::advance;
    };
    compiled.validate(instance, reporter);
    return result;
  }

  static ValidationResult parse_failure(std::string message) {
    return ValidationResult{{ValidationIssue{
        "/", "/", std::move(message)}}};
  }

  std::filesystem::path schema_directory_;
  std::map<std::string, std::string, std::less<>> message_schemas_;
};

}  // namespace dreamawake::dasp
