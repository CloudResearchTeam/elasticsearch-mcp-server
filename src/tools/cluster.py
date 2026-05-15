from typing import Dict, List, Optional

from fastmcp import FastMCP

from src.clients import SearchClientRegistry


class ClusterTools:
    def __init__(self, registry: SearchClientRegistry):
        self.registry = registry

    def register_tools(self, mcp: FastMCP):
        @mcp.tool()
        def list_clusters() -> Dict:
            """List the named clusters this MCP server is connected to.

            Returns the cluster names and which one is the default. Use a name
            from this list as the `cluster` argument on other tools to target
            that specific cluster.
            """
            return {
                "clusters": self.registry.names(),
                "default": self.registry.default(),
            }

        @mcp.tool()
        def get_cluster_health(cluster: Optional[str] = None) -> Dict:
            """Returns basic information about the health of the cluster.

            Args:
                cluster: Optional named cluster (call list_clusters for options;
                    defaults to *_DEFAULT_CLUSTER env var or the single configured cluster).
            """
            return self.registry.get(cluster).get_cluster_health()

        @mcp.tool()
        def get_cluster_stats(cluster: Optional[str] = None) -> Dict:
            """Returns high-level overview of cluster statistics.

            Args:
                cluster: Optional named cluster (call list_clusters for options;
                    defaults to *_DEFAULT_CLUSTER env var or the single configured cluster).
            """
            return self.registry.get(cluster).get_cluster_stats()
