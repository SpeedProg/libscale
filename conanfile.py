import os
import re

from conan import ConanFile
from conan.errors import ConanException
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.files import copy, load


class LibscaleConan(ConanFile):
    name = "libscale"
    description = ("Library for reading Comfort Select USB scales and computing body "
                   "composition metrics from raw bio-impedance data.")
    license = "MIT"
    url = "https://github.com/SpeedProg/libscale"
    homepage = "https://github.com/SpeedProg/libscale"
    topics = ("scale", "bioimpedance", "health", "libusb", "sqlite")
    package_type = "library"
    settings = "os", "arch", "compiler", "build_type"
    options = {"shared": [True, False], "fPIC": [True, False]}
    default_options = {"shared": False, "fPIC": True}
    exports_sources = ("CMakeLists.txt", "cmake/*", "include/*", "src/*", "tests/*",
                       "tools/*", "LICENSE", "README.md")

    def set_version(self):
        # CMakeLists.txt is the only place that states the version.
        cmake = load(self, os.path.join(self.recipe_folder, "CMakeLists.txt"))
        match = re.search(r"project\(libscale VERSION ([0-9.]+)", cmake)
        if not match:
            raise ConanException("No libscale version found in CMakeLists.txt")
        self.version = match.group(1)

    def config_options(self):
        if self.settings.os == "Windows":
            del self.options.fPIC

    def requirements(self):
        # On Windows libusb comes from the system (MSYS2 ships pkg-config metadata
        # for it), matching how the dashboard is built there.
        if self.settings.os != "Windows":
            self.requires("libusb/1.0.30")
        self.requires("sqlite3/3.55.0")
        self.requires("sqlite_orm/1.8.2")
        self.requires("spdlog/1.17.0")
        self.requires("nlohmann_json/3.11.2")

    def build_requirements(self):
        self.test_requires("gtest/1.14.0")

    def layout(self):
        cmake_layout(self)

    def generate(self):
        deps = CMakeDeps(self)
        deps.generate()
        toolchain = CMakeToolchain(self)
        toolchain.variables["CMAKE_CXX_STANDARD"] = 20
        toolchain.variables["CMAKE_POSITION_INDEPENDENT_CODE"] = self.options.get_safe("fPIC",
                                                                                       True)
        toolchain.variables["LIBSCALE_BUILD_TESTS"] = not self.conf.get("tools.build:skip_test",
                                                                        default=False)
        toolchain.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()
        if not self.conf.get("tools.build:skip_test", default=False):
            # Run ctest directly instead of cmake.test() so the
            # --output-on-failure flag reliably reaches ctest (passing it via
            # CMake.test(cli_args=...) goes to ninja/make, and an inline
            # CTEST_OUTPUT_ON_FAILURE env entry is not honored by Conan).
            # Platform-specific test failures must be visible in CI logs.
            self.run("ctest --output-on-failure", env="conanrun")

    def package(self):
        cmake = CMake(self)
        cmake.install()
        copy(self, "LICENSE", src=self.source_folder,
             dst=os.path.join(self.package_folder, "licenses"))

    def package_info(self):
        self.cpp_info.set_property("cmake_file_name", "libscale")
        self.cpp_info.set_property("cmake_target_name", "libscale::libscale")
        self.cpp_info.libs = ["libscale"]
        if self.settings.os == "Windows" and not self.options.shared:
            # On Windows libusb is not part of the Conan graph (it comes from
            # the system, MSYS2 ships pkg-config metadata for it), so nothing
            # propagates it automatically. Static consumers link the archive
            # themselves and must resolve the libusb_* symbols, otherwise the
            # link fails on device.cpp. Shared consumers are covered: the DLL
            # links libusb when it is built. The cmake-install package config
            # handles this for non-Conan consumers via its pkg-config fallback.
            self.cpp_info.system_libs = ["usb-1.0"]
