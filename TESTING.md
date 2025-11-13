# Testing Guide

## Unit and Integration Tests

Run all automated tests with mocked Azure SDK:

```bash
python -m unittest discover tests -v
```

Run specific test files:

```bash
# Configuration tests
python -m unittest tests.test_config -v

# Validator tests
python -m unittest tests.test_validator -v

# Response formatter tests
python -m unittest tests.test_response -v

# Synapse client tests
python -m unittest tests.test_synapse_client -v

# Integration tests
python -m unittest tests.test_integration -v
```

## Manual Testing Against Real Azure Workspace

### Prerequisites

1. **Set environment variables:**
   ```bash
   set SYNAPSE_WORKSPACE_NAME=your-workspace-name
   set AZURE_SUBSCRIPTION_ID=your-subscription-id
   set SYNAPSE_RESOURCE_GROUP=your-resource-group
   ```

2. **Authenticate with Azure:**
   ```bash
   az login
   ```

3. **Ensure you have a pipeline in your Synapse workspace**

### Run Manual Tests

**Test without parameters:**
```bash
python tests/manual_test.py --pipeline YourPipelineName
```

**Test with parameters:**

Windows CMD:
```bash
python tests/manual_test.py --pipeline YourPipelineName --params "{\"inputPath\": \"/data/input.csv\", \"outputPath\": \"/data/output.csv\"}"
```

Windows PowerShell:
```powershell
python tests/manual_test.py --pipeline YourPipelineName --params '{\"inputPath\": \"/data/input.csv\", \"outputPath\": \"/data/output.csv\"}'
```

**Option 3 - Use a JSON file (easiest on Windows):**
```bash
# Edit tests/test_params.json with your parameters, then run:
python tests/manual_test.py --pipeline YourPipelineName --params-file tests/test_params.json
```

### Example Output

Successful trigger:
```
============================================================
Azure Synapse Pipeline Trigger - Manual Test
============================================================
Pipeline: MyDataPipeline
Parameters: None
============================================================

Triggering pipeline...

============================================================
Response
============================================================
Status Code: 200
Content-Type: application/json

Body:
{
  "status": "success",
  "runId": "abc123-def456-ghi789",
  "pipelineName": "MyDataPipeline"
}
============================================================

✓ SUCCESS: Pipeline triggered successfully!
```

### Troubleshooting

**Authentication Error (401):**
- Run `az login` to authenticate
- Ensure your account has permissions to trigger pipelines

**Configuration Error (500):**
- Verify all environment variables are set correctly
- Check workspace name, subscription ID, and resource group

**Azure Service Error (502):**
- Verify the pipeline name exists in your workspace
- Check that the pipeline is published and not in draft mode

**Connectivity Error (503):**
- Check your internet connection
- Verify firewall settings allow Azure connections
