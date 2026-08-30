cmake_minimum_required(VERSION 3.24)
project(dreamawake_dasp_cpp VERSION 0.1.0 LANGUAGES CXX)

include(FetchContent)

set(JSONCONS_BUILD_TESTS OFF CACHE BOOL "Build jsoncons upstream tests" FORCE)
FetchContent_Declare(
  jsoncons
  GIT_REPOSITORY https://github.com/danielaparker/jsoncons.git
  # Exact commit for jsoncons v1.9.0.
  GIT_TAG bcb44594c50c495ee1e690602cdd71455942ad0e
  GIT_SHALLOW TRUE
)
FetchContent_MakeAvailable(jsoncons)

add_library(dasp_cpp INTERFACE)
target_compile_features(dasp_cpp INTERFACE cxx_std_20)
target_include_directories(dasp_cpp INTERFACE "${CMAKE_CURRENT_SOURCE_DIR}/include")
target_link_libraries(dasp_cpp INTERFACE jsoncons)

add_executable(dasp_cpp_conformance tests/conformance.cpp)
target_link_libraries(dasp_cpp_conformance PRIVATE dasp_cpp)

add_executable(dasp_cpp_model_compile tests/model_compile.cpp)
target_link_libraries(dasp_cpp_model_compile PRIVATE dasp_cpp)

if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
  target_compile_options(dasp_cpp_conformance PRIVATE -Wall -Wextra -Wpedantic -Werror)
  target_compile_options(dasp_cpp_model_compile PRIVATE -Wall -Wextra -Wpedantic -Werror)
endif()

enable_testing()
add_test(
  NAME dasp_cpp_conformance
  COMMAND dasp_cpp_conformance "${CMAKE_CURRENT_SOURCE_DIR}/../.."
)
add_test(NAME dasp_cpp_model_compile COMMAND dasp_cpp_model_compile)
