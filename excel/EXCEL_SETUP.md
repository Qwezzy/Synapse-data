# Excel Button Setup Guide

## Prerequisites

1. Deploy your Azure Function (see DEPLOYMENT.md)
2. Get your Function URL with the function key
3. Have Excel installed (Windows or Mac)

## Step-by-Step Setup

### 1. Enable Developer Tab in Excel

1. Open Excel
2. Go to **File > Options > Customize Ribbon**
3. Check the **Developer** checkbox on the right side
4. Click **OK**

### 2. Add VBA Code

1. Open your Excel workbook
2. Press **Alt + F11** to open the VBA Editor
3. In the VBA Editor, go to **Insert > Module**
4. Open the file `excel/TriggerPipeline.bas` in a text editor
5. Copy all the code and paste it into the module
6. **Important:** Update these lines at the top:
   ```vba
   Const FUNCTION_URL As String = "https://your-function-app-name.azurewebsites.net/api/TriggerPipelineFunction?code=YOUR_FUNCTION_KEY"
   Const PIPELINE_NAME As String = "RunFromExcel_Test"
   ```
   Replace with your actual Function URL and pipeline name

7. Press **Ctrl + S** to save
8. Close the VBA Editor

### 3. Create a Button

**Option A: Form Control Button (Recommended)**

1. In Excel, go to the **Developer** tab
2. Click **Insert** > **Button (Form Control)**
3. Draw the button on your worksheet
4. In the "Assign Macro" dialog, select **TriggerPipeline**
5. Click **OK**
6. Right-click the button and select **Edit Text**
7. Change the text to "Trigger Pipeline" or "Run Synapse Pipeline"

**Option B: ActiveX Button**

1. Go to **Developer** tab
2. Click **Insert** > **ActiveX Controls** > **Command Button**
3. Draw the button on your worksheet
4. Right-click the button and select **Properties**
5. Change the **Caption** to "Trigger Pipeline"
6. Double-click the button to open the code editor
7. Add this code:
   ```vba
   Private Sub CommandButton1_Click()
       TriggerPipeline
   End Sub
   ```
8. Close the VBA Editor

### 4. Test the Button

1. Make sure you're not in Design Mode (Developer tab > Design Mode should be OFF)
2. Click the button
3. You should see a message box showing:
   - Success message with Run ID, or
   - Error message if something went wrong

## Customization Options

### Option 1: Pass Parameters from Excel Cells

Modify the `GetPipelineParameters()` function in the VBA code:

```vba
Private Function GetPipelineParameters() As String
    Dim inputPath As String
    Dim outputPath As String
    
    ' Read from specific cells
    inputPath = Range("B2").Value  ' Change cell reference as needed
    outputPath = Range("B3").Value
    
    If inputPath <> "" Or outputPath <> "" Then
        GetPipelineParameters = "{"
        If inputPath <> "" Then
            GetPipelineParameters = GetPipelineParameters & """inputPath"": """ & inputPath & """"
        End If
        If outputPath <> "" Then
            If inputPath <> "" Then GetPipelineParameters = GetPipelineParameters & ", "
            GetPipelineParameters = GetPipelineParameters & """outputPath"": """ & outputPath & """"
        End If
        GetPipelineParameters = GetPipelineParameters & "}"
    End If
End Function
```

### Option 2: Track Pipeline Runs in Excel

Add this to the `HandleSuccess` function:

```vba
' Write run details to a tracking sheet
Worksheets("PipelineRuns").Range("A" & Rows.Count).End(xlUp).Offset(1, 0).Value = Now
Worksheets("PipelineRuns").Range("B" & Rows.Count).End(xlUp).Offset(1, 0).Value = runId
Worksheets("PipelineRuns").Range("C" & Rows.Count).End(xlUp).Offset(1, 0).Value = pipelineName
```

### Option 3: Multiple Pipelines

Create multiple buttons with different pipeline names:

```vba
Sub TriggerPipeline1()
    TriggerPipelineWithParameters "Pipeline1"
End Sub

Sub TriggerPipeline2()
    TriggerPipelineWithParameters "Pipeline2", "param1", "value1"
End Sub
```

## Troubleshooting

### "Run-time error '429': ActiveX component can't create object"

**Solution:** Enable Microsoft XML library
1. In VBA Editor, go to **Tools > References**
2. Check **Microsoft XML, v6.0** (or latest version)
3. Click **OK**

### "Pipeline trigger failed with status 401"

**Solution:** Check your Function URL
- Make sure the function key is included in the URL
- Verify the key hasn't expired
- Get a new function URL from Azure Portal

### "Pipeline trigger failed with status 400"

**Solution:** Check your request format
- Verify the pipeline name is correct
- Check that parameters are valid JSON
- Review the error message in the popup

### "Pipeline trigger failed with status 500"

**Solution:** Check Azure Function configuration
- Verify environment variables are set in Azure
- Check Azure Function logs in the portal
- Ensure the function app is running

### Button doesn't work

**Solution:**
- Make sure Design Mode is OFF (Developer tab)
- Check that the macro is assigned to the button
- Verify macros are enabled (File > Options > Trust Center > Macro Settings)

## Security Notes

1. **Function Key Security:**
   - The function key is embedded in the VBA code
   - Anyone with access to the workbook can see it
   - Consider using Azure AD authentication for production

2. **Macro Security:**
   - Users need to enable macros to use the button
   - Save the workbook as .xlsm (macro-enabled)
   - Consider signing the VBA code with a digital certificate

3. **Best Practices:**
   - Don't share the workbook with the function key publicly
   - Rotate function keys periodically
   - Use Azure AD authentication for sensitive environments
   - Monitor pipeline runs in Azure for unauthorized access

## Example Workbook Layout

```
┌─────────────────────────────────────────┐
│  A              B              C        │
├─────────────────────────────────────────┤
│1 Pipeline Parameters                    │
│2 Input Path:   /data/input.csv         │
│3 Output Path:  /data/output.csv        │
│4                                        │
│5 ┌──────────────────────┐              │
│6 │  Trigger Pipeline    │              │
│7 └──────────────────────┘              │
│8                                        │
│9 Last Run:     2024-01-15 10:30:00     │
│10 Run ID:      abc123-def456...        │
└─────────────────────────────────────────┘
```
