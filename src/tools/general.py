from typing import Dict, Optional

from fastmcp import FastMCP

from src.clients import SearchClientRegistry


class GeneralTools:
    def __init__(self, registry: SearchClientRegistry):
        self.registry = registry

    def register_tools(self, mcp: FastMCP):
        @mcp.tool()
        def general_api_request(
            method: str,
            path: str,
            params: Optional[Dict] = None,
            body: Optional[Dict] = None,
            cluster: Optional[str] = None,
        ):
            """Perform a general HTTP API request.
               Use this tool for any Elasticsearch/OpenSearch API that does not have a dedicated tool.

            Args:
                method: HTTP method (GET, POST, PUT, DELETE, etc.)
                path: API endpoint path
                params: Query parameters
                body: Request body
                cluster: Optional named cluster (call list_clusters for options;
                    defaults to *_DEFAULT_CLUSTER env var or the single configured cluster).
            """
            return self.registry.get(cluster).general_api_request(method, path, params, body)
