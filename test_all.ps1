param([string]$Base = "http://127.0.0.1:5000")
$res = @()
function T($id, $name, $fn) {
    try { $d = & $fn; $script:res += [PSCustomObject]@{ ID=$id; Test=$name; Status="PASS"; Detail=$d } }
    catch { $script:res += [PSCustomObject]@{ ID=$id; Test=$name; Status="FAIL"; Detail=$_.Exception.Message } }
}
T "TC-01" "Pure-Python Health & Headers" {
    $r = Invoke-WebRequest "$Base/api/health" -UseBasicParsing
    $j = $r.Content | ConvertFrom-Json
    if ($j.backend -ne "python-flask-only" -or $j.web_dev_mode -ne "disabled") { throw "Unexpected health payload" }
    if ($r.Headers["X-Frame-Options"] -ne "DENY") { throw "Missing X-Frame-Options" }
    "Objects=$($j.objects), Vision=$($j.vision_engine)"
}
T "TC-02" "Zero Dev/App UI in index.html" {
    $h = (Invoke-WebRequest "$Base/" -UseBasicParsing).Content
    if ($h -match 'devModeBtn|install_app\.js|manifest\.json') { throw "Old Dev/PWA markup still present" }
    "Website-only clean HTML verified"
}
T "TC-03" "Alias Search (V8)" {
    $r = Invoke-RestMethod "$Base/api/search?q=V8"
    if (-not $r.results) { throw "No V8 match" }
    "Matched $($r.results[0].object_name)"
}
T "TC-04" "Empty Search Validation (400)" {
    try { Invoke-WebRequest "$Base/api/search?q=%20%20" -UseBasicParsing | Out-Null; throw "Expected 400" }
    catch { if ($_.Exception.Response.StatusCode.value__ -ne 400) { throw "Wrong code" }; "Rejected with HTTP 400" }
}
T "TC-05" "Material Filter (Copper)" {
    $r = Invoke-RestMethod "$Base/api/material?m=Copper"
    "Matched $($r.results.Count) objects"
}
T "TC-06" "Photo Vision Identify" {
    $imgPath = Get-ChildItem "frontend\assets\images\*.jpg" | Select-Object -First 1
    $b64 = [Convert]::ToBase64String([IO.File]::ReadAllBytes($imgPath.FullName))
    $body = @{ image_data = "data:image/jpeg;base64,$b64" } | ConvertTo-Json
    $r = Invoke-RestMethod "$Base/api/identify" -Method POST -Body $body -ContentType "application/json"
    "$($r.engine) -> Top: $($r.predictions[0].object_name) ($($r.predictions[0].confidence)%)"
}
T "TC-07" "Public Delete Blocked (403)" {
    try { Invoke-WebRequest "$Base/api/delete/1" -Method DELETE -UseBasicParsing | Out-Null; throw "Expected 403" }
    catch { if ($_.Exception.Response.StatusCode.value__ -ne 403) { throw "Not 403" }; "Blocked with HTTP 403" }
}
T "TC-08" "Feedback XSS Guard (400)" {
    try { Invoke-WebRequest "$Base/api/feedback" -Method POST -Body '{"user_name":"Bot","message":"<script>alert(1)</script>"}' -ContentType "application/json" -UseBasicParsing | Out-Null; throw "Expected 400" }
    catch { if ($_.Exception.Response.StatusCode.value__ -ne 400) { throw "Not 400" }; "XSS rejected with HTTP 400" }
}
$res | Format-Table -AutoSize
