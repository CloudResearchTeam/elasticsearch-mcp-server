from typing import Dict, Optional

from fastmcp import FastMCP

from src.clients import SearchClientRegistry


class DocumentTools:
    def __init__(self, registry: SearchClientRegistry):
        self.registry = registry

    def register_tools(self, mcp: FastMCP):
        @mcp.tool()
        def search_documents(index: str, body: Dict, cluster: Optional[str] = None) -> Dict:
            """
            Search for documents.

            Args:
                index: Name of the index
                body: Search query
                cluster: Optional named cluster (call list_clusters for options;
                    defaults to *_DEFAULT_CLUSTER env var or the single configured cluster).
            """
            return self.registry.get(cluster).search_documents(index=index, body=body)

        @mcp.tool()
        def index_document(index: str, document: Dict, id: Optional[str] = None, cluster: Optional[str] = None) -> Dict:
            """
            Creates or updates a document in the index.

            Args:
                index: Name of the index
                document: Document data
                id: Optional document ID
                cluster: Optional named cluster (call list_clusters for options;
                    defaults to *_DEFAULT_CLUSTER env var or the single configured cluster).
            """
            return self.registry.get(cluster).index_document(index=index, id=id, document=document)

        @mcp.tool()
        def get_document(index: str, id: str, cluster: Optional[str] = None) -> Dict:
            """
            Get a document by ID.

            Args:
                index: Name of the index
                id: Document ID
                cluster: Optional named cluster (call list_clusters for options;
                    defaults to *_DEFAULT_CLUSTER env var or the single configured cluster).
            """
            return self.registry.get(cluster).get_document(index=index, id=id)

        @mcp.tool()
        def delete_document(index: str, id: str, cluster: Optional[str] = None) -> Dict:
            """
            Delete a document by ID.

            Args:
                index: Name of the index
                id: Document ID
                cluster: Optional named cluster (call list_clusters for options;
                    defaults to *_DEFAULT_CLUSTER env var or the single configured cluster).
            """
            return self.registry.get(cluster).delete_document(index=index, id=id)

        @mcp.tool()
        def delete_by_query(index: str, body: Dict, cluster: Optional[str] = None) -> Dict:
            """
            Deletes documents matching the provided query.

            Args:
                index: Name of the index
                body: Query to match documents for deletion
                cluster: Optional named cluster (call list_clusters for options;
                    defaults to *_DEFAULT_CLUSTER env var or the single configured cluster).
            """
            return self.registry.get(cluster).delete_by_query(index=index, body=body)
