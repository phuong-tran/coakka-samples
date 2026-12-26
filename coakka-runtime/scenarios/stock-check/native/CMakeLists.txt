cmake_minimum_required(VERSION 3.20)
project(coakka_stock_check LANGUAGES C CXX)

find_package(CoAkkaRuntimeNativeV2 3.4 EXACT CONFIG REQUIRED)
add_library(inventory STATIC stock.c)
target_link_libraries(inventory PUBLIC CoAkkaRuntimeNativeV2::runtime_v2)

add_executable(stock-c main.c)
add_executable(stock-cpp main.cpp)
set_target_properties(inventory stock-c PROPERTIES
  C_STANDARD 11 C_STANDARD_REQUIRED YES C_EXTENSIONS NO)
set_target_properties(stock-cpp PROPERTIES
  CXX_STANDARD 20 CXX_STANDARD_REQUIRED YES CXX_EXTENSIONS NO)

foreach(sample IN ITEMS stock-c stock-cpp)
  target_link_libraries(${sample} PRIVATE inventory)
  if(WIN32)
    add_custom_command(TARGET "${sample}" POST_BUILD
      COMMAND "${CMAKE_COMMAND}" -E copy_if_different
        "$<TARGET_FILE:CoAkkaRuntimeNativeV2::runtime_v2>" "$<TARGET_FILE_DIR:${sample}>")
  endif()
endforeach()
