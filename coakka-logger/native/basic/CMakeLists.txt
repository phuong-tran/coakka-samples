cmake_minimum_required(VERSION 3.20)
project(CoAkkaLoggerNativeBasicSample LANGUAGES C CXX)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED YES)
set(CMAKE_C_EXTENSIONS NO)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED YES)
set(CMAKE_CXX_EXTENSIONS NO)

find_package(CoAkkaLoggerNative CONFIG REQUIRED)

add_executable(coakka_logger_native_c_basic main.c)
target_link_libraries(coakka_logger_native_c_basic PRIVATE CoAkkaLoggerNative::core)

add_executable(coakka_logger_native_cpp_basic main.cpp)
target_link_libraries(coakka_logger_native_cpp_basic PRIVATE CoAkkaLoggerNative::native_cpp_connector)
