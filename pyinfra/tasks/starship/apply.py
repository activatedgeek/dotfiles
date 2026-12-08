from dataclasses import dataclass
from typing import ClassVar

from myinfra.facts import server as myserver_facts
from myinfra.operations import files as myfiles
from myinfra.utils import Binary
from pyinfra.api import deploy
from pyinfra.facts import server as server_facts
from pyinfra.operations import brew, files

from pyinfra import host


@dataclass
class Starship(Binary):
    gh_repo: ClassVar[str] = "starship/starship"
    version: ClassVar[str] = "v1.28.0"

    @property
    def asset_map(self):
        return {
            "amd64": {
                "name": "starship-x86_64-unknown-linux-musl.tar.gz",
                "sha256sum": "45a1c2f13678244c592d39d8b0207230f1336333dabada278c33a31bbf2246de",
            },
            "arm64": {
                "name": "starship-aarch64-unknown-linux-musl.tar.gz",
                "sha256sum": "ab98585106a5480dfd9b44daff3f6d064bb2dbc6fd266a287d87d079912fb372",
            },
        }


@deploy("Config")
def apply_config(teardown=False):
    remote_home = host.get_fact(server_facts.Home)

    files.directory(
        name="Config Dir.",
        path=f"{remote_home}/.config",
        mode=700,
        present=True,
    )

    myfiles.copy(
        name="Settings",
        src="tasks/starship/files/starship.toml",
        dest=f"{remote_home}/.config/starship.toml",
        present=not teardown,
        mode=600,
    )


@deploy("MacOS")
def apply_macos(teardown=False):
    brew.packages(
        name=f"{'Uni' if teardown else 'I'}nstall",
        packages=["starship"],
        present=not teardown,
    )


@deploy("Linux")
def apply_linux(arch, teardown=False):
    binary = Starship(arch)

    myfiles.download(
        name=f"{'Uni' if teardown else 'I'}nstall",
        src=binary.src,
        dest=f"{host.get_fact(server_facts.Home)}/.local/bin/starship",
        sha256sum=binary.sha256sum,
        present=not teardown,
        mode=755,
    )


@deploy("Starship")
def apply():
    teardown = host.data.get("teardown", False)
    kernel = host.get_fact(server_facts.Kernel)
    if kernel == "Darwin":
        apply_macos(teardown=teardown)
    elif kernel == "Linux":
        arch = host.get_fact(myserver_facts.DpkgArch)
        apply_linux(arch, teardown=teardown)

    apply_config(teardown=teardown)
