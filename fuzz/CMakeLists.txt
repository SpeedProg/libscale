# libFuzzer targets for the parsers that read raw bytes from the scale.
foreach(name users measurements)
    add_executable(fuzz_${name} fuzz_${name}.cpp)
    libscale_enable_warnings(fuzz_${name})
    target_link_libraries(fuzz_${name} PRIVATE libscale::libscale)
    target_link_options(fuzz_${name} PRIVATE -fsanitize=fuzzer)
endforeach()
