# Design Document

## Overview

This design document outlines the improvements to the Azure Synapse Pipeline Trigger Function. The refactored solution will transform the current hardcoded implementation into a production-ready, configurable function that properly uses the Azure SDK, validates inputs, handles errors comprehensively, and supports dynamic pipeline triggering with parameters.

The design follows a modular approach with clear separation of concerns: configuration management, input validation, Azure client interaction, and response formatting.

## Architecture

### High-Level Architecture

```
HTTP Request (POST)
    ↓
Input Validation Layer
    ↓
Configuration Manager
    ↓
Azure Synapse Client
    ↓
Pipeline Execution
    ↓
Response Formatter
    ↓
HTTP Response (JSON)
```

### Component Interaction Flow

1. **Request Reception**: Azure Function receives HTTP POST request with JSON payload
2. **Input Validation**: Validates HTTP method, JSON structure, pipeline name format, and parameters
3. **Configuration Loading**: Retrieves Azure resource configuration from environment variables
4. **Client Initialization**: Creates ArtifactsClient with correct endpoint URL and credentials
5. **Pipeline Triggering**: Calls Synapse API to create pipeline run with optional parameters
6. **Response Generation**: Formats success or error response as JSON with appropriate status code
7. **Logging**: Records all significant events and errors throughout the flow

## Components and Interfaces

### 1. Configuration Manager

**Purpose**: Centralize environment variable loading and validation

**Interface**:
```python
class SynapseConfig:
    workspace_name: str
    subscription_id: str
    resource_group_name: str
    endpoint: str
    
    @staticmethod
    def from_environment() -> SynapseConfig:
        """Load configuration from environment variables"""
        
    def validate(self) -> None:
        """Validate all required fields are present"""
```

**Responsibilities**:
- Load `SYNAPSE_WORKSPACE_NAME`, `AZURE_SUBSCRIPTION_ID`, `SYNAPSE_RESOURCE_GROUP` from environment
- Construct Synapse endpoint URL: `https://{workspace_name}.dev.azuresynapse.net`
- Raise descriptive exceptions for missing configuration
- Provide immutable configuration object

**Environment Variables**:
- `SYNAPSE_WORKSPACE_NAME`: Name of the Synapse workspace
- `AZURE_SUBSCRIPTION_ID`: Azure subscription ID (already exists in local.settings.json)
- `SYNAPSE_RESOURCE_GROUP`: Resource group containing the Synapse workspace

### 2. Request Validator

**Purpose**: Validate and parse incoming HTTP requests

**Interface**:
```python
class PipelineRequest:
    pipeline_name: str
    parameters: dict | None
    
    @staticmethod
    def from_http_request(req: func.HttpRequest) -> PipelineRequest:
        """Parse and validate HTTP request"""
        
    @staticmethod
    def validate_pipeline_name(name: str) -> None:
        """Validate pipeline name format"""
```

**Responsibilities**:
- Verify HTTP method is POST
- Parse JSON request body
- Extract `pipelineName` field (required)
- Extract `parameters` field (optional, must be dict if present)
- Validate pipeline name: 1-260 characters, alphanumeric plus hyphens and underscores
- Raise validation exceptions with clear error messages

**Request Schema**:
```json
{
  "pipelineName": "string (required)",
  "parameters": {
    "key": "value"
  } // optional
}
```

### 3. Synapse Pipeline Client

**Purpose**: Interact with Azure Synapse Analytics API

**Interface**:
```python
class SynapsePipelineClient:
    def __init__(self, config: SynapseConfig):
        """Initialize with configuration"""
        
    def trigger_pipeline(self, pipeline_name: str, parameters: dict | None = None) -> str:
        """Trigger pipeline and return run ID"""
```

**Responsibilities**:
- Initialize `ArtifactsClient` with correct parameters (credential and endpoint only)
- Use `DefaultAzureCredential` for authentication
- Call `create_pipeline_run(pipeline_name, parameters=parameters)` with correct signature
- Extract and return run ID from response
- Propagate Azure SDK exceptions for error handling

**Azure SDK Usage**:
```python
from azure.synapse.artifacts import ArtifactsClient
from azure.identity import DefaultAzureCredential

credential = DefaultAzureCredential()
endpoint = f"https://{workspace_name}.dev.azuresynapse.net"
client = ArtifactsClient(credential=credential, endpoint=endpoint)

# Trigger without parameters
run = client.pipeline.create_pipeline_run(pipeline_name)

# Trigger with parameters
run = client.pipeline.create_pipeline_run(pipeline_name, parameters=params)

run_id = run.run_id
```

### 4. Response Formatter

**Purpose**: Create consistent JSON responses

**Interface**:
```python
class ResponseFormatter:
    @staticmethod
    def success(run_id: str, pipeline_name: str) -> func.HttpResponse:
        """Format success response"""
        
    @staticmethod
    def error(error_msg: str, error_type: str, status_code: int) -> func.HttpResponse:
        """Format error response"""
```

**Responsibilities**:
- Generate JSON responses with consistent structure
- Set appropriate HTTP status codes
- Set Content-Type header to application/json
- Ensure all responses are serializable

**Response Schemas**:

Success (200):
```json
{
  "status": "success",
  "runId": "uuid-string",
  "pipelineName": "pipeline-name"
}
```

Error (4xx/5xx):
```json
{
  "status": "error",
  "error": "Error message",
  "errorType": "ValidationError|AuthenticationError|AzureError|GeneralError"
}
```

### 5. Main Function Handler

**Purpose**: Orchestrate all components and handle the request lifecycle

**Responsibilities**:
- Initialize logging
- Load configuration (cached for warm starts)
- Validate incoming request
- Initialize Synapse client
- Trigger pipeline
- Format and return response
- Handle all exception types with appropriate error responses

## Data Models

### Configuration Model
```python
@dataclass
class SynapseConfig:
    workspace_name: str
    subscription_id: str
    resource_group_name: str
    
    @property
    def endpoint(self) -> str:
        return f"https://{self.workspace_name}.dev.azuresynapse.net"
```

### Request Model
```python
@dataclass
class PipelineRequest:
    pipeline_name: str
    parameters: dict | None = None
```

### Response Models
```python
@dataclass
class SuccessResponse:
    status: str = "success"
    run_id: str
    pipeline_name: str

@dataclass
class ErrorResponse:
    status: str = "error"
    error: str
    error_type: str
```

## Error Handling

### Error Categories and HTTP Status Codes

| Error Type | Exception | HTTP Status | Error Type String |
|------------|-----------|-------------|-------------------|
| Invalid HTTP Method | N/A | 405 | MethodNotAllowed |
| Missing/Invalid JSON | JSONDecodeError | 400 | InvalidRequest |
| Missing Pipeline Name | KeyError | 400 | ValidationError |
| Invalid Pipeline Name | ValueError | 400 | ValidationError |
| Invalid Parameters | TypeError | 400 | ValidationError |
| Missing Configuration | EnvironmentError | 500 | ConfigurationError |
| Authentication Failure | ClientAuthenticationError | 401 | AuthenticationError |
| Azure Service Error | HttpResponseError | 502 | AzureServiceError |
| Network/Connectivity | ServiceRequestError | 503 | ConnectivityError |
| Unknown Error | Exception | 500 | GeneralError |

### Error Handling Strategy

1. **Validation Errors (400)**: Caught early in request validation, return immediately with descriptive message
2. **Configuration Errors (500)**: Caught during initialization, indicate deployment/configuration issues
3. **Authentication Errors (401)**: Caught during credential acquisition, indicate identity/permission issues
4. **Azure Service Errors (502)**: Caught during API calls, indicate Synapse service issues
5. **Connectivity Errors (503)**: Caught during network operations, indicate transient issues
6. **General Errors (500)**: Catch-all for unexpected exceptions

### Exception Handling Flow

```python
try:
    # Validate request
    validate_method()
    request_data = parse_and_validate_request()
    
    # Load configuration
    config = load_configuration()
    
    # Initialize client and trigger
    client = initialize_client(config)
    run_id = trigger_pipeline(client, request_data)
    
    # Return success
    return success_response(run_id)
    
except ValidationError as e:
    return error_response(str(e), "ValidationError", 400)
except ClientAuthenticationError as e:
    return error_response(str(e), "AuthenticationError", 401)
except HttpResponseError as e:
    return error_response(str(e), "AzureServiceError", 502)
except ServiceRequestError as e:
    return error_response(str(e), "ConnectivityError", 503)
except EnvironmentError as e:
    return error_response(str(e), "ConfigurationError", 500)
except Exception as e:
    return error_response(str(e), "GeneralError", 500)
```

## Testing Strategy

### Unit Tests

**Configuration Manager Tests**:
- Test successful loading from environment variables
- Test missing environment variable handling
- Test endpoint URL construction
- Test configuration validation

**Request Validator Tests**:
- Test valid request parsing
- Test missing pipeline name handling
- Test invalid JSON handling
- Test pipeline name validation (length, characters)
- Test parameters validation (type checking)
- Test HTTP method validation

**Response Formatter Tests**:
- Test success response structure
- Test error response structure
- Test JSON serialization
- Test HTTP status codes
- Test Content-Type headers

**Synapse Client Tests** (with mocking):
- Test client initialization with correct parameters
- Test pipeline triggering without parameters
- Test pipeline triggering with parameters
- Test run ID extraction
- Test exception propagation

### Integration Tests

**End-to-End Request Tests** (with mocked Azure SDK):
- Test successful pipeline trigger flow
- Test request with parameters
- Test invalid request handling
- Test missing configuration handling
- Test Azure authentication errors
- Test Azure service errors

### Test Data

**Valid Request**:
```json
{
  "pipelineName": "RunFromExcel_Test",
  "parameters": {
    "inputPath": "/data/input.csv",
    "outputPath": "/data/output.csv"
  }
}
```

**Invalid Requests**:
- Missing pipelineName
- Invalid JSON syntax
- Pipeline name with special characters
- Parameters as non-dict type
- Empty pipeline name
- Pipeline name exceeding 260 characters

## Implementation Notes

### Module Structure

```
TriggerPipelineFunction/
├── __init__.py          # Main function handler
├── config.py            # Configuration management
├── validator.py         # Request validation
├── synapse_client.py    # Azure Synapse client wrapper
├── response.py          # Response formatting
├── exceptions.py        # Custom exception classes
└── function.json        # Function binding configuration
```

### Configuration Caching

To optimize performance for warm starts, configuration should be loaded once and cached at module level:

```python
_config_cache = None

def get_config() -> SynapseConfig:
    global _config_cache
    if _config_cache is None:
        _config_cache = SynapseConfig.from_environment()
    return _config_cache
```

### Logging Strategy

- **INFO**: Request received, configuration loaded, pipeline triggered successfully
- **WARNING**: Validation failures, expected errors
- **ERROR**: Azure service errors, authentication failures, unexpected exceptions
- **DEBUG**: Detailed request/response data (for development only)

### Security Considerations

1. **No Secrets in Code**: All sensitive data in environment variables
2. **Input Validation**: Prevent injection attacks through strict validation
3. **Credential Management**: Use DefaultAzureCredential for secure authentication
4. **Error Messages**: Don't expose internal details in error responses
5. **CORS**: Configure appropriately for production (currently set to "*" in local settings)

### Performance Considerations

1. **Configuration Caching**: Load environment variables once per cold start
2. **Client Reuse**: Consider caching ArtifactsClient for warm starts
3. **Minimal Dependencies**: Keep imports lightweight
4. **Async Consideration**: Current implementation is synchronous; consider async if handling high throughput

### Backward Compatibility

The new implementation changes the request format from accepting no parameters to requiring a JSON body with `pipelineName`. This is a breaking change. Migration strategy:

1. Deploy new version to a separate function endpoint
2. Update clients to use new request format
3. Deprecate old endpoint after migration period
4. Remove old implementation

Alternatively, support both formats temporarily:
- If request body is empty, use default pipeline from environment variable
- If request body contains pipelineName, use dynamic triggering

## Dependencies

Current dependencies remain unchanged:
- `azure-functions`: Azure Functions runtime
- `azure-identity`: Authentication with DefaultAzureCredential
- `azure-synapse-artifacts`: Synapse Analytics SDK

No additional dependencies required.

## Deployment Configuration

### Environment Variables (local.settings.json for local, App Settings for Azure)

```json
{
  "Values": {
    "AzureWebJobsStorage": "UseDevelopmentStorage=true",
    "FUNCTIONS_WORKER_RUNTIME": "python",
    "AZURE_FUNCTIONS_ENVIRONMENT": "Development",
    "FUNCTIONS_EXTENSION_VERSION": "~4",
    "AZURE_SUBSCRIPTION_ID": "35bacc1c-7b55-4a29-9ae0-13a0b63f9538",
    "SYNAPSE_WORKSPACE_NAME": "my-excel-test-workspace-123",
    "SYNAPSE_RESOURCE_GROUP": "Excel-Test-RG"
  }
}
```

### Function Configuration (function.json)

Update to only accept POST:
```json
{
  "bindings": [
    {
      "authLevel": "function",
      "type": "httpTrigger",
      "direction": "in",
      "name": "req",
      "methods": ["post"]
    },
    {
      "type": "http",
      "direction": "out",
      "name": "$return"
    }
  ]
}
```
