# Builds mods/oneblock-point-blank.jar from settings.json, arsenal.json,
# the installed Point Blank jar and every content pack in the pointblank folder.
# Works with the PowerShell that ships with Windows (5.1) and with PowerShell 7.
param([string]$Instance = (Split-Path -Parent $PSScriptRoot), [string]$Version = '1.0.0')
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$utf8 = New-Object System.Text.UTF8Encoding($false)
$jarName = 'oneblock-point-blank.jar'
$out = @{}                      # path inside jar -> text
$report = New-Object System.Collections.ArrayList
function Say([string]$m) { [void]$report.Add($m); Write-Host $m }
function ReadJson([string]$p) { [System.IO.File]::ReadAllText($p, $utf8) | ConvertFrom-Json }
function Keys($o) { if ($null -eq $o) { return @() }; return @($o.PSObject.Properties | ForEach-Object { $_.Name }) }
function PutJson([string]$path, $obj) { $script:out[$path] = ($obj | ConvertTo-Json -Depth 30) }
function Prop($o, [string]$n) { $p = $o.PSObject.Properties[$n]; if ($p) { return $p.Value }; return $null }

$settings = ReadJson (Join-Path $PSScriptRoot 'settings.json')
$arsenal  = ReadJson (Join-Path $PSScriptRoot 'arsenal.json')
$ignore = @($arsenal.ignore)

# ---------- 1. Scan the Point Blank jar and content packs ----------
$found = @{}                    # id -> @{type; ammo; category; src}
$langIds = @{}                  # id -> src
$baseSeen = $false
function ScanText([string]$name, [string]$text, [string]$src) {
  if ($name -match '(^|/)lang/en_us\.json$') {
    foreach ($m in [regex]::Matches($text, '"(?:item|block)\.pointblank\.([a-z0-9_\-]+)"\s*:')) {
      if (-not $script:langIds.ContainsKey($m.Groups[1].Value)) { $script:langIds[$m.Groups[1].Value] = $src }
    }
    return
  }
  if ($text -notmatch '"type"' -or $text -notmatch '"name"') { return }
  try { $j = $text | ConvertFrom-Json } catch { Say "  ! $src : $name is not valid JSON, skipped"; return }
  $id = Prop $j 'name'; $type = Prop $j 'type'
  if ($id -isnot [string] -or $type -isnot [string]) { return }
  $id = $id.ToLowerInvariant()
  if ($id -notmatch '^[a-z0-9_\-\.]+$') { Say "  ! $src : bad item name '$id', skipped"; return }
  $ammo = @(@(Prop $j 'compatibleAmmo') | Where-Object { $_ -is [string] } | ForEach-Object { ($_ -replace '^pointblank:', '').ToLowerInvariant() } | Where-Object { $ignore -notcontains $_ })
  if ($script:found.ContainsKey($id) -and $script:found[$id].src -ne $src) { Say "  ! '$id' is in both $($script:found[$id].src) and $src" }
  $script:found[$id] = @{ type = $type.ToLowerInvariant(); ammo = $ammo; category = (Prop $j 'category'); src = $src }
}
function ScanZip([string]$file, [string]$src) {
  $z = [System.IO.Compression.ZipFile]::OpenRead($file)
  try {
    foreach ($e in $z.Entries) {
      $n = $e.FullName.Replace('\', '/')
      if ($n -notmatch '(^|/)(assets|data)/pointblank/(items|item|lang)/.*\.json$') { continue }
      $r = New-Object System.IO.StreamReader($e.Open(), $utf8)
      try { $t = $r.ReadToEnd() } finally { $r.Dispose() }
      ScanText $n $t $src
    }
  } finally { $z.Dispose() }
}
$modsDir = Join-Path $Instance 'mods'; $packDir = Join-Path $Instance 'pointblank'
$baseSrc = ''
if (Test-Path -LiteralPath $modsDir) {
  foreach ($f in @(Get-ChildItem -LiteralPath $modsDir -Filter 'pointblank*.jar')) {
    $baseSrc = $f.Name; Say "Scanning $($f.Name)"; ScanZip $f.FullName $f.Name
    if ($langIds.Count -gt 20) { $baseSeen = $true }
  }
}
if (-not $baseSrc) { Say 'Point Blank jar not found in mods: using the built-in v2.2.0 item list.' }
elseif (-not $baseSeen) { Say 'Could not read item names from the Point Blank jar: using the built-in v2.2.0 item list.' }
$baseIds = @($langIds.Keys)
$packs = 0
if (Test-Path -LiteralPath $packDir) {
  foreach ($f in @(Get-ChildItem -LiteralPath $packDir)) {
    if ($f.PSIsContainer) {
      if (-not (Test-Path -LiteralPath (Join-Path $f.FullName 'assets'))) { continue }
      $packs++; Say "Scanning pack folder $($f.Name)"
      foreach ($j in @(Get-ChildItem -LiteralPath $f.FullName -Recurse -Filter '*.json')) {
        $n = $j.FullName.Substring($f.FullName.Length).Replace('\', '/')
        if ($n -match '/(assets|data)/pointblank/(items|item|lang)/') { ScanText $n ([System.IO.File]::ReadAllText($j.FullName, $utf8)) $f.Name }
      }
    } elseif ($f.Extension -eq '.zip') {
      $packs++; Say "Scanning pack $($f.Name)"
      try { ScanZip $f.FullName $f.Name } catch { Say "  ! could not open $($f.Name): $($_.Exception.Message)" }
    }
  }
}

# ---------- 2. Sort items into guns, ammo, attachments, gear ----------
$guns = [ordered]@{}; $ammo = [ordered]@{}; $att = [ordered]@{}; $thr = @(); $partsC = @(); $partsR = @(); $partsP = @()
$missing = @()
function InBase([string]$id) { return ((-not $script:baseSeen) -or ($script:baseIds -contains $id) -or $script:found.ContainsKey($id)) }
foreach ($id in (Keys $arsenal.guns)) {
  if (InBase $id) { $v = @((Prop $arsenal.guns $id)); $guns[$id] = @{ tier = [int]$v[0]; ammo = [string]$v[1] } } else { $missing += $id }
}
foreach ($id in (Keys $arsenal.ammo)) { if (InBase $id) { $v = @((Prop $arsenal.ammo $id)); $ammo[$id] = @([int]$v[0], [int]$v[1]) } else { $missing += $id } }
foreach ($t in (Keys $arsenal.attachments)) { foreach ($id in @((Prop $arsenal.attachments $t))) { if (InBase $id) { $att[$id] = [int]$t } else { $missing += $id } } }
foreach ($id in @($arsenal.throwables))  { if (InBase $id) { $thr += $id } else { $missing += $id } }
foreach ($id in @($arsenal.partsCommon)) { if (InBase $id) { $partsC += $id } else { $missing += $id } }
foreach ($id in @($arsenal.partsRare))   { if (InBase $id) { $partsR += $id } else { $missing += $id } }
$listed = @($guns.Keys) + @($ammo.Keys) + @($att.Keys) + $thr + $partsC + $partsR + $ignore
$pt = [int]$settings.contentPackTier
foreach ($id in @($found.Keys | Sort-Object)) {
  if ($ignore -contains $id) { continue }
  $i = $found[$id]
  $useAmmo = ''; if (@($i.ammo).Count -gt 0) { $useAmmo = @($i.ammo)[0] }
  if ($i.type -eq 'gun') {
    if ($guns.Contains($id)) { if ($useAmmo) { $guns[$id].ammo = $useAmmo } }
    else { $guns[$id] = @{ tier = $pt; ammo = $useAmmo } }
  }
  elseif ($i.type -eq 'ammo') { if (-not $ammo.Contains($id)) { $ammo[$id] = @([int]$arsenal.defaultPackAmmo[0], [int]$arsenal.defaultPackAmmo[1]) } }
  elseif ($i.type -eq 'attachment') { if (-not $att.Contains($id)) { $att[$id] = $pt } }
  elseif ($i.type -like '*throw*' -or $i.type -like '*grenade*') { if ($thr -notcontains $id) { $thr += $id } }
  elseif ($i.type -eq 'misc') { if (($partsC + $partsR) -notcontains $id) { $partsP += $id } }
  elseif ($i.type -like '*melee*') { if (-not $guns.Contains($id)) { $guns[$id] = @{ tier = $pt; ammo = '' } } }
}
foreach ($id in @($guns.Keys)) {
  $a = $guns[$id].ammo
  if ($a -and -not $ammo.Contains($a)) { $ammo[$a] = @([int]$arsenal.defaultPackAmmo[0], [int]$arsenal.defaultPackAmmo[1]) }
}
$known = @($guns.Keys) + @($ammo.Keys) + @($att.Keys) + $thr + $partsC + $partsR + $partsP + $ignore
$unsorted = @($langIds.Keys | Where-Object { $known -notcontains $_ } | Sort-Object)

# ---------- 3. Tags. Every entry is optional, so a removed pack cannot break a table ----------
function PutTag([string]$name, $ids) {
  $vals = @(@($ids) | Where-Object { $_ } | ForEach-Object { [ordered]@{ id = "pointblank:$_"; required = $false } })
  PutJson "data/obpb/tags/item/$name.json" ([ordered]@{ values = $vals })
}
function Count($lo, $hi) {
  $c = $lo; if ($hi -gt $lo) { $c = [ordered]@{ type = 'minecraft:uniform'; min = $lo; max = $hi } }
  return @([ordered]@{ function = 'minecraft:set_count'; count = $c; add = $false })
}
function Pool($entries) { return [ordered]@{ rolls = 1; entries = @($entries) } }
function PutTable([string]$name, $pools) { PutJson "data/obpb/loot_table/$name.json" ([ordered]@{ type = 'minecraft:chest'; pools = @($pools) }) }
function TagEntry([string]$tag, $lo, $hi, [bool]$expand) {
  $e = [ordered]@{ type = 'minecraft:tag'; name = "obpb:$tag"; expand = $expand }
  if ($hi -gt 1) { $e['functions'] = @(Count $lo $hi) }
  return $e
}
function RefEntry([string]$table, [int]$w) { return [ordered]@{ type = 'minecraft:loot_table'; value = "obpb:$table"; weight = $w } }
function VanillaEntry([string]$id, $lo, $hi, [int]$w) {
  if ($id -like 'pointblank:*') {
    $s = $id.Substring(11); PutTag "single/$s" @($s); $e = TagEntry "single/$s" $lo $hi $true
  } else {
    if ($id -notlike '*:*') { $id = "minecraft:$id" }
    $e = [ordered]@{ type = 'minecraft:item'; name = $id }
    if ($hi -gt 1) { $e['functions'] = @(Count $lo $hi) }
  }
  $e['weight'] = $w; return $e
}
foreach ($a in $ammo.Keys) { PutTag "ammo/$a" @($a); PutTable "ammo/$a" @(Pool (TagEntry "ammo/$a" $ammo[$a][0] $ammo[$a][1] $true)) }

# Kits: one gun from a tier + calibre group, always with that calibre
$kits = @{}
foreach ($id in $guns.Keys) {
  $a = $guns[$id].ammo; if (-not $a) { $a = 'none' }
  $k = "t$($guns[$id].tier)/$a"; if (-not $kits.ContainsKey($k)) { $kits[$k] = @() }; $kits[$k] += $id
}
foreach ($k in $kits.Keys) {
  $a = $k.Substring($k.IndexOf('/') + 1)
  PutTag "guns/$k" $kits[$k]
  $pools = @(Pool (TagEntry "guns/$k" 1 1 $true))
  if ($a -ne 'none') { $pools += Pool (RefEntry "ammo/$a" 1) }
  PutTable "kit/$k" $pools
}
$attTiers = @($att.Values | Sort-Object -Unique)
foreach ($t in $attTiers) { PutTag "attachments/t$t" @($att.Keys | Where-Object { $att[$_] -eq $t }) }
PutTag 'throwables' $thr; PutTag 'parts/common' $partsC; PutTag 'parts/rare' $partsR; PutTag 'parts/packs' $partsP
PutTable 'pool/throwables' @(Pool (TagEntry 'throwables' 1 4 $true))
PutTag 'all_guns' @($guns.Keys); PutTag 'all_ammo' @($ammo.Keys); PutTag 'all_attachments' @($att.Keys)
foreach ($k in 'guns', 'ammo', 'attachments') { PutTable "test/all_$k" @(Pool (TagEntry "all_$k" 1 1 $false)) }

# ---------- 4. Phase tables and generated functions ----------
function PutFn([string]$name, $lines) { $script:out["data/obpb/function/$name.mcfunction"] = ((@($lines) -join "`n") + "`n") }
$phaseFn = @('scoreboard players set #p obpb 1'); $upFn = @('scoreboard players operation @s obpb.phase = #p obpb')
$placeFn = @(); $payFn = @('scoreboard players operation #mod obpb = @s obpb', "scoreboard players set #every obpb $([int]$settings.survivalEvery)", 'scoreboard players operation #mod obpb %= #every obpb')
$barFn = @('scoreboard players operation #count obpb = @s obpb')
$n = 0; $phaseCount = @($settings.phases).Count
foreach ($p in @($settings.phases)) {
  $n++
  if ($n -gt 1) {
    $phaseFn += "execute if score @s obpb matches $([int]$p.breaks).. run scoreboard players set #p obpb $n"
    $upFn += "execute if score #p obpb matches $n run title @a[distance=..64] title {`"text`":`"Phase $n`",`"color`":`"$($p.color)`"}"
    $upFn += "execute if score #p obpb matches $n run title @a[distance=..64] subtitle {`"text`":`"$($p.name)`"}"
  }
  # guns
  $entries = @(); $maxTier = 1
  foreach ($t in (Keys $p.gunTiers)) {
    $tw = [int](Prop $p.gunTiers $t); if ([int]$t -gt $maxTier) { $maxTier = [int]$t }
    foreach ($k in @($kits.Keys | Where-Object { $_ -like "t$t/*" } | Sort-Object)) { $entries += RefEntry "kit/$k" (@($kits[$k]).Count * $tw) }
  }
  if ($entries.Count -eq 0) { throw "Phase $n has no guns: check gunTiers in settings.json" }
  PutTable "pool/guns_p$n" @(Pool $entries)
  # ammo: only calibres whose guns can already have dropped
  $use = @{}
  foreach ($id in $guns.Keys) { if ($guns[$id].ammo -and $guns[$id].tier -le $maxTier) { $use[$guns[$id].ammo] = 1 + [int]$use[$guns[$id].ammo] } }
  foreach ($x in (Keys $arsenal.extraAmmo)) { if ($ammo.Contains($x) -and [int](Prop $arsenal.extraAmmo $x) -le $maxTier) { $use[$x] = 1 + [int]$use[$x] } }
  PutTable "pool/ammo_p$n" @(Pool @($use.Keys | Sort-Object | ForEach-Object { RefEntry "ammo/$_" $use[$_] }))
  # attachments and parts
  $entries = @($attTiers | Where-Object { $_ -le $maxTier } | ForEach-Object { $e = TagEntry "attachments/t$_" 1 1 $true; $e['weight'] = 1; $e })
  PutTable "pool/attachments_p$n" @(Pool $entries)
  $entries = @(); $c = TagEntry 'parts/common' (1 + $n) (4 + 2 * $n) $true; $c['weight'] = 6; $entries += $c
  if ($n -ge 2) { $r = TagEntry 'parts/rare' 1 1 $true; $r['weight'] = 1; $entries += $r }
  if ($maxTier -ge $pt) { $r = TagEntry 'parts/packs' 1 4 $true; $r['weight'] = 1; $entries += $r }
  PutTable "pool/parts_p$n" @(Pool $entries)
  # survival: the newest list that has started
  $sk = @(Keys $settings.survival | ForEach-Object { [int]$_ } | Where-Object { $_ -le $n } | Sort-Object)[-1]
  $sv = Prop $settings.survival "$sk"
  PutTable "pool/survival_p$n" @(Pool @(Keys $sv | ForEach-Object { $v = @((Prop $sv $_)); VanillaEntry $_ ([int]$v[1]) ([int]$v[2]) ([int]$v[0]) }))
  # the phase table itself
  $w = $p.weights; $entries = @()
  foreach ($pair in @(@('gun', "guns_p$n"), @('ammo', "ammo_p$n"), @('attachment', "attachments_p$n"), @('throwable', 'throwables'), @('parts', "parts_p$n"), @('survival', "survival_p$n"))) {
    $x = [int](Prop $w $pair[0]); if ($x -gt 0) { $entries += RefEntry "pool/$($pair[1])" $x }
  }
  PutTable "phase/$n" @(Pool $entries)
  $payFn += "execute if score #mod obpb matches 1.. if score @s obpb.phase matches $n run loot spawn ~ ~1.1 ~ loot obpb:phase/$n"
  $payFn += "execute if score #mod obpb matches 0 if score @s obpb.phase matches $n run loot spawn ~ ~1.1 ~ loot obpb:pool/survival_p$n"
  $next = 'final phase'; if ($n -lt $phaseCount) { $next = "next phase at $([int]$settings.phases[$n].breaks)" }
  $barFn += "execute if score @s obpb.phase matches $n run title @a[distance=..10] actionbar [{`"text`":`"$($p.name)  `",`"color`":`"$($p.color)`"},{`"score`":{`"name`":`"#count`",`"objective`":`"obpb`"}},{`"text`":`" blocks, $next`",`"color`":`"gray`"}]"
  # block faces
  $placeFn += "execute if score @s obpb.phase matches $n run return run function obpb:block/place_$n"
  $sum = 0; $lines = @()
  foreach ($b in (Keys $p.blocks)) {
    $bw = [int](Prop $p.blocks $b); $lo = $sum + 1; $sum += $bw; $bid = $b; if ($bid -notlike '*:*') { $bid = "minecraft:$bid" }
    $lines += "execute if score #r obpb matches $lo..$sum run setblock ~ ~ ~ $bid"
  }
  PutFn "block/place_$n" (@("execute store result score #r obpb run random value 1..$sum") + $lines)
  PutFn "admin/set_phase_$n" @("# Jumps the nearest One Block to phase $n", "scoreboard players set @e[type=minecraft:marker,tag=obpb.block,distance=..10,limit=1,sort=nearest] obpb.phase $n", "scoreboard players set @e[type=minecraft:marker,tag=obpb.block,distance=..10,limit=1,sort=nearest] obpb $([int]$p.breaks)")
  PutFn "test/phase_$n" (@("# 20 sample rolls straight to your inventory") + @(1..20 | ForEach-Object { "loot give @s loot obpb:phase/$n" }))
}
$phaseFn += 'execute if score #p obpb > @s obpb.phase run function obpb:block/phase_up'
$upFn += 'playsound minecraft:ui.toast.challenge_complete master @a[distance=..64] ~ ~ ~ 1 1'
PutFn 'block/phase' $phaseFn; PutFn 'block/phase_up' $upFn; PutFn 'block/place' $placeFn; PutFn 'block/payout' ($payFn + @('function obpb:block/progress')); PutFn 'block/progress' $barFn
$ms = @()
foreach ($m in (Keys $settings.milestones)) {
  $o = Prop $settings.milestones $m; $pools = @(Keys $o | ForEach-Object { $q = [int](Prop $o $_); Pool (VanillaEntry $_ $q $q 1) })
  PutTable "milestone/$m" $pools
  $ms += "execute if score @s obpb matches $m run loot spawn ~ ~1.1 ~ loot obpb:milestone/$m"
}
PutFn 'block/milestones' $ms
foreach ($k in 'starter', 'rescue') { $o = Prop $settings $k; PutTable $k @(Keys $o | ForEach-Object { $q = [int](Prop $o $_); Pool (VanillaEntry $_ $q $q 1) }) }
$d = $settings.deathmatch
$size = [Math]::Max(64, [Math]::Min(96, [int]$d.arenaSize)); $final = [Math]::Max(1, [Math]::Min($size, [int]$d.finalSize))
$close = [Math]::Max(1, [int](60 * [double]$d.closeMinutes)); $total = [Math]::Max(1200, [int](1200 * [double]$d.minutes))
$grace = 20 * [int]$d.graceSeconds; $on = 0; if ($d.enabled) { $on = 1 }; $rep = 0; if ($d.repeat) { $rep = 1 }
PutFn 'dm/border_open' @('worldborder center 0 0', "worldborder set $size", 'worldborder damage buffer 0', 'worldborder damage amount 1', 'worldborder warning distance 4')
PutFn 'dm/border_close' @("worldborder set $final $($close)s")
$pads = @(ReadJson (Join-Path $PSScriptRoot 'arena-spawns.json') | ForEach-Object { , $_ } | Where-Object { [Math]::Max([Math]::Abs($_[0] + 0.5), [Math]::Abs($_[1] + 0.5)) + 1.5 -le $size / 2 })
$pn = 0; $padFn = @($pads | ForEach-Object { "execute if score #pad obpb matches $pn run tp @s $($_[0]).5 -60 $($_[1]).5 facing 0.5 -58 0.5"; $pn++ })
PutFn 'dm/pads' $padFn
PutFn 'dm/spread' @("scoreboard players set #pads obpb $($pads.Count)", "execute store result score #pad obpb run random value 0..$($pads.Count - 1)", 'execute as @e[type=minecraft:player,tag=obpb.dm,sort=random] in obpb:arena run function obpb:dm/pad')
PutTable 'deathmatch_kit' @(Pool (RefEntry 'pool/guns_p1' 1))
$dmSet = @("scoreboard players set #dm_total obpb $total", "scoreboard players set #dm_secs obpb $([int]($total / 20))", "scoreboard players set #dm_min obpb $([Math]::Max(1, [int]$d.minPlayers))",
  "scoreboard players set #dm_repeat obpb $rep", "scoreboard players set #dm_grace obpb $grace", "scoreboard players set #dm_size obpb $size", "scoreboard players set #dm_sudden obpb $($grace + 20 * ($close + [int]$d.suddenDeathSeconds))",
  "execute unless score #dm_on obpb matches 0..1 run scoreboard players set #dm_on obpb $on", 'execute unless score #dm obpb matches 0..3 run function obpb:dm/reset', 'execute if score #dm_left obpb > #dm_total obpb run scoreboard players operation #dm_left obpb = #dm_total obpb')
PutFn 'setup/settings' ($dmSet + @("scoreboard players set #item_cap obpb $([int]$settings.itemCap)", "scoreboard players set #rescue_cooldown obpb $(20 * [int]$settings.rescueCooldownSeconds)", "execute unless score #auto_pickup obpb matches 0..1 run scoreboard players set #auto_pickup obpb $([int]$settings.autoPickup)"))

# ---------- 5. Write the jar ----------
$tpl = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot 'template')).Path
foreach ($f in @(Get-ChildItem -LiteralPath $tpl -Recurse -File)) {
  $n2 = $f.FullName.Substring($tpl.Length).Replace('\', '/').TrimStart('/')
  if ($f.Extension -eq '.nbt') { $out[$n2] = [System.IO.File]::ReadAllBytes($f.FullName); continue }   # arena pieces
  $out[$n2] = [System.IO.File]::ReadAllText($f.FullName, $utf8).Replace("`r`n", "`n")
}
$out['fabric.mod.json'] = $out['fabric.mod.json'].Replace('"version": "1.0.0"', "`"version`": `"$Version`"")
if (-not (Test-Path -LiteralPath $modsDir)) { [void](New-Item -ItemType Directory -Path $modsDir) }
$jar = Join-Path $modsDir $jarName; $tmp = "$jar.tmp"
if (Test-Path -LiteralPath $tmp) { Remove-Item -LiteralPath $tmp }
$zip = [System.IO.Compression.ZipFile]::Open($tmp, [System.IO.Compression.ZipArchiveMode]::Create)
try {
  foreach ($k in @($out.Keys | Sort-Object)) {
    $s = $zip.CreateEntry($k).Open(); $b = $out[$k]; if ($b -is [string]) { $b = $utf8.GetBytes($b) }
    try { $s.Write($b, 0, $b.Length) } finally { $s.Dispose() }
  }
} finally { $zip.Dispose() }
try { Move-Item -LiteralPath $tmp -Destination $jar -Force } catch { throw 'The jar is in use. Close Minecraft (and any server) and run this again.' }

Say ''
Say "Built mods/$jarName with $($guns.Count) guns, $($ammo.Count) ammo types, $($att.Count) attachments. Content packs scanned: $packs"
$noAmmo = @($guns.Keys | Where-Object { -not $guns[$_].ammo })
if ($noAmmo.Count) { Say "Guns with no ammo listed (they drop alone): $($noAmmo -join ', ')" }
$extra = @($found.Keys | Where-Object { $langIds.Count -gt 20 -and $found[$_].src -eq $baseSrc -and $listed -notcontains $_ } | Sort-Object)
if ($extra.Count) { Say "In your Point Blank jar but not in the built-in list (added automatically): $(@($extra | ForEach-Object { "$_ ($($found[$_].type), ammo: $($found[$_].ammo -join '/'))" }) -join ', ')" }
if ($missing.Count) { Say "In the built-in list but not in your Point Blank jar (left out): $($missing -join ', ')" }
if ($unsorted.Count) { Say "Not sorted, so they will not drop. Add them to arsenal.json if you want them: $($unsorted -join ', ')" }
[System.IO.File]::WriteAllText((Join-Path $PSScriptRoot 'build-report.txt'), ($report -join "`r`n"), $utf8)
