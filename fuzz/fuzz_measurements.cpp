#include <chrono>
#include <cstddef>
#include <cstdint>
#include <span>

#include "fuzz_check.hpp"
#include "libscale/calculator.hpp"
#include "libscale/device.hpp"
#include "libscale/types.hpp"
#include "libscale/units.hpp"

extern "C" auto LLVMFuzzerTestOneInput(const uint8_t* data, size_t size) -> int {
    using namespace libscale;
    constexpr size_t packet_size = 10;

    auto const measurements = UsbScaleDevice::parse_measurements(std::span{data, size});
    fuzz::check(measurements.size() == size / packet_size, "one measurement per complete packet");

    UserProfile user;
    user.height = units::Cm{170};
    user.gender = Gender::Female;
    user.activity_level = ActivityLevel::HomeGarden;
    user.birthday = std::chrono::year(1990) / 1 / 1;

    BioImpedanceCalculatorV1 const calculator;
    for (auto const& raw : measurements) {
        fuzz::check_finite(calculator.calculate(raw, user, ImpedancePathway::FootToFoot));
    }
    return 0;
}
