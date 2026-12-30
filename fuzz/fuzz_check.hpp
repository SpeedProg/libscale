#pragma once

#include <cmath>
#include <cstdlib>
#include <iostream>
#include <optional>

#include "libscale/types.hpp"

namespace libscale::fuzz {

/// Aborts, so that libFuzzer saves the input, when a guarantee does not hold.
inline void check(bool condition, const char* message) {
    if (!condition) {
        std::cerr << "Check failed: " << message << '\n';
        std::abort();
    }
}

/// The calculator may reject implausible input, but must never return NaN or infinity.
inline void check_finite(const std::optional<Measurement>& result) {
    if (!result) {
        return;
    }
    for (double const value :
         {result->weight.value, result->bmi, result->body_fat.value, result->water.value,
          result->muscle_mass.value, result->rfm, result->body_fat_v2.value, result->water_v2.value,
          result->ecw_v2.value, result->muscle_mass_v2.value}) {
        check(std::isfinite(value), "calculated metrics are finite");
    }
}

}  // namespace libscale::fuzz
