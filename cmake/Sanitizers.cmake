# Sanitizer builds. Use a separate build directory, for example:
#   cmake --preset conan-release -B build/asan --toolchain build/Release/generators/conan_toolchain.cmake \
#     -DLIBSCALE_SANITIZE=address,undefined
# Dependencies from Conan and the system are not instrumented.
set(LIBSCALE_SANITIZE "" CACHE STRING
    "Sanitizers to build with: address,undefined or thread (empty: none)")

if(LIBSCALE_SANITIZE)
    if(NOT CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang" OR WIN32)
        message(FATAL_ERROR "LIBSCALE_SANITIZE needs GCC or Clang on a non-Windows system")
    endif()
    # These follow the build type's flags, so they replace -O3 and -DNDEBUG.
    add_compile_options(
        -fsanitize=${LIBSCALE_SANITIZE}
        -fno-sanitize-recover=all
        -fno-omit-frame-pointer
        -O1
        -g
        -UNDEBUG
    )
    add_compile_definitions(_GLIBCXX_ASSERTIONS)
    add_link_options(-fsanitize=${LIBSCALE_SANITIZE})
endif()

option(LIBSCALE_BUILD_FUZZERS "Build the libFuzzer targets (needs Clang)" OFF)
if(LIBSCALE_BUILD_FUZZERS)
    if(NOT CMAKE_CXX_COMPILER_ID MATCHES "Clang" OR NOT LIBSCALE_SANITIZE)
        message(FATAL_ERROR
            "LIBSCALE_BUILD_FUZZERS needs Clang and LIBSCALE_SANITIZE=address,undefined")
    endif()
    # Coverage feedback for the library code; the targets themselves link libFuzzer.
    add_compile_options(-fsanitize=fuzzer-no-link)
endif()
