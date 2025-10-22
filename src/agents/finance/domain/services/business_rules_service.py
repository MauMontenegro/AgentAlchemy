"""Business rules domain service."""

import re
from typing import Dict, List

from src.shared.infrastructure.config_loader import ConfigLoader
from ..entities.query import FinanceQuery


class BusinessRulesService:
    """Domain service for applying business rules to finance queries."""
    
    def __init__(self, config_loader: ConfigLoader = None):
        self.config_loader = config_loader or ConfigLoader()
        self.rules = self._load_business_rules()
    
    def _load_business_rules(self) -> Dict:
        """Load business rules from configuration."""
        return self.config_loader.load_business_rules()
    
    def apply_rules(self, query: FinanceQuery) -> FinanceQuery:
        """Apply business rules to a finance query."""
        result = {
            "original_query": query.raw_query,
            "transformed_query": query.raw_query,
            "filters_to_apply": [],
            "additional_context": [],
            "excluded_entities": []
        }
        
        # Apply interpretation rules
        for rule in self.rules["query_interpretation"]:
            if re.search(rule["pattern"], query.raw_query):
                result["transformed_query"] = rule["transformation"]
                
                # Add specific exclusions
                if "exclude_companies" in rule:
                    result["excluded_entities"].extend(rule["exclude_companies"])
                if "exclude_categories" in rule:
                    result["excluded_entities"].extend(rule["exclude_categories"])
                if "exclude_types" in rule:
                    result["excluded_entities"].extend(rule["exclude_types"])
                
                result["additional_context"].append(rule["description"])
                break
        
        # Apply auto filters
        for rule in self.rules["auto_filters"]:
            if rule["condition"].lower() in query.raw_query.lower():
                result["filters_to_apply"].append(rule["filters"])
        
        # Apply context rules
        for rule in self.rules["context_rules"]:
            if re.search(rule["trigger"], query.raw_query):
                result["additional_context"].append(rule["additional_context"])
        
        # Update query with processed information
        query.processed_query = result["transformed_query"]
        query.business_context = result
        query.sql_filters = self._generate_sql_filters(result)
        
        return query
    
    def _generate_sql_filters(self, business_rules_result: Dict) -> str:
        """Generate SQL filters based on applied business rules."""
        filters = []
        
        # Process entity exclusions
        if business_rules_result["excluded_entities"]:
            excluded = "', '".join(business_rules_result["excluded_entities"])
            filters.append(f"AND nombre_empresa NOT IN ('{excluded}')")
        
        # Process automatic filters
        for filter_rule in business_rules_result["filters_to_apply"]:
            if "exclude_companies" in filter_rule:
                excluded = "', '".join(filter_rule["exclude_companies"])
                filters.append(f"AND nombre_empresa NOT IN ('{excluded}')")
            
            if "exclude_status" in filter_rule:
                excluded = "', '".join(filter_rule["exclude_status"])
                filters.append(f"AND estado NOT IN ('{excluded}')")
            
            if "min_amount" in filter_rule:
                filters.append(f"AND valor > {filter_rule['min_amount']}")
        
        return " ".join(filters)