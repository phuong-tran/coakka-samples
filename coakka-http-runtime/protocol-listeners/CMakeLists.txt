cmake_minimum_required(VERSION 3.24)
project(coakka_http_protocol_samples LANGUAGES C CXX)
find_package(CoAkkaHttpHost 2.5.0 EXACT CONFIG REQUIRED)
add_executable(coakka-http-c server.c)
add_executable(coakka-http-cpp server.cpp)
set_target_properties(coakka-http-c PROPERTIES
  C_STANDARD 11 C_STANDARD_REQUIRED YES C_EXTENSIONS NO)
set_target_properties(coakka-http-cpp PROPERTIES
  CXX_STANDARD 20 CXX_STANDARD_REQUIRED YES CXX_EXTENSIONS NO)
target_link_libraries(coakka-http-c PRIVATE CoAkkaHttp::host)
target_link_libraries(coakka-http-cpp PRIVATE CoAkkaHttp::host)
if(WIN32)
  foreach(sample IN ITEMS coakka-http-c coakka-http-cpp)
    add_custom_command(TARGET "${sample}" POST_BUILD
      COMMAND "${CMAKE_COMMAND}" -E copy_if_different
        "$<TARGET_FILE:CoAkkaHttp::host>" "$<TARGET_FILE_DIR:${sample}>")
  endforeach()
endif()
