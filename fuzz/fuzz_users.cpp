#include <cstddef>
#include <cstdint>
#include <span>
#include <string>

#include "fuzz_check.hpp"
#include "libscale/calculator.hpp"
#include "libscale/device.hpp"
#include "libscale/types.hpp"

extern "C" auto LLVMFuzzerTestOneInput(const uint8_t* data, size_t size) -> int {
    using namespace libscale;
    constexpr size_t packet_size = 16;
    constexpr size_t max_name_len = 10;

    auto const users = UsbScaleDevice::parse_users(std::span{data, size});
    fuzz::check(users.size() == size / packet_size, "one user per complete packet");

    RawMeasurement raw;
    raw.year = 2026;
    raw.month = 5;
    raw.day = 22;
    raw.weight_raw = 650;
    raw.imp5k = 500;
    raw.imp50k = 450;

    BioImpedanceCalculatorV1 const calculator;
    int slot = 0;
    for (auto const& user : users) {
        ++slot;
        fuzz::check(user.slot_id == slot, "slots are sequential");
        fuzz::check(user.device_user_id == "slot_" + std::to_string(slot), "ID matches slot");
        fuzz::check(user.name.size() <= max_name_len, "name fits its field");
        fuzz::check(user.activity_level >= ActivityLevel::Scarcely &&
                        user.activity_level <= ActivityLevel::HighLevel,
                    "activity level is a valid enum value");
        fuzz::check_finite(calculator.calculate(raw, user, ImpedancePathway::FootToFoot));
    }
    return 0;
}
