#include <filesystem>
#include <fstream>
#include <iostream>
#include <string>

#include <jsoncons/json.hpp>

#include "dasp/JsonconsValidator.hpp"
#include "dasp/Model.hpp"

namespace fs = std::filesystem;

std::string read_text(const fs::path& path) {
  std::ifstream input(path);
  if (!input) {
    throw std::runtime_error("unable to open fixture: " + path.string());
  }
  return {std::istreambuf_iterator<char>(input),
          std::istreambuf_iterator<char>()};
}

int main(int argc, char** argv) {
  try {
    const fs::path repository_root =
        argc > 1 ? fs::path(argv[1]) : fs::current_path();
    const fs::path fixture_root = repository_root / "fixtures";
    const auto manifest = jsoncons::json::parse(
        read_text(fixture_root / "manifest.json"));
    const dreamawake::dasp::JsonconsValidator validator(
        repository_root / "schemas",
        repository_root / "catalogs/message-kinds.v0.1.json");

    std::size_t valid_count = 0;
    std::size_t invalid_count = 0;
    std::size_t failure_count = 0;
    for (const auto& fixture : manifest.at("cases").array_range()) {
      const auto name = fixture.at("name").as<std::string>();
      const auto instance_path = fixture.at("instance").as<std::string>();
      const auto schema_name = fixture.at("schema").as<std::string>();
      const auto expected_valid = fixture.at("valid").as<bool>();
      const auto result = validator.validate_schema(
          read_text(fixture_root / instance_path), schema_name);

      valid_count += expected_valid ? 1 : 0;
      invalid_count += expected_valid ? 0 : 1;
      if (result.valid() != expected_valid) {
        ++failure_count;
        std::cerr << "FAIL " << name << " (" << instance_path << ")\n";
        for (const auto& issue : result.issues) {
          std::cerr << "  " << issue.path << ": " << issue.message << '\n';
        }
      }
    }

    const auto transform_scenario = jsoncons::json::parse(read_text(
        repository_root / "scenarios/transform-normalization.v0.1.json"));
    const auto tolerance =
        transform_scenario.at("normalizationTolerance").as<double>();
    for (const auto& test_case : transform_scenario.at("cases").array_range()) {
      const auto& rotation = test_case.at("transform").at("rotation");
      const dreamawake::dasp::Quaternion quaternion{
          rotation.at("x").as<double>(), rotation.at("y").as<double>(),
          rotation.at("z").as<double>(), rotation.at("w").as<double>()};
      const auto expected = test_case.at("semanticallyValid").as<bool>();
      if (dreamawake::dasp::is_normalized(quaternion, tolerance) != expected) {
        ++failure_count;
        std::cerr << "FAIL transform normalization: "
                  << test_case.at("name").as<std::string>() << '\n';
      }
    }

    std::cout << "DASP C++ fixtures: " << valid_count + invalid_count
              << " total, " << valid_count << " valid, " << invalid_count
              << " invalid, " << failure_count
              << " fixture/semantic failures\n";
    return failure_count == 0 ? 0 : 1;
  } catch (const std::exception& error) {
    std::cerr << "DASP C++ conformance setup failed: " << error.what() << '\n';
    return 2;
  }
}
