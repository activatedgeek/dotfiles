from cloudflare import Cloudflare
from pyinfra.api.exceptions import FactError
from pyinfra.api.facts import FactBase

from pyinfra import host


class Zone(FactBase):
    def command(self, zone):
        client = Cloudflare(
            api_email=host.data.cloudflare_email,
            api_key=host.data.cloudflare_global_api_key,
        )

        result = client.zones.list(name=zone).result
        if len(result) != 1:
            raise FactError(f"Zone '{zone}' not found")

        return f"echo {result[0].id}"

    def process(self, output):
        return "".join(output).strip()


class DNSRecord(FactBase):
    def command(self, zone_id, type, record, value, zone_name=None):
        client = Cloudflare(
            api_email=host.data.cloudflare_email,
            api_key=host.data.cloudflare_global_api_key,
        )

        if zone_name:
            if record == "@":
                record = zone_name
            elif record != zone_name and not record.endswith(f".{zone_name}"):
                record = f"{record}.{zone_name}"
            filters = dict(match="all", name={"exact": record})
        else:
            filters = dict(match="any", name=record, content=value)

        results = client.dns.records.list(
            type=type,
            zone_id=zone_id,
            **filters,
        ).result

        results = [
            r
            for r in results
            if (r.type == type)
            and (r.name == record if zone_name else r.name.startswith(record))
            and (r.content == value or (type == "TXT" and r.content == f'"{value}"'))
        ]

        if len(results) == 1:
            return f"echo {results[0].id}"

        return "echo"

    def process(self, output):
        return "".join(output).strip() or None
