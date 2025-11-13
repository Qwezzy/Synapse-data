"""
Manual test script for testing against actual Azure Synapse workspace.

Prerequisites:
1. Set environment variables:
   - SYNAPSE_WORKSPACE_NAME
   - AZURE_SUBSCRIPTION_ID
   - SYNAPSE_RESOURCE_GROUP
2. Ensure you're authenticated with Azure (az login)
3. Have a valid pipeline in your Synapse workspace

Usage:
    python tests/manual_test.py --pipeline <pipeline-name>
    python tests/manual_test.py --pipeline <pipeline-name> --params '{"key": "value"}'
    python tests/manual_test.py --pipeline <pipeline-name> --params-file tests/test_params.json
"""

import argparse
import json
import sys
from unittest.mock import Mock
import azure.functions as func

# Add parent directory to path
sys.path.insert(0, '.')

from TriggerPipelineFunction import main


def create_test_request(pipeline_name, parameters=None):
    """Create a mock HTTP request for testing."""
    req = Mock(spec=func.HttpRequest)
    req.method = 'POST'
    
    body = {'pipelineName': pipeline_name}
    if parameters:
        body['parameters'] = parameters
    
    req.get_json.return_value = body
    return req


def main_test():
    """Run manual test against actual Azure workspace."""
    parser = argparse.ArgumentParser(description='Test Azure Function against real Synapse workspace')
    parser.add_argument('--pipeline', required=True, help='Pipeline name to trigger')
    parser.add_argument('--params', help='JSON string of parameters (optional)')
    parser.add_argument('--params-file', help='Path to JSON file with parameters (optional)')
    
    args = parser.parse_args()
    
    # Parse parameters if provided
    parameters = None
    if args.params_file:
        try:
            with open(args.params_file, 'r') as f:
                parameters = json.load(f)
        except FileNotFoundError:
            print(f"Error: File not found: {args.params_file}")
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in file: {e}")
            sys.exit(1)
    elif args.params:
        try:
            parameters = json.loads(args.params)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in parameters: {e}")
            sys.exit(1)
    
    print("=" * 60)
    print("Azure Synapse Pipeline Trigger - Manual Test")
    print("=" * 60)
    print(f"Pipeline: {args.pipeline}")
    if parameters:
        print(f"Parameters: {json.dumps(parameters, indent=2)}")
    else:
        print("Parameters: None")
    print("=" * 60)
    print()
    
    # Create test request
    req = create_test_request(args.pipeline, parameters)
    
    # Execute function
    print("Triggering pipeline...")
    response = main(req)
    
    # Display results
    print()
    print("=" * 60)
    print("Response")
    print("=" * 60)
    print(f"Status Code: {response.status_code}")
    print(f"Content-Type: {response.mimetype}")
    print()
    
    body = json.loads(response.get_body().decode('utf-8'))
    print("Body:")
    print(json.dumps(body, indent=2))
    print("=" * 60)
    
    # Exit with appropriate code
    if response.status_code == 200:
        print("\n✓ SUCCESS: Pipeline triggered successfully!")
        sys.exit(0)
    else:
        print(f"\n✗ ERROR: Request failed with status {response.status_code}")
        sys.exit(1)


if __name__ == '__main__':
    main_test()
