# Finance Agent

The Finance Agent handles financial queries and data analysis using natural language processing and BigQuery integration.

## Architecture

This agent follows **Clean Architecture** and **Domain-Driven Design** principles:

### Domain Layer (`domain/`)
- **Entities**: Core business objects (`FinanceQuery`, `QueryResult`)
- **Services**: Business logic (`BusinessRulesService`, `IntentAnalysisService`)
- **Repositories**: Data access interfaces

### Application Layer (`application/`)
- **Orchestrators**: Coordinate business workflows
- **Commands/Queries**: CQRS pattern implementation

### Infrastructure Layer (`infrastructure/`)
- **Repositories**: Concrete implementations (BigQuery)
- **Services**: External service adapters
- **Graph**: LangGraph workflow implementation

### Interface Layer (`interfaces/`)
- **Schemas**: API contracts and DTOs

## Usage

### Basic Query
```python
from src.agents.finance import FinanceAgent
from src.api.dependencies.finance_factory import FinanceAgentFactory

# Create agent
agent = FinanceAgentFactory.create_agent()

# Process query
async for chunk in agent.process({"query": "¿Cuáles son las ventas del mes?"}):
    print(chunk)
```

### API Endpoint
```bash
curl -X POST "http://localhost:8000/finance/query" \
     -H "Content-Type: application/json" \
     -d '{"query": "¿Cuáles son las ventas del mes?"}'
```

## Features

- **Natural Language to SQL**: Converts questions to BigQuery SQL
- **Multi-table Support**: Handles complex joins across multiple tables
- **Business Rules**: Applies domain-specific business logic
- **Streaming Responses**: Real-time response streaming
- **Intent Analysis**: Determines relevant tables and fields
- **Error Handling**: User-friendly error messages

## Configuration

The agent uses configuration files in `src/config/`:
- `business_rules.json`: Business logic rules
- `sql_templates.json`: SQL generation templates

Table schemas are loaded from `src/utils/`:
- `Vis_Ventas..json`: Sales data schema
- `vis_CarteraClientes.json`: Customer portfolio schema
- `IngresosClientes.json`: Customer payments schema
- `table_relationships.json`: Table relationship definitions

## Testing

```bash
# Run finance agent tests
pytest tests/agents/finance/

# Run integration tests
pytest tests/integration/finance/
```

## Extension Points

To extend the Finance Agent:

1. **Add new entities** in `domain/entities/`
2. **Add business rules** in `domain/services/`
3. **Add new data sources** by implementing repository interfaces
4. **Add new workflows** in `application/orchestrators/`

## Dependencies

- **LangChain**: LLM integration
- **LangGraph**: Workflow orchestration
- **BigQuery**: Data warehouse
- **FastAPI**: Web framework
- **Pydantic**: Data validation