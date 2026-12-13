param([string]$Base = "http://localhost:8080")
$results = @()
function Check($id, $name, $block) {
    try {
        $msg = & $block
        $script:results += [PSCustomObject]@{ ID=$id; Test=$name; Status="PASS"; Detail=$msg }
    } catch {
        $script:results += [PSCustomObject]@{ ID=$id; Test=$name; Status="FAIL"; Detail=$_.Exception.Message }
    }
}

Check "TC-01" "Health & Security Headers" {
    $r = Invoke-WebRequest "$Base/api/health" -UseBasicParsing
    $j = $r.Content | ConvertFrom-Json
    if ($j.web_dev_mode -ne "disabled") { throw "web_dev_mode not disabled" }
    if ($r.Headers["X-Frame-Options"] -ne "DENY") { throw "Missing X-Frame-Options" }
    "Objects=$($j.objects), DB=$($j.database), Vision=$($j.vision_engine)"
}
Check "TC-02" "Web Dev UI Removed" {
    $h = (Invoke-WebRequest "$Base/index.html" -UseBasicParsing).Content
    if ($h -match 'id="devModeBtn"|id="openModalBtn"') { throw "Dev/Add button still in index.html" }
    "Zero Dev/Add buttons in index.html"
}
Check "TC-03" "Alias Search (V8)" {
    $r = Invoke-RestMethod "$Base/api/search?q=V8"
    if (-not $r.results) { throw "No match for V8" }
    "Matched $($r.results[0].object_name)"
}
Check "TC-04" "Empty Search Validation (400)" {
    try { Invoke-WebRequest "$Base/api/search?q=%20%20" -UseBasicParsing | Out-Null; throw "Expected 400" }
    catch { if ($_.Exception.Response.StatusCode.value__ -ne 400) { throw "Got non-400" }; "Rejected with HTTP 400" }
}
Check "TC-05" "Material Filter (Copper)" {
    $r = Invoke-RestMethod "$Base/api/material?m=Copper"
    "Found $($r.results.Count) objects"
}
Check "TC-06" "Dev Verify Blocked (403)" {
    try { Invoke-WebRequest "$Base/api/dev/verify" -Method POST -Body '{"key":"BATMAN2026"}' -ContentType "application/json" -UseBasicParsing | Out-Null; throw "Expected 403" }
    catch { if ($_.Exception.Response.StatusCode.value__ -ne 403) { throw "Not 403" }; "Blocked with HTTP 403" }
}
Check "TC-07" "Public Delete Blocked (403)" {
    try { Invoke-WebRequest "$Base/api/delete/1" -Method DELETE -UseBasicParsing | Out-Null; throw "Expected 403" }
    catch { if ($_.Exception.Response.StatusCode.value__ -ne 403) { throw "Not 403" }; "Blocked with HTTP 403" }
}
Check "TC-08" "Feedback XSS Guard (400)" {
    try { Invoke-WebRequest "$Base/api/feedback" -Method POST -Body '{"user_name":"Test","message":"<script>alert(1)</script>"}' -ContentType "application/json" -UseBasicParsing | Out-Null; throw "Expected 400" }
    catch { if ($_.Exception.Response.StatusCode.value__ -ne 400) { throw "Not 400" }; "Script payload rejected (HTTP 400)" }
}

$results | Format-Table -AutoSize
