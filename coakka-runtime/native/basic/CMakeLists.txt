cmake_minimum_required(VERSION 3.20)
project(CoAkkaRuntimeNativeV2BasicSample LANGUAGES C CXX)

find_package(CoAkkaRuntimeNativeV2 CONFIG REQUIRED)

add_executable(coakka_runtime_v2_native_c_basic main.c)
target_compile_features(coakka_runtime_v2_native_c_basic PRIVATE c_std_11)
target_link_libraries(coakka_runtime_v2_native_c_basic PRIVATE CoAkkaRuntimeNativeV2::runtime_v2)

add_executable(coakka_runtime_v2_native_cpp_basic main.cpp)
target_compile_features(coakka_runtime_v2_native_cpp_basic PRIVATE cxx_std_20)
target_link_libraries(coakka_runtime_v2_native_cpp_basic PRIVATE CoAkkaRuntimeNativeV2::runtime_v2)

if(WIN32)
  foreach(sample IN ITEMS coakka_runtime_v2_native_c_basic coakka_runtime_v2_native_cpp_basic)
    add_custom_command(TARGET "${sample}" POST_BUILD
      COMMAND "${CMAKE_COMMAND}" -E copy_if_different
        "$<TARGET_FILE:CoAkkaRuntimeNativeV2::runtime_v2>" "$<TARGET_FILE_DIR:${sample}>"
      VERBATIM)
  endforeach()
endif()
