cmake_minimum_required(VERSION 3.20)
project(coakka_warehouse LANGUAGES C CXX)

find_package(CoAkkaRuntimeNativeV2 3.4 EXACT CONFIG REQUIRED)
add_library(warehouse STATIC warehouse.c files.c streams.c lanes.c)
target_link_libraries(warehouse PUBLIC CoAkkaRuntimeNativeV2::runtime_v2)
if(WIN32)
  target_link_libraries(warehouse PRIVATE bcrypt ws2_32)
endif()

add_executable(warehouse-c main.c)
add_executable(warehouse-cpp main.cpp)
set_target_properties(warehouse warehouse-c PROPERTIES
  C_STANDARD 11 C_STANDARD_REQUIRED YES C_EXTENSIONS NO)
set_target_properties(warehouse-cpp PROPERTIES
  CXX_STANDARD 20 CXX_STANDARD_REQUIRED YES CXX_EXTENSIONS NO)
foreach(sample IN ITEMS warehouse-c warehouse-cpp)
  target_link_libraries(${sample} PRIVATE warehouse)
  if(WIN32)
    add_custom_command(TARGET "${sample}" POST_BUILD
      COMMAND "${CMAKE_COMMAND}" -E copy_if_different
        "$<TARGET_FILE:CoAkkaRuntimeNativeV2::runtime_v2>" "$<TARGET_FILE_DIR:${sample}>")
  endif()
endforeach()
