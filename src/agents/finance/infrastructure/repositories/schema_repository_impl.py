"""Schema repository implementation."""

import json
import os
from typing import Dict, Any, List, Set

from ...domain.repositories.schema_repository import SchemaRepository


class SchemaRepositoryImpl(SchemaRepository):
    """Implementation of schema repository for finance domain."""
    
    def __init__(self, utils_dir: str = None):
        if utils_dir is None:
            # Default to utils directory
            current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
            self.utils_dir = os.path.join(current_dir, 'utils')
        else:
            self.utils_dir = utils_dir
            
        self.table_schemas = self._load_all_schemas()
        self.relationships = self._load_relationships()
    
    def _load_all_schemas(self) -> Dict[str, List[Dict]]:
        """Load all available schemas."""
        schemas = {}
        schema_files = {
            'Vis_Ventas': 'Vis_Ventas..json',
            'vis_CarteraClientes': 'vis_CarteraClientes.json', 
            'IngresosClientes': 'IngresosClientes.json'
        }
        
        for table_name, filename in schema_files.items():
            file_path = os.path.join(self.utils_dir, filename)
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    schemas[table_name] = json.load(f)
        
        return schemas
    
    def _load_relationships(self) -> Dict:
        """Load table relationships."""
        rel_path = os.path.join(self.utils_dir, 'table_relationships.json')
        if os.path.exists(rel_path):
            with open(rel_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    async def get_relevant_schemas(self, query: str) -> Dict[str, Any]:
        """Get relevant database schemas for query."""
        # Use keyword-based detection for now
        required_tables = self._keyword_based_detection(query)
        
        # Expand related tables if necessary
        if len(required_tables) > 1:
            required_tables = self._expand_related_tables(required_tables)
        
        return {
            table: self.table_schemas[table] 
            for table in required_tables 
            if table in self.table_schemas
        }
    
    def get_table_relationships(self) -> Dict[str, Any]:
        """Get table relationships metadata."""
        return self.relationships
    
    def _keyword_based_detection(self, query: str) -> Set[str]:
        """Keyword-based table detection fallback."""
        query_lower = query.lower()
        relevant_tables = set()
        
        table_keywords = {
            'Vis_Ventas': ['venta', 'ventas', 'factura', 'producto', 'cliente', 'vendedor', 'estacion', 'remision'],
            'vis_CarteraClientes': ['cartera', 'credito', 'saldo', 'vencimiento', 'limite', 'documento', 'vencido'],
            'IngresosClientes': ['pago', 'pagos', 'contado', 'conciliacion', 'movimiento', 'aplicado', 'identificada']
        }
        
        for table, keywords in table_keywords.items():
            if any(keyword in query_lower for keyword in keywords):
                relevant_tables.add(table)
        
        return relevant_tables if relevant_tables else {'Vis_Ventas'}
    
    def _expand_related_tables(self, tables: Set[str]) -> Set[str]:
        """Expand table set to include related tables."""
        expanded = set(tables)
        
        # Add related tables based on defined relationships
        for rel in self.relationships.get('relationships', []):
            from_table = rel['from_table']
            to_table = rel['to_table']
            
            if from_table in tables and to_table in self.table_schemas:
                expanded.add(to_table)
            if to_table in tables and from_table in self.table_schemas:
                expanded.add(from_table)
        
        return expanded