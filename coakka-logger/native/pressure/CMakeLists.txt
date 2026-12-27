cmake_minimum_required(VERSION 3.20)
project(CoAkkaLoggerNativePressureSample LANGUAGES C CXX)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED YES)
set(CMAKE_C_EXTENSIONS NO)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED YES)
set(CMAKE_CXX_EXTENSIONS NO)

find_package(CoAkkaLoggerNative CONFIG REQUIRED)

add_executable(coakka_logger_native_c_pressure main.c)
target_link_libraries(coakka_logger_native_c_pressure PRIVATE CoAkkaLoggerNative::core)

add_executable(coakka_logger_native_cpp_pressure main.cpp)
target_link_libraries(coakka_logger_native_cpp_pressure PRIVATE CoAkkaLoggerNative::native_cpp_connector)
