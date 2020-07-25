from conans import ConanFile, AutoToolsBuildEnvironment, tools
from conans.errors import ConanInvalidConfiguration
import glob
import os
import platform
import shutil


class VerilatorConan(ConanFile):
    name = "verilator"
    version = "4.022"
    license = "GPL-3.0"
    url = "https://github.com/bincrafters/conan-verilator"
    homepage = "https://www.veripool.org/wiki/verilator"
    description = "Verilator compiles synthesizable Verilog and Synthesis assertions into single- or multithreaded C++ or SystemC code"
    topics = ("conan", "verilog", "HDL", "EDA", "simulator", "hardware", "fpga", "asic")
    author = 'bincrafters <bincrafters@gmail.com>'

    settings = "os_build", "arch_build"
    _source_subfolder = "sources"

    def source(self):
        url = "https://www.veripool.org/ftp/verilator-{}.tgz".format(self.version)
        tools.get(url, sha256="3745611e83bfb35f24a626c803960dc0d4c1cae85a8f189f17f41e34e8c740ea")
        extracted_dir = "{}-{}".format(self.name, self.version)
        os.rename(extracted_dir, self._source_subfolder)

    def imports(self):
        imports_folder = os.path.join(self.imports_folder, "imports")
        os.mkdir(imports_folder)

    def _get_auto_tools(self):
        autoTools = AutoToolsBuildEnvironment(self, win_bash=tools.os_info.is_windows)
        return autoTools

    def build(self):
        with tools.environment_append({"PATH": [os.path.join(self.build_folder, "imports")]}):
            with tools.chdir(self.build_folder):
                autoTools = self._get_auto_tools()
                if platform.system() != "Windows":
                    if self.settings.arch_build == "x86":
                        autoTools.flags.append("-m32")
                    elif self.settings.arch_build == "x86_64":
                        autoTools.flags.append("-m64")
                    else:
                        raise ConanInvalidConfiguration("unknown arch_build: {}".format(str(self.settings.arch_build)))
                autoTools.configure(configure_dir=os.path.join(self.source_folder, self._source_subfolder))
                autoTools.make()

    def package(self):
        with tools.chdir(self.build_folder):
            autoTools = self._get_auto_tools()
            autoTools.install()
        self.copy(pattern="COPYING", dst="licenses", src=self._source_subfolder)
        shutil.rmtree(os.path.join(self.package_folder, "share/verilator/examples"))
        for f in glob.glob(os.path.join(self.package_folder, "bin", "*dbg*")):
            os.remove(f)

    def package_info(self):
        self.cpp_info.bindirs = ["bin"]
        self.cpp_info.includedirs = [os.path.join(self.package_folder, "share/verilator/include")]
        self.user_info.VERILATOR_ROOT = self.package_folder
        self.user_info.VERILATOR_ROOT_INCLUDE = os.path.join(self.package_folder, "share/verilator/include")
