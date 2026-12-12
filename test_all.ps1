$base = "http://localhost:8080"
$script:checks = New-Object System.Collections.Generic.List[object]

function Test-Endpoint($name, $block) {
    try {
        $msg = & $block
        $script:checks.Add([PSCustomObject]@{ Check = $name; Status = "PASS"; Details = $msg })
    } catch {
        $script:checks.Add([PSCustomObject]@{ Check = $name; Status = "FAIL"; Details = $_.Exception.Message })
    }
}

Test-Endpoint "Frontend Assets" {
    foreach ($f in @("/", "/style.css", "/app.js", "/icons.js", "/part_images.js", "/mfg_visuals.js", "/killer_features.js", "/manifest.json", "/offline_guide.js", "/sw.js", "/cmd_spec.js", "/alignment_pro.js", "/install_app.js")) {
        $r = Invoke-WebRequest "$base$f" -UseBasicParsing
        if ($r.StatusCode -ne 200) { throw "Failed $f" }
    }
    "All 13 frontend files returned HTTP 200"
}

Test-Endpoint "Objects & Photos" {
    $r = Invoke-RestMethod "$base/api/search?q="
    $withImg = ($r.results | Where-Object { $_.image_url -ne "" }).Count
    "Loaded $($r.results.Count) objects ($withImg with real photos)"
}

Test-Endpoint "Alias Search (V8)" {
    $r = Invoke-RestMethod "$base/api/search?q=V8"
    if ($r.results[0].name -ne "V8 Engine") { throw "Expected V8 Engine" }
    "Matched V8 Engine ($($r.results[0].alignment_order.Count) layers)"
}

Test-Endpoint "Material Lookup (Copper)" {
    $r = Invoke-RestMethod "$base/api/material?m=Copper"
    if ($r.count -lt 1) { throw "No copper objects found" }
    "Found $($r.count) objects using Copper"
}

Test-Endpoint "Stats Endpoint" {
    $s = Invoke-RestMethod "$base/api/stats"
    "Objects: $($s.total_objects) | Parts: $($s.total_components) | Categories: $($s.categories.Count)"
}

Test-Endpoint "Search History" {
    $h = Invoke-RestMethod "$base/api/history"
    "Logged $($h.history.Count) search records"
}

Test-Endpoint "Full CRUD Cycle" {
    $body = @{
        name = "Test_Verify_Unit"
        category = "Mechanical"
        summary = "Automated check object."
        materials = @(@{ name = "Steel"; role = "Frame"; property = "Rigid support" })
        alignment_order = @(@{ step = 1; layer = "Frame"; material = "Steel"; method = "Base mount" })
    } | ConvertTo-Json -Depth 4

    $add = Invoke-RestMethod "$base/api/add" -Method Post -ContentType "application/json" -Body $body
    $id = $add.object_id
    if (-not $id) { throw "Add failed" }
    $upd = Invoke-RestMethod "$base/api/update/$id" -Method Put -ContentType "application/json" -Body $body
    if ($upd.status -ne "updated") { throw "Update failed" }
    $del = Invoke-RestMethod "$base/api/delete/$id" -Method Delete
    if ($del.status -ne "deleted") { throw "Delete failed" }
    "Created ID $id, updated, and deleted cleanly"
}

$script:checks | Format-Table -AutoSize