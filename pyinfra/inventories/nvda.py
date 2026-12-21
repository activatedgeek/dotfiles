from pathlib import Path

from dotenv import dotenv_values
from myinfra.inventory import Inventory
from pyinfra.api import config, exceptions

## Ensure SSH keys and env file.
for f in ["tasks/ssh/files/nvda/id_ed25519", "tasks/ssh/files/nvda/id_ed25519.pub", "inventories/nvda.env"]:
    if not Path(f).is_file():
        raise exceptions.InventoryError(f"File {f} not found.")

inventory_env = dotenv_values(Path(__file__).with_suffix(".env"))

inventory = Inventory(
    vars=dict(
        email=inventory_env["NVIDIA_EMAIL"],
        ssh_user=inventory_env["NVIDIA_EMAIL"].split("@")[0],
        ssh_key="tasks/ssh/files/nvda/id_ed25519",
        ssh_config_file="/dev/null",
        ## Secrets.
        dagshub_username=inventory_env.get("DAGSHUB_USERNAME"),
        dagshub_user_token=inventory_env.get("DAGSHUB_USER_TOKEN"),
        discord_webhook_token=inventory_env.get("DISCORD_WEBHOOK_TOKEN"),
        dockerhub_username=inventory_env.get("DOCKERHUB_USERNAME"),
        dockerhub_password=inventory_env.get("DOCKERHUB_PASSWORD"),
        gitlab_token=inventory_env.get("GITLAB_TOKEN"),
        hf_token=inventory_env.get("HF_TOKEN"),
        ngc_api_key=inventory_env.get("NGC_API_KEY"),
        nvinf_api_key=inventory_env.get("NVINF_API_KEY"),
        openai_api_key=inventory_env.get("OPENAI_API_KEY"),
        opensandbox_domain=inventory_env.get("OPENSANDBOX_DOMAIN"),
        opensandbox_api_key=inventory_env.get("OPENSANDBOX_API_KEY"),
        s8k_access_key_id=inventory_env.get("S8K_ACCESS_KEY_ID"),
        s8k_secret_access_key=inventory_env.get("S8K_SECRET_ACCESS_KEY"),
        wandb_api_key=inventory_env.get("WANDB_API_KEY"),
        wandb_username=inventory_env.get("WANDB_USERNAME"),
        wandb_entity=inventory_env.get("WANDB_ENTITY"),
    ),
    binary_versions=config.BINARY_VERSIONS,
)

inventory.hosts = [
    Inventory.Host(
        name="@local",
        skip_tasks={"bitwarden", "codex", "mega", "tailscale"},
    ),
    Inventory.Host(
        name="desk",
        vars=dict(
            ssh_hostname="aiapps-070225.dyn.nvidia.com",
            store_home="/home/${USER}/store",
        ),
    ),
    ##
    # For partition info, run
    #   ```shell
    #   scontrol show partitions | grep -E "PartitionName|AllowQos|QoS"
    #   ```
    # For qos info, run
    #   ```shell
    #   sacctmgr show qos format=Name%16,MaxWall,MinTRES,MaxTRES,MaxJobsPU,MaxSubmitPU,MaxTRESPU
    #   ```
    Inventory.Host(
        ## NOTE: Shares fs with aws-cmh-2.
        name="aws-cmh",
        vars=dict(
            ssh_hostname="aws-cmh-slurm-1-dc-03.nvidia.com",
            ssh_code_hostname="aws-cmh-slurm-1-vscode-02.nvidia.com",
            ssh_aliases=["cmh"],
            store_home="/lustre/fsw/portfolios/nemotron/users/${USER}",
            sbatch_account="nemotron_reason_science",
            sbatch_gpus_per_node=4,
            sbatch_partitions=dict(
                gpu=dict(partition="batch", time="04:00:00", overrides=dict(gpus_per_node=4)),
                gpu_interactive=dict(
                    partition="batch", qos="interactive", time="04:00:00", overrides=dict(gpus_per_node=4)
                ),
                cpu=dict(partition="cpu", time="1-00:00:00"),
                cpu_interactive=dict(partition="cpu", qos="cpu-interactive", time="1-00:00:00"),
            ),
            enroot_mounts=["/lustre/fsw"],
        ),
    ),
    Inventory.Host(
        name="aws-pdx",
        vars=dict(
            ssh_hostname="aws-pdx-slurm-1-dc-02.nvidia.com",
            ssh_aliases=["pdx"],
            store_home="/lustre/fsw/portfolios/nemotron/users/${USER}",
            sbatch_account="nemotron_reason_science",
            sbatch_gpus_per_node=8,
            sbatch_partitions=dict(
                gpu=dict(partition="batch", time="04:00:00"),
                gpu_interactive=dict(partition="batch", qos="interactive", time="04:00:00"),
                cpu=dict(partition="cpu", time="04:00:00"),
                cpu_interactive=dict(partition="cpu", qos="cpu-interactive", time="1-00:00:00"),
            ),
            enroot_mounts=["/lustre/fsw"],
        ),
    ),
    Inventory.Host(
        name="cw-dfw",
        vars=dict(
            ssh_hostname="cw-dfw-cs-001-dc-03.cw-dfw-cs-001.hpc.nvidia.com",
            ssh_aliases=["dfw"],
            store_home="/lustre/fsw/portfolios/nemotron/users/${USER}",
            sbatch_account="nemotron_reason_science",
            sbatch_gpus_per_node=8,
            sbatch_partitions=dict(
                gpu=dict(partition="batch", time="04:00:00"),
                gpu_interactive=dict(partition="interactive", time="04:00:00"),
                cpu=dict(partition="cpu", time="04:00:00"),
                cpu_interactive=dict(partition="cpu_interactive", time="04:00:00"),
            ),
            enroot_mounts=["/lustre/fsw"],
        ),
    ),
    Inventory.Host(
        name="eos",
        vars=dict(
            ssh_hostname="login-eos.nvidia.com",
            store_home="/lustre/fsw/nemotron_reason_science/users/${USER}",
            sbatch_account="nemotron_reason_science",
            sbatch_gpus_per_node=8,
            sbatch_partitions=dict(
                gpu=dict(partition="batch", time="04:00:00", overrides=dict(gpus_per_node=-1)),
                gpu_interactive=dict(partition="interactive", time="04:00:00", overrides=dict(gpus_per_node=-1)),
            ),
            enroot_mounts=["/lustre/fsw"],
        ),
    ),
    Inventory.Host(
        name="nb-hel",
        vars=dict(
            ssh_hostname="nb-hel-cs-001-dc-02.nvidia.com",
            ssh_aliases=["hel"],
            ssh_code_hostname="nb-hel-cs-001-vscode-02.nvidia.com",
            store_home="/lustre/fsw/portfolios/nemotron/users/${USER}",
            sbatch_account="nemotron_reason_science",
            sbatch_gpus_per_node=4,
            sbatch_partitions=dict(
                gpu=dict(partition="batch", time="04:00:00"),
                gpu_interactive=dict(partition="interactive", qos="interactive", time="04:00:00"),
                cpu=dict(partition="cpu", time="04:00:00"),
                cpu_interactive=dict(partition="cpu_interactive", time="02:00:00"),
            ),
            enroot_mounts=["/lustre/fsw", "/scratch/fsw"],
        ),
    ),
    Inventory.Host(
        name="nsc-lhr",
        vars=dict(
            ssh_hostname="nsc-lhr-slurm-1-dc-02.nvidia.com",
            ssh_aliases=["lhr"],
            ssh_code_hostname="nsc-lhr-slurm-1-vscode-02.nvidia.com",
            store_home="/scratch/fsw/portfolios/nemotron/users/${USER}",
            sbatch_account="nemotron_reason_science",
            sbatch_gpus_per_node=4,
            sbatch_partitions=dict(
                gpu=dict(partition="batch", time="04:00:00", overrides=dict(gpus_per_node=4)),
                gpu_interactive=dict(
                    partition="batch", qos="interactive", time="04:00:00", overrides=dict(gpus_per_node=4)
                ),
                cpu=dict(partition="cpu", time="7-00:00:00"),
                cpu_interactive=dict(partition="cpu", qos="cpu-interactive", time="1-00:00:00"),
            ),
            enroot_mounts=["/lustre/fsw", "/scratch/fsw"],
        ),
    ),
    Inventory.Host(
        name="nsc-svg",
        vars=dict(
            ssh_hostname="nsc-svg-slurm-1-dc-02.nvidia.com",
            ssh_aliases=["svg"],
            store_home="/scratch/fsw/portfolios/nemotron/users/${USER}",
            sbatch_account="nemotron_reason_science",
            sbatch_gpus_per_node=8,
            sbatch_partitions=dict(
                gpu=dict(partition="batch", time="04:00:00"),
                gpu_interactive=dict(partition="batch", qos="interactive", time="04:00:00"),
                cpu=dict(partition="cpu", time="7-00:00:00"),
                cpu_interactive=dict(partition="cpu", qos="cpu-interactive", time="1-00:00:00"),
            ),
            enroot_mounts=["/lustre/fsw", "/scratch/fsw"],
        ),
    ),
    Inventory.Host(
        name="oci-hsg",
        vars=dict(
            ssh_hostname="oci-hsg-cs-001-dc-03.nvidia.com",
            ssh_aliases=["hsg"],
            ssh_code_hostname="oci-hsg-cs-001-vscode-02.nvidia.com",
            store_home="/lustre/fsw/portfolios/nemotron/users/${USER}",
            sbatch_account="nemotron_reason_science",
            sbatch_gpus_per_node=4,
            sbatch_partitions=dict(
                gpu=dict(partition="batch", time="04:00:00", overrides=dict(gpus_per_node=4)),
                gpu_interactive=dict(
                    partition="batch", qos="interactive", time="04:00:00", overrides=dict(gpus_per_node=4)
                ),
                cpu=dict(partition="cpu", time="04:00:00"),
                cpu_interactive=dict(partition="cpu", qos="cpu-short", time="02:00:00"),
            ),
            enroot_mounts=["/lustre/fsw", "/lustre/fs1"],
        ),
    ),
    Inventory.Host(
        name="oci-iad",
        vars=dict(
            ssh_hostname="oci-iad-slurm-1-dc-03.nvidia.com",
            ssh_aliases=["iad"],
            store_home="/lustre/fsw/portfolios/llmservice/users/${USER}",
            sbatch_account="nemotron_reason_science",
            sbatch_gpus_per_node=8,
            sbatch_partitions=dict(
                gpu=dict(partition="batch", time="04:00:00"),
                gpu_interactive=dict(partition="batch", qos="interactive", time="04:00:00"),
                cpu=dict(partition="cpu", time="04:00:00"),
                cpu_interactive=dict(partition="cpu", qos="cpu-interactive", time="1-00:00:00"),
            ),
            enroot_mounts=["/lustre/fsw"],
        ),
    ),
    Inventory.Host(
        name="oci-nrt",
        vars=dict(
            ssh_hostname="oci-nrt-cs-001-dc-03.nvidia.com",
            ssh_aliases=["nrt"],
            store_home="/lustre/fsw/portfolios/nemotron/users/${USER}",
            sbatch_account="nemotron_reason_science",
            sbatch_gpus_per_node=8,
            sbatch_partitions=dict(
                gpu=dict(partition="batch_block1", time="04:00:00"),
                gpu_interactive=dict(partition="interactive", time="04:00:00"),
                cpu=dict(partition="cpu", time="04:00:00"),
                cpu_interactive=dict(partition="cpu_interactive", time="1-00:00:00"),
            ),
            enroot_mounts=["/lustre/fsw"],
        ),
    ),
    Inventory.Host(
        name="oci-ord",
        vars=dict(
            ssh_hostname="cs-oci-ord-dc-03.nvidia.com",
            ssh_aliases=["ord"],
            store_home="/lustre/fsw/portfolios/llmservice/users/${USER}",
            sbatch_account="nemotron_reason_science",
            sbatch_gpus_per_node=8,
            sbatch_partitions=dict(
                gpu=dict(partition="polar,polar3,polar4", time="04:00:00"),
                gpu_interactive=dict(partition="interactive", time="04:00:00"),
                cpu=dict(partition="cpu", time="04:00:00"),
                cpu_interactive=dict(partition="cpu_interactive", time="1-00:00:00"),
            ),
            enroot_mounts=["/lustre/fsw"],
        ),
    ),
]

desktop_group = Inventory.Group(name="desktop", hosts={"desk"})
slurm_group = Inventory.Group(
    name="slurm",
    hosts={
        "aws-cmh",
        "aws-pdx",
        "cw-dfw",
        "eos",
        "nb-hel",
        "nsc-lhr",
        "nsc-svg",
        "oci-hsg",
        "oci-iad",
        "oci-nrt",
        "oci-ord",
    },
)

inventory.groups = [
    Inventory.Group(name="mac", hosts={"@local"}),
    desktop_group,
    slurm_group,
    Inventory.Group(
        name="linux",
        hosts=desktop_group.hosts | slurm_group.hosts,
        vars=dict(
            term="xterm-256color",
        ),
    ),
]

globals().update(inventory.resolve(skip_hosts={"aws-pdx", "nsc-svg", "oci-hsg", "oci-iad", "oci-nrt", "oci-ord"}))
