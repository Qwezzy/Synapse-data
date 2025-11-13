' Azure Synapse Pipeline Trigger VBA Module
' 
' Instructions:
' 1. Open Excel and press Alt+F11 to open VBA Editor
' 2. Insert > Module
' 3. Paste this code
' 4. Update FUNCTION_URL with your Azure Function URL
' 5. Create a button and assign TriggerPipeline macro to it

Option Explicit

' ===== CONFIGURATION =====
' Azure Function URL with function key
' IMPORTANT: Replace YOUR_FUNCTION_KEY with your actual key from Azure Portal
Const FUNCTION_URL As String = "https://pipelinetrigger-bpbzera6dufpahfq.southafricanorth-01.azurewebsites.net/api/triggerpipelinefunction?code=YOUR_FUNCTION_KEY"

' Replace with your pipeline name
Const PIPELINE_NAME As String = "A_Lai_Accounts"
' ========================


' Main function to trigger the pipeline
Sub TriggerPipeline()
    Dim http As Object
    Dim jsonBody As String
    Dim response As String
    Dim statusCode As Long
    
    ' Disable screen updating for better performance
    Application.ScreenUpdating = False
    Application.Cursor = xlWait
    
    On Error GoTo ErrorHandler
    
    ' Show status
    Application.StatusBar = "Triggering pipeline..."
    
    ' Create HTTP request object
    Set http = CreateObject("MSXML2.XMLHTTP")
    
    ' Build JSON body
    jsonBody = BuildJsonRequest()
    
    ' Send POST request
    http.Open "POST", FUNCTION_URL, False
    http.setRequestHeader "Content-Type", "application/json"
    http.send jsonBody
    
    ' Get response
    statusCode = http.Status
    response = http.responseText
    
    ' Handle response
    If statusCode = 200 Then
        HandleSuccess response
    Else
        HandleError response, statusCode
    End If
    
    ' Cleanup
    Set http = Nothing
    Application.StatusBar = False
    Application.Cursor = xlDefault
    Application.ScreenUpdating = True
    
    Exit Sub
    
ErrorHandler:
    Application.StatusBar = False
    Application.Cursor = xlDefault
    Application.ScreenUpdating = True
    MsgBox "Error triggering pipeline: " & Err.Description, vbCritical, "Error"
End Sub


' Build JSON request body
Private Function BuildJsonRequest() As String
    Dim json As String
    Dim params As String
    
    ' Get parameters from Excel (optional)
    params = GetPipelineParameters()
    
    ' Build JSON
    json = "{"
    json = json & """pipelineName"": """ & PIPELINE_NAME & """"
    
    If params <> "" Then
        json = json & ", ""parameters"": " & params
    End If
    
    json = json & "}"
    
    BuildJsonRequest = json
End Function


' Get pipeline parameters from Excel cells (customize as needed)
Private Function GetPipelineParameters() As String
    ' Example: Read parameters from specific cells
    ' Customize this function based on your needs
    
    ' Option 1: No parameters
    GetPipelineParameters = ""
    
    ' Option 2: Read from named cells
    ' Uncomment and modify as needed:
    '
    ' Dim inputPath As String
    ' Dim outputPath As String
    ' 
    ' On Error Resume Next
    ' inputPath = Range("InputPath").Value
    ' outputPath = Range("OutputPath").Value
    ' On Error GoTo 0
    ' 
    ' If inputPath <> "" Or outputPath <> "" Then
    '     GetPipelineParameters = "{"
    '     If inputPath <> "" Then
    '         GetPipelineParameters = GetPipelineParameters & """inputPath"": """ & inputPath & """"
    '     End If
    '     If outputPath <> "" Then
    '         If inputPath <> "" Then GetPipelineParameters = GetPipelineParameters & ", "
    '         GetPipelineParameters = GetPipelineParameters & """outputPath"": """ & outputPath & """"
    '     End If
    '     GetPipelineParameters = GetPipelineParameters & "}"
    ' End If
End Function


' Handle successful response
Private Sub HandleSuccess(response As String)
    Dim runId As String
    Dim pipelineName As String
    
    ' Parse response (simple string parsing)
    runId = ExtractJsonValue(response, "runId")
    pipelineName = ExtractJsonValue(response, "pipelineName")
    
    ' Show success message
    MsgBox "Pipeline triggered successfully!" & vbCrLf & vbCrLf & _
           "Pipeline: " & pipelineName & vbCrLf & _
           "Run ID: " & runId, _
           vbInformation, "Success"
    
    ' Optional: Write run ID to a cell for tracking
    ' Range("LastRunID").Value = runId
    ' Range("LastRunTime").Value = Now
End Sub


' Handle error response
Private Sub HandleError(response As String, statusCode As Long)
    Dim errorMsg As String
    Dim errorType As String
    
    ' Parse error response
    errorMsg = ExtractJsonValue(response, "error")
    errorType = ExtractJsonValue(response, "errorType")
    
    If errorMsg = "" Then
        errorMsg = "Unknown error occurred"
    End If
    
    ' Show error message
    MsgBox "Failed to trigger pipeline!" & vbCrLf & vbCrLf & _
           "Status Code: " & statusCode & vbCrLf & _
           "Error Type: " & errorType & vbCrLf & _
           "Error: " & errorMsg, _
           vbCritical, "Error"
End Sub


' Simple JSON value extractor (for basic JSON parsing)
Private Function ExtractJsonValue(json As String, key As String) As String
    Dim startPos As Long
    Dim endPos As Long
    Dim searchStr As String
    
    searchStr = """" & key & """: """
    startPos = InStr(json, searchStr)
    
    If startPos > 0 Then
        startPos = startPos + Len(searchStr)
        endPos = InStr(startPos, json, """")
        If endPos > startPos Then
            ExtractJsonValue = Mid(json, startPos, endPos - startPos)
        End If
    End If
End Function


' Alternative: Trigger pipeline with custom parameters
Sub TriggerPipelineWithParameters(pipelineName As String, ParamArray params() As Variant)
    ' Example usage:
    ' TriggerPipelineWithParameters "MyPipeline", "inputPath", "/data/input.csv", "outputPath", "/data/output.csv"
    
    Dim http As Object
    Dim jsonBody As String
    Dim response As String
    Dim statusCode As Long
    Dim i As Long
    Dim paramJson As String
    
    Application.ScreenUpdating = False
    Application.Cursor = xlWait
    
    On Error GoTo ErrorHandler
    
    ' Build parameters JSON
    If UBound(params) >= 0 Then
        paramJson = "{"
        For i = LBound(params) To UBound(params) Step 2
            If i > LBound(params) Then paramJson = paramJson & ", "
            paramJson = paramJson & """" & params(i) & """: """ & params(i + 1) & """"
        Next i
        paramJson = paramJson & "}"
    End If
    
    ' Build request body
    jsonBody = "{""pipelineName"": """ & pipelineName & """"
    If paramJson <> "" Then
        jsonBody = jsonBody & ", ""parameters"": " & paramJson
    End If
    jsonBody = jsonBody & "}"
    
    ' Send request
    Set http = CreateObject("MSXML2.XMLHTTP")
    http.Open "POST", FUNCTION_URL, False
    http.setRequestHeader "Content-Type", "application/json"
    http.send jsonBody
    
    statusCode = http.Status
    response = http.responseText
    
    If statusCode = 200 Then
        HandleSuccess response
    Else
        HandleError response, statusCode
    End If
    
    Set http = Nothing
    Application.Cursor = xlDefault
    Application.ScreenUpdating = True
    Exit Sub
    
ErrorHandler:
    Application.Cursor = xlDefault
    Application.ScreenUpdating = True
    MsgBox "Error: " & Err.Description, vbCritical, "Error"
End Sub
