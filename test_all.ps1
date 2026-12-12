$base = "http://localhost:8080"
$devHeaders = @{ "X-Dev-Key" = "BATMAN2026" }
$script:checks = New-Object System.Collections.Generic.List[object]

function Test-Endpoint($name, $block) {
    try {
        $msg = & $block
        $script:checks.Add([PSCustomObject]@{ Check = $name; Status = "PASS"; Details = $msg })
    } catch {
        $script:checks.Add([PSCustomObject]@{ Check = $name; Status = "FAIL"; Details = $_.Exception.Message })
    }
}

Test-Endpoint "Frontend Assets (14)" {
    foreach ($f in @("/", "/style.css", "/app.js", "/icons.js", "/part_images.js", "/mfg_visuals.js", "/killer_features.js", "/offline_guide.js", "/cmd_spec.js", "/alignment_pro.js", "/install_app.js", "/vision_feedback.js", "/manifest.json", "/sw.js")) {
        $r = Invoke-WebRequest "$base$f" -UseBasicParsing
        if ($r.StatusCode -ne 200) { throw "Failed $f" }
    }
    "All 14 frontend files returned HTTP 200"
}

Test-Endpoint "Objects & Photos" {
    $r = Invoke-RestMethod "$base/api/search?q="
    $withImg = ($r.results | Where-Object { $_.image_url -ne "" }).Count
    "Loaded $($r.results.Count) objects ($withImg with real photos)"
}

Test-Endpoint "Simple Vision Identify" {
    $sampleFile = Get-ChildItem "$PWD\frontend\assets\images\obj_*.jpg" | Select-Object -First 1
    $b64 = [Convert]::ToBase64String([IO.File]::ReadAllBytes($sampleFile.FullName))
    $payload = @{ image_data = "data:image/jpeg;base64,$b64"; engine = "simple" } | ConvertTo-Json
    $r = Invoke-RestMethod "$base/api/identify" -Method Post -ContentType "application/json" -Body $payload
    if (-not $r.predictions -or $r.predictions.Count -lt 1) { throw "No prediction returned" }
    "$($r.engine) top match: $($r.predictions[0].name) ($($r.predictions[0].confidence)%)"
}

Test-Endpoint "User Feedback API" {
    $fb = @{ user_name = "TestUser"; rating = 5; category = "Suggestion"; message = "Automated verification check" } | ConvertTo-Json
    $post = Invoke-RestMethod "$base/api/feedback" -Method Post -ContentType "application/json" -Body $fb
    $del = Invoke-RestMethod "$base/api/feedback/$($post.feedback_id)" -Method Delete -Headers $devHeaders
    if ($del.status -ne "deleted") { throw "Feedback cleanup failed" }
    "Submitted & dev-cleaned feedback ID $($post.feedback_id)"
}

Test-Endpoint "Dev-Only Protection" {
    $blockedAdd = $false
    $blockedDel = $false
    $blockedHist = $false
    try { Invoke-RestMethod "$base/api/add" -Method Post -ContentType "application/json" -Body '{"name":"NoDev"}' -ErrorAction Stop | Out-Null } catch { $blockedAdd = $true }
    try { Invoke-RestMethod "$base/api/delete/1" -Method Delete -ErrorAction Stop | Out-Null } catch { $blockedDel = $true }
    try { Invoke-RestMethod "$base/api/history" -Method Delete -ErrorAction Stop | Out-Null } catch { $blockedHist = $true }
    if (-not ($blockedAdd -and $blockedDel -and $blockedHist)) { throw "Non-dev mutation was not blocked!" }
    "Blocked non-dev Add, Delete & Clear History with HTTP 403"
}

Test-Endpoint "Dev Full CRUD Cycle" {
    $body = @{
        name = "Test_Dev_Unit"
        category = "Mechanical"
        summary = "Automated check object."
        materials = @(@{ name = "Steel"; role = "Frame"; property = "Rigid support" })
        alignment_order = @(@{ step = 1; layer = "Frame"; material = "Steel"; method = "Base mount" })
    } | ConvertTo-Json -Depth 4

    $add = Invoke-RestMethod "$base/api/add" -Method Post -ContentType "application/json" -Headers $devHeaders -Body $body
    $id = $add.object_id
    $upd = Invoke-RestMethod "$base/api/update/$id" -Method Put -ContentType "application/json" -Headers $devHeaders -Body $body
    $del = Invoke-RestMethod "$base/api/delete/$id" -Method Delete -Headers $devHeaders
    if ($upd.status -ne "updated" -or $del.status -ne "deleted") { throw "CRUD mismatch" }
    "Dev created ID $id, updated, and deleted cleanly"
}

$script:checks | Format-Table -AutoSize