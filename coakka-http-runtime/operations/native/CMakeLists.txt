cmake_minimum_required(VERSION 3.24)
project(coakka_http_operations LANGUAGES C CXX)

find_package(CoAkkaHttpHost 2.5.0 EXACT CONFIG REQUIRED)
add_library(operations STATIC operations.c handlers.c)
target_link_libraries(operations PUBLIC CoAkkaHttp::host)

add_executable(operations-c main.c)
add_executable(operations-cpp main.cpp)
set_target_properties(operations operations-c PROPERTIES
  C_STANDARD 11 C_STANDARD_REQUIRED YES C_EXTENSIONS NO)
set_target_properties(operations-cpp PROPERTIES
  CXX_STANDARD 20 CXX_STANDARD_REQUIRED YES CXX_EXTENSIONS NO)
foreach(sample IN ITEMS operations-c operations-cpp)
  target_link_libraries(${sample} PRIVATE operations)
  if(WIN32)
    add_custom_command(TARGET "${sample}" POST_BUILD
      COMMAND "${CMAKE_COMMAND}" -E copy_if_different
        "$<TARGET_FILE:CoAkkaHttp::host>" "$<TARGET_FILE_DIR:${sample}>")
  endif()
endforeach()
