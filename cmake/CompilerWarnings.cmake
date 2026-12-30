# Compiler warnings for this project's own targets. Dependencies are not affected:
# their headers are included as system headers.
option(LIBSCALE_WARNINGS_AS_ERRORS "Treat compiler warnings as errors (enabled in CI)" OFF)

function(libscale_enable_warnings target)
    if(NOT CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
        return()
    endif()
    target_compile_options(${target} PRIVATE
        -Wall
        -Wextra
        -Wpedantic
        -Wshadow
        -Wconversion
        -Wsign-conversion
        -Wnon-virtual-dtor
        -Wold-style-cast
    )
    if(LIBSCALE_WARNINGS_AS_ERRORS)
        target_compile_options(${target} PRIVATE -Werror)
    endif()
endfunction()
