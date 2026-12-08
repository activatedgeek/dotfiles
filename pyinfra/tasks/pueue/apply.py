from dataclasses import dataclass
from typing import ClassVar

from myinfra.facts import server as myserver_facts
from myinfra.operations import files as myfiles
from myinfra.utils import Binary
from pyinfra.api import deploy
from pyinfra.facts import server as server_facts
from pyinfra.operations import files

from pyinfra import host


@dataclass
class Pueue(Binary):
    gh_repo: ClassVar[str] = "Nukesor/pueue"
    version: ClassVar[str] = "v4.0.5"

    @property
    def asset_map(self):
        return {
            "amd64": {
                "name": "pueue-x86_64-unknown-linux-musl",
                "sha256sum": "5bf543b1861a5e5f449e38a5c6902cbcef473dca4d510023c22ec707b7c9307f",
            },
            "arm64": {
                "name": "pueue-aarch64-unknown-linux-musl",
                "sha256sum": "745a34f73719636dbb2b37b44e08c47f011dc46c13e49b84646abf3b88c7d3f5",
            },
        }


@dataclass
class Pueued(Pueue):
    @property
    def asset_map(self):
        return {
            "amd64": {
                "name": "pueued-x86_64-unknown-linux-musl",
                "sha256sum": "de73266add8b61d622bd011a078929a2a788609b7e8511fb07e9162e6977ad7e",
            },
            "arm64": {
                "name": "pueued-aarch64-unknown-linux-musl",
                "sha256sum": "0b93fbd026d8df88010189e4f2d7d300a4f16354a6e4f9b2a81ec4bd072f6797",
            },
        }


@deploy("Linux")
def apply_linux(arch, teardown=False):
    remote_home = host.get_fact(server_facts.Home)

    if teardown:
        files.file(
            name="Uninstall pueue",
            path=f"{remote_home}/.local/bin/pueue",
            present=False,
        )
        files.file(
            name="Uninstall pueued",
            path=f"{remote_home}/.local/bin/pueued",
            present=False,
        )
    else:
        binary = Pueue(arch)

        files.download(
            name="pueue",
            src=binary.src,
            dest=f"{remote_home}/.local/bin/pueue",
            sha256sum=binary.sha256sum,
            mode=755,
        )

        binary = Pueued(arch)
        files.download(
            name="pueued",
            src=binary.src,
            dest=f"{remote_home}/.local/bin/pueued",
            sha256sum=binary.sha256sum,
            mode=755,
        )


@deploy("Config")
def apply_config(teardown=False):
    remote_home = host.get_fact(server_facts.Home)

    myfiles.copy(
        name=f"{'Remove ' if teardown else ''}Aliases",
        src="tasks/pueue/files/.pueue_aliases",
        dest=f"{remote_home}/.local/profile/.pueue_aliases",
        mode=600,
        present=not teardown,
    )

    myfiles.copy(
        name=f"{'Remove ' if teardown else ''}prun",
        src="tasks/pueue/files/prun",
        dest=f"{remote_home}/.local/bin/prun",
        mode=755,
        present=not teardown,
    )

    if teardown:
        files.directory(
            name="Remove",
            path=f"{remote_home}/.config/pueue",
            present=False,
        )


@deploy("Pueue")
def apply():
    teardown = host.data.get("teardown", False)
    kernel = host.get_fact(server_facts.Kernel)
    if kernel == "Linux":
        arch = host.get_fact(myserver_facts.DpkgArch)
        apply_linux(arch, teardown=teardown)
        apply_config(teardown=teardown)
