from typing import Dict, Optional

from fastmcp import FastMCP

from src.clients import SearchClientRegistry


class IndexTools:
    def __init__(self, registry: SearchClientRegistry):
        self.registry = registry

    def register_tools(self, mcp: FastMCP):
        @mcp.tool()
        def list_indices(cluster: Optional[str] = None) -> str:
            """List all indices.

            Args:
                cluster: Optional named cluster (call list_clusters for options;
                    defaults to *_DEFAULT_CLUSTER env var or the single configured cluster).
            """
            return self.registry.get(cluster).list_indices()

        @mcp.tool()
        def get_index(index: str, cluster: Optional[str] = None) -> Dict:
            """
            Returns information (mappings, settings, aliases) about one or more indices.

            Args:
                index: Name of the index
                cluster: Optional named cluster (call list_clusters for options;
                    defaults to *_DEFAULT_CLUSTER env var or the single configured cluster).
            """
            return self.registry.get(cluster).get_index(index=index)

        @mcp.tool()
        def create_index(index: str, body: Optional[Dict] = None, cluster: Optional[str] = None) -> Dict:
            """
            Create a new index.

            Args:
                index: Name of the index
                body: Optional index configuration including mappings and settings
                cluster: Optional named cluster (call list_clusters for options;
                    defaults to *_DEFAULT_CLUSTER env var or the single configured cluster).
            """
            return self.registry.get(cluster).create_index(index=index, body=body)

        @mcp.tool()
        def delete_index(index: str, cluster: Optional[str] = None) -> Dict:
            """
            Delete an index.

            Args:
                index: Name of the index
                cluster: Optional named cluster (call list_clusters for options;
                    defaults to *_DEFAULT_CLUSTER env var or the single configured cluster).
            """
            return self.registry.get(cluster).delete_index(index=index)
