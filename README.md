# LLM Microservice Demo

A production-style microservice that demonstrates how to integrate Large Language Models (LLMs) into a REST API service. This demo showcases best practices for building scalable, testable, and maintainable LLM-powered applications.

## Features

- **FastAPI REST API** with automatic OpenAPI documentation
- **LLM Integration** with support for OpenAI and HuggingFace (placeholder)
- **SQLite Database** with SQLAlchemy ORM for data persistence
- **Comprehensive Testing** with pytest and mocking
- **Docker Support** for containerized deployment
- **CI/CD Pipeline** with GitHub Actions
- **Code Quality** with flake8 linting and black formatting

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   FastAPI App   │───▶│   LLM Client    │───▶│   OpenAI API    │
│   (main.py)     │    │ (llm_client.py) │    │   HuggingFace   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │
         ▼
┌─────────────────┐
│   SQLite DB     │
│   (db.py)       │
└─────────────────┘
```

## Quick Start

### Prerequisites

- Python 3.11+
- pip or poetry
- Docker (optional)
- OpenAI API key (for OpenAI client)

### Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd llm-microservice-demo
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set environment variables**
   ```bash
   export OPENAI_API_KEY="your-openai-api-key"  # Optional
   export LLM_CLIENT="openai"  # or "huggingface"
   ```

5. **Run the application**
   ```bash
   uvicorn main:app --reload
   ```

6. **Access the API**
   - API: http://localhost:8000
   - Interactive docs: http://localhost:8000/docs
   - Health check: http://localhost:8000/health

### Testing

Run the test suite:
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_main.py -v
```

### Code Quality

```bash
# Format code
black .

# Lint code
flake8 .

# Check formatting
black --check .
```

## API Endpoints

### POST /process
Process text using an LLM and store the result.

**Request:**
```json
{
  "text": "Your text to process"
}
```

**Response:**
```json
{
  "id": 1,
  "input_text": "Your text to process",
  "output_text": "Processed result from LLM",
  "created_at": "2024-01-01T12:00:00"
}
```

### GET /documents
Retrieve processed documents with pagination.

**Query Parameters:**
- `skip` (int): Number of documents to skip (default: 0)
- `limit` (int): Maximum number of documents to return (default: 10)

**Response:**
```json
{
  "documents": [...],
  "total": 100,
  "skip": 0,
  "limit": 10
}
```

### GET /health
Health check endpoint for monitoring.

**Response:**
```json
{
  "status": "healthy",
  "service": "llm-microservice-demo"
}
```

## Docker Deployment

### Build and Run

```bash
# Build the image
docker build -t llm-microservice-demo .

# Run the container
docker run -p 8000:8000 \
  -e OPENAI_API_KEY="your-api-key" \
  -e LLM_CLIENT="openai" \
  llm-microservice-demo
```

### Docker Compose

```bash
# Start the service
docker-compose up -d

# View logs
docker-compose logs -f

# Stop the service
docker-compose down
```

## Configuration

### Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `OPENAI_API_KEY` | OpenAI API key | - | Yes (for OpenAI client) |
| `LLM_CLIENT` | LLM client to use (`openai` or `huggingface`) | `openai` | No |

### Database

The application uses SQLite by default with the following schema:

```sql
CREATE TABLE documents (
    id INTEGER PRIMARY KEY,
    input_text TEXT NOT NULL,
    output_text TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

## Testing Examples

### Using curl

```bash
# Process text
curl -X POST "http://localhost:8000/process" \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello, world!"}'

# Get documents
curl "http://localhost:8000/documents?skip=0&limit=5"

# Health check
curl "http://localhost:8000/health"
```

### Using Python requests

```python
import requests

# Process text
response = requests.post(
    "http://localhost:8000/process",
    json={"text": "Hello, world!"}
)
print(response.json())

# Get documents
response = requests.get("http://localhost:8000/documents")
print(response.json())
```

## Development

### Project Structure

```
llm-microservice-demo/
├── main.py                 # FastAPI application
├── db.py                   # Database models and setup
├── llm_client.py          # LLM client abstraction
├── requirements.txt       # Python dependencies
├── Dockerfile             # Docker configuration
├── docker-compose.yml     # Docker Compose configuration
├── tests/                 # Test suite
│   ├── __init__.py
│   ├── conftest.py       # Pytest configuration
│   ├── test_main.py      # API tests
│   └── test_llm_client.py # LLM client tests
├── .github/
│   └── workflows/
│       └── test.yml      # CI/CD pipeline
└── README.md             # This file
```

### Adding New LLM Providers

1. Create a new client class inheriting from `LLMClient`
2. Implement the `process_text` method
3. Update the `get_llm_client` factory function
4. Add tests for the new client

Example:
```python
class NewLLMClient(LLMClient):
    async def process_text(self, text: str) -> str:
        # Implementation here
        return processed_text
```

## CI/CD Pipeline

The project includes a GitHub Actions workflow that:

- Runs on Python 3.11
- Installs dependencies
- Performs linting with flake8
- Checks code formatting with black
- Runs unit tests with pytest
- Builds and tests Docker image
- Generates coverage reports

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Troubleshooting

### Common Issues

1. **OpenAI API Key not set**
   - Ensure `OPENAI_API_KEY` environment variable is set
   - Or use the HuggingFace client: `export LLM_CLIENT=huggingface`

2. **Database errors**
   - Check file permissions for SQLite database
   - Ensure the application has write access to the directory

3. **Docker build fails**
   - Check Docker is running
   - Ensure Dockerfile syntax is correct
   - Check for network connectivity during build

4. **Tests fail**
   - Ensure all dependencies are installed
   - Check that test database can be created
   - Verify mock configurations

### Getting Help

- Check the logs: `docker-compose logs -f`
- Review the API documentation: http://localhost:8000/docs
- Run tests with verbose output: `pytest -v`
- Check code formatting: `black --check .`
