# PowerShell input

Set the native pipe encoding when passing the Markdown brief to the script. `$Brief` holds the
brief and `$ContextScript` is the path to the bundled script. Use the project's configured
Python invocation when it has one.

```powershell
$PreviousEncoding = $OutputEncoding
try {
    $OutputEncoding = [System.Text.UTF8Encoding]::new($False)
    $Brief | python $ContextScript save
} finally {
    $OutputEncoding = $PreviousEncoding
}
```
