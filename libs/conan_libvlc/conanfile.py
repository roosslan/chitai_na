
import os
import shutil

from conans import ConanFile, tools


class LibVLCRuntimeConan(ConanFile):
    name = "libvlc-runtime"
    version = "3.0.24"
    license = "LGPL-2.1-or-later"
    url = "https://www.videolan.org/vlc/"
    description = "Prebuilt VLC runtime for Windows x64"

    settings = "os", "arch"

    _archive = "vlc-3.0.24-win64.zip"
    _url = (
        "https://download.videolan.org/pub/vlc/3.0.24/"
        "win64/vlc-3.0.24-win64.zip"
    )
    _sha256 = (
        "fcf30850371ad10c9373cc4f0f4501e7"
        "dee49e3e9ae9f20c72fb2661a1ca6323"
    )

    def configure(self):
        if self.settings.os != "Windows":
            raise Exception("Windows only")

        if self.settings.arch != "x86_64":
            raise Exception("Windows x64 only")


    def source(self):
        tools.get(
            self._url,
            destination="vlc-extracted",
            sha256=self._sha256
        )

        extracted = os.path.join(
            self.source_folder, "vlc-extracted"
        )

        self.output.info("Extracted VLC files:")
        for root, dirs, files in os.walk(extracted):
            for filename in files:
                if filename.lower() == "libvlc.dll":
                    self.output.info(
                        "Found libvlc.dll: {}".format(
                            os.path.join(root, filename)
                        )
                    )

    def package(self):
        self.output.info("source_folder = {}".format(self.source_folder))

        for root, dirs, files in os.walk(self.source_folder):
            self.output.info("DIR: {}".format(root))

            for filename in files:
                if "vlc" in filename.lower():
                    self.output.info("FILE: {}".format(
                        os.path.join(root, filename)
                    ))
        extracted = os.path.join(
            self.source_folder, "vlc-extracted"
        )

        dll_path = None

        for root, dirs, files in os.walk(extracted):
            for filename in files:
                if filename.lower() == "libvlc.dll":
                    dll_path = os.path.join(root, filename)
                    break
            if dll_path:
                break

        if not dll_path:
            raise Exception(
                "libvlc.dll not found. "
                "Inspect the 'Extracted VLC files' output."
            )

        # VLC DLL is located inside the extracted VLC directory.
        vlc_root = os.path.dirname(dll_path)

        destination = os.path.join(
            self.package_folder, "bin"
        )

        shutil.copytree(
            vlc_root,
            destination,
            dirs_exist_ok=True
        )


    def package_info(self):
        self.cpp_info.bindirs = ["bin"]
        self.env_info.VLC_PLUGIN_PATH = os.path.join(
            self.package_folder, "bin", "plugins"
        )
