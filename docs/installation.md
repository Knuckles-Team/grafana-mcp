# Installation

`grafana-mcp` is a standard Python package and a prebuilt container image.

## Requirements

- **Python 3.12–3.14**.
- A POSIX runtime and the `mcp-grafana` release binary on PATH (target
  release v2.5.0; the release archive publishes checksums and a signature
  route).
- A reachable Grafana instance and a service-account token supplied to the
  connector process as `GRAFANA_MCP_API_KEY`.

The package and container do not install the upstream binary or the
instance. Imports and MCP discovery work without either; the readiness
probe names the gap when one is missing.

## From PyPI (recommended)

```bash
pip install "grafana-mcp[mcp]"
```

### Optional extras

| Extra | Install | Pulls in |
|---|---|---|
| `mcp` | `pip install "grafana-mcp[mcp]"` | The connector SDK with its MCP runtime |
| `all` | `pip install "grafana-mcp[all]"` | Everything above |

## From source

```bash
git clone https://github.com/Knuckles-Team/grafana-mcp.git
cd grafana-mcp
pip install -e ".[mcp,test]"
```

## The upstream binary

Install the first-party `mcp-grafana` release binary on the connector
host's PATH. Verify the archive checksum against the release's published
checksums before installing:

```bash
# example: verify then place on PATH
sha256sum -c checksums.txt --ignore-missing
install -m 0755 mcp-grafana ~/.local/bin/
mcp-grafana --version   # reports the release version
```

## Docker

```bash
IMAGE_REF='<registry>/grafana-mcp@sha256:<digest>'
docker pull "$IMAGE_REF"
```

The runtime image serves the package; the upstream binary must be present
in the image or mounted into it, and the credential must arrive through
the container environment, never a committed file.
