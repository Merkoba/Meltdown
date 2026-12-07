import json
import platform
import shutil
from pathlib import Path

from setuptools import find_packages, setup  # type: ignore

with open("meltdown/manifest.json", "r") as file:
    manifest = json.load(file)

title = manifest["title"]
program = manifest["program"]
version = manifest["version"]


def post_install():
    system = platform.system()

    if system == "Linux":
        try:
            copy_icon_file()
            create_desktop_file()
        except Exception as e:
            print(f"Error during post install: {e}")


def copy_icon_file():
    source = Path(f"{program}/icon.png").expanduser().resolve()
    destination = Path(f"~/.local/share/icons/{program}.png").expanduser().resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def create_desktop_file():
    content = f"""[Desktop Entry]
Version=1.0
Name={title}
Exec={Path(f"~/.local/bin/{program}").expanduser().resolve()}
Icon={Path(f"~/.local/share/icons/{program}.png").expanduser().resolve()}
Terminal=false
Type=Application
Categories=Utility;
"""

    file_path = (
        Path(f"~/.local/share/applications/{program}.desktop").expanduser().resolve()
    )

    file_path.parent.mkdir(parents=True, exist_ok=True)

    with open(file_path, "w") as f:
        f.write(content)


with open("requirements.txt") as f:
    requirements = f.read().splitlines()

package_data = {}
package_data[program] = ["*.png", "*.jpg", "*.json", "*.txt"]

setup(
    name=title,
    version=version,
    license="GPL-3.0-only",
    install_requires=requirements,
    packages=find_packages(where="."),
    package_dir={"": "."},
    package_data=package_data,
    entry_points={
        "console_scripts": [
            f"{program}={program}.main:main",
        ],
    },
    extras_require={},
)

post_install()
