"""Named-cluster registry for SearchClient instances.

Lets a single MCP server instance hold connections to multiple Elasticsearch
or OpenSearch clusters and route each tool call to the requested cluster by
name.

Configuration sources, in order of preference:
1. ELASTICSEARCH_CLUSTERS_CONFIG / OPENSEARCH_CLUSTERS_CONFIG points at a JSON
   file mapping cluster name -> connection config (hosts, api_key, username,
   password, verify_certs, timeout).
2. Legacy single-cluster environment variables (ELASTICSEARCH_HOSTS etc.)
   produce a one-entry registry keyed "default" so existing setups keep
   working unchanged.
"""

import json
import os
from typing import Dict, List, Optional

from dotenv import load_dotenv

from src.clients.common.client import SearchClient


_LEGACY_CLUSTER_NAME = "default"


class UnknownClusterError(ValueError):
    """Raised when a tool requests a cluster name that isn't configured."""


class SearchClientRegistry:
    def __init__(self, engine_type: str):
        self.engine_type = engine_type
        self._clients: Dict[str, SearchClient] = {}
        self._default: Optional[str] = None
        self._load()

    def _load(self) -> None:
        load_dotenv()
        prefix = self.engine_type.upper()

        config_path = os.environ.get(f"{prefix}_CLUSTERS_CONFIG")
        if config_path:
            self._load_from_file(config_path, prefix)
        else:
            self._load_legacy(prefix)

        env_default = os.environ.get(f"{prefix}_DEFAULT_CLUSTER")
        if env_default:
            if env_default not in self._clients:
                raise UnknownClusterError(
                    f"{prefix}_DEFAULT_CLUSTER={env_default!r} is not in the "
                    f"configured cluster list: {sorted(self._clients)}"
                )
            self._default = env_default
        elif self._default is None and len(self._clients) == 1:
            self._default = next(iter(self._clients))

    def _load_from_file(self, path: str, prefix: str) -> None:
        with open(path, "r", encoding="utf-8") as fh:
            raw = json.load(fh)
        if not isinstance(raw, dict) or not raw:
            raise ValueError(
                f"{prefix}_CLUSTERS_CONFIG file {path!r} must be a non-empty "
                f"JSON object mapping cluster name to connection config"
            )
        for name, cluster_cfg in raw.items():
            self._clients[name] = SearchClient(
                _normalize_config(cluster_cfg), self.engine_type
            )

    def _load_legacy(self, prefix: str) -> None:
        hosts_str = os.environ.get(f"{prefix}_HOSTS", "https://localhost:9200")
        config = {
            "hosts": [h.strip() for h in hosts_str.split(",")],
            "username": os.environ.get(f"{prefix}_USERNAME"),
            "password": os.environ.get(f"{prefix}_PASSWORD"),
            "api_key": os.environ.get(f"{prefix}_API_KEY"),
            "verify_certs": os.environ.get("VERIFY_CERTS", "false").lower() == "true",
            "timeout": _maybe_float(os.environ.get("REQUEST_TIMEOUT")),
        }
        self._clients[_LEGACY_CLUSTER_NAME] = SearchClient(config, self.engine_type)

    def get(self, name: Optional[str] = None) -> SearchClient:
        if name is None:
            if self._default is None:
                raise UnknownClusterError(
                    "No cluster specified and no default could be inferred. "
                    f"Set ELASTICSEARCH_DEFAULT_CLUSTER or pass `cluster` "
                    f"explicitly. Available: {sorted(self._clients)}"
                )
            name = self._default
        if name not in self._clients:
            raise UnknownClusterError(
                f"Unknown cluster {name!r}. Available: {sorted(self._clients)}"
            )
        return self._clients[name]

    def names(self) -> List[str]:
        return sorted(self._clients)

    def default(self) -> Optional[str]:
        return self._default


def _normalize_config(cluster_cfg: Dict) -> Dict:
    if not isinstance(cluster_cfg, dict):
        raise ValueError(
            f"Cluster config entry must be a JSON object, got {type(cluster_cfg).__name__}"
        )
    hosts = cluster_cfg.get("hosts")
    if isinstance(hosts, str):
        hosts = [h.strip() for h in hosts.split(",")]
    elif not isinstance(hosts, list):
        raise ValueError("Cluster config 'hosts' must be a string or list of strings")
    return {
        "hosts": hosts,
        "username": cluster_cfg.get("username"),
        "password": cluster_cfg.get("password"),
        "api_key": cluster_cfg.get("api_key"),
        "verify_certs": bool(cluster_cfg.get("verify_certs", False)),
        "timeout": _maybe_float(cluster_cfg.get("timeout")),
    }


def _maybe_float(value) -> Optional[float]:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None
