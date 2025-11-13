@echo off
REM Test script for Azure Synapse Pipeline Trigger

REM Set your Azure configuration
set SYNAPSE_WORKSPACE_NAME=my-excel-test-workspace-123
set AZURE_SUBSCRIPTION_ID=35bacc1c-7b55-4a29-9ae0-13a0b63f9538
set SYNAPSE_RESOURCE_GROUP=Excel-Test-RG

REM Run the test
python tests/manual_test.py --pipeline RunFromExcel_Test
