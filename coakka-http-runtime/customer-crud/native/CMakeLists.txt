cmake_minimum_required(VERSION 3.24)
project(coakka_http_customer_samples LANGUAGES C CXX)

find_package(CoAkkaHttpHost 2.5.0 EXACT CONFIG REQUIRED)
find_package(SQLite3 3.38 REQUIRED)
find_package(PkgConfig REQUIRED)
pkg_check_modules(UTF8PROC REQUIRED IMPORTED_TARGET libutf8proc)

add_library(customer-api STATIC customers.c)
target_link_libraries(customer-api PUBLIC CoAkkaHttp::host PRIVATE SQLite::SQLite3 PkgConfig::UTF8PROC)

add_executable(customer-c server.c)
add_executable(customer-cpp server.cpp)
set_target_properties(customer-api customer-c PROPERTIES
  C_STANDARD 11 C_STANDARD_REQUIRED YES C_EXTENSIONS NO)
set_target_properties(customer-cpp PROPERTIES
  CXX_STANDARD 20 CXX_STANDARD_REQUIRED YES CXX_EXTENSIONS NO)
foreach(sample IN ITEMS customer-c customer-cpp)
  target_link_libraries(${sample} PRIVATE customer-api)
  if(WIN32)
    add_custom_command(TARGET "${sample}" POST_BUILD
      COMMAND "${CMAKE_COMMAND}" -E copy_if_different
        "$<TARGET_FILE:CoAkkaHttp::host>" "$<TARGET_FILE_DIR:${sample}>")
  endif()
endforeach()
