from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar

from myinfra.facts import server as myserver_facts
from myinfra.operations import files as myfiles
from myinfra.utils import Binary
from pyinfra.api import deploy
from pyinfra.facts import server as server_facts
from pyinfra.operations import brew

from pyinfra import host


@dataclass
class RipGrep(Binary):
    gh_repo: ClassVar[str] = "BurntSushi/ripgrep"
    version: ClassVar[str] = "16.0.0"

    @property
    def asset_map(self):
        return {
            "amd64": {
                "name": f"ripgrep-{self.version}-x86_64-unknown-linux-musl.tar.gz",
                "sha256sum": "a60f4ad2206cb0234c077d9789231fd8a0f9895ff2e2dbbb3d2c944dc14b2613",
            },
            "arm64": {
                "name": f"ripgrep-{self.version}-aarch64-unknown-linux-gnu.tar.gz",
                "sha256sum": "f27e3e91d65cb9c31bbc607444a9d315ad5657ac4f2794991832d5d1f9e8b2f7",
            },
        }


@deploy("MacOS")
def apply_macos(teardown=False):
    brew.packages(
        name=f"{'Uni' if teardown else 'I'}nstall",
        packages=["ripgrep"],
        present=not teardown,
    )


@deploy("Linux")
def apply_linux(arch, teardown=False):
    remote_home = host.get_fact(server_facts.Home)

    binary = RipGrep(arch)

    myfiles.download(
        name=f"{'Uni' if teardown else 'I'}nstall",
        src=binary.src,
        src_dir=Path(Path(binary.src).stem).stem,
        dest=f"{remote_home}/.local/bin/rg",
        sha256sum=binary.sha256sum,
        mode=755,
        present=not teardown,
    )


@deploy("RipGrep")
def apply():
    teardown = host.data.get("teardown", False)
    kernel = host.get_fact(server_facts.Kernel)
    if kernel == "Darwin":
        apply_macos(teardown=teardown)
    elif kernel == "Linux":
        arch = host.get_fact(myserver_facts.DpkgArch)
        apply_linux(arch, teardown=teardown)
