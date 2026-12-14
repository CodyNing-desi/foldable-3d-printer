# Fold Mix R4.0 - Zero-SSH HTTP Helper for Creality Sprite Pro Bench Test
# Compatible with Windows PowerShell 5.1. Credentials are never stored here.
# Uses Moonraker HTTP API (port 7125, trusted on 10.0.0.0/8) with --noproxy '*'
# and automatic WLAN IP binding to bypass Mihomo/Clash TUN route hijacking.

[CmdletBinding()]
param(
    [ValidateSet('status', 'deploySpriteBench', 'off', 'rollback')]
    [string]$Action = 'status',

    [string]$HostIp = '10.117.16.1',

    [string]$BindIp = 'auto',

    [int]$Port = 7125,

    [switch]$Force
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Resolve-WlanBindIp {
    param(
        [string]$TargetHostIp,
        [string]$RequestedBindIp
    )
    if ($RequestedBindIp -and $RequestedBindIp -notin @('auto', 'none')) {
        return $RequestedBindIp
    }
    if ($RequestedBindIp -eq 'none') {
        return ''
    }
    $parts = $TargetHostIp.Split('.')
    if ($parts.Count -eq 4) {
        $prefix = "$($parts[0]).$($parts[1]).$($parts[2])."
        try {
            $match = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
                Where-Object {
                    $_.IPAddress -like "$prefix*" -and
                    $_.IPAddress -ne $TargetHostIp -and
                    $_.InterfaceAlias -notmatch 'Loopback|Mihomo|Clash|utun|Meta'
                } |
                Select-Object -First 1 -ExpandProperty IPAddress
            if ($match) {
                return $match
            }
        }
        catch {
            # Fallback to default routing if NetTCPIP query is unavailable
        }
    }
    return ''
}

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BaseUrl = "http://${HostIp}:${Port}"
$SpriteConfigPath = Join-Path $ScriptDir 'printer_bench_sprite_pro.cfg'
$SafeConfigPath = Join-Path (Split-Path -Parent $ScriptDir) 'motor_bench_test\printer_safe_kinematics_none.cfg'
$LocalBackupPath = Join-Path $env:TEMP 'foldmix_sprite_bench_backup_printer.cfg'

$ResolvedBindIp = Resolve-WlanBindIp -TargetHostIp $HostIp -RequestedBindIp $BindIp
$CurlNetArgs = @('--noproxy', '*')
if ($ResolvedBindIp) {
    $CurlNetArgs += @('--interface', $ResolvedBindIp)
    Write-Host "Using local WLAN bind IP: $ResolvedBindIp -> $HostIp"
}
else {
    Write-Host "No matching /24 WLAN interface detected for $HostIp; using default route."
}

function Invoke-MoonrakerGetJson {
    param([Parameter(Mandatory = $true)][string]$Endpoint)
    $raw = & curl.exe @CurlNetArgs -sS -m 8 "${BaseUrl}${Endpoint}"
    if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($raw)) {
        throw "Moonraker GET failed: ${BaseUrl}${Endpoint} (check CB1 hotspot IP / BindIp)."
    }
    return ($raw | ConvertFrom-Json)
}

function Invoke-MoonrakerPostJson {
    param([Parameter(Mandatory = $true)][string]$Endpoint)
    $raw = & curl.exe @CurlNetArgs -sS -m 10 -X POST "${BaseUrl}${Endpoint}"
    if ($LASTEXITCODE -ne 0) {
        throw "Moonraker POST failed: ${BaseUrl}${Endpoint}"
    }
    if ([string]::IsNullOrWhiteSpace($raw)) {
        return $null
    }
    return ($raw | ConvertFrom-Json)
}

function Upload-PrinterCfg {
    param([Parameter(Mandatory = $true)][string]$LocalPath)
    if (-not (Test-Path -LiteralPath $LocalPath -PathType Leaf)) {
        throw "Missing local config file: $LocalPath"
    }
    # Normalize CRLF -> LF (UTF-8 without BOM) so Linux Klipper never sees CR or BOM
    $lfTemp = Join-Path $env:TEMP 'foldmix_sprite_upload_lf_printer.cfg'
    $contentLf = ([System.IO.File]::ReadAllText($LocalPath, [System.Text.Encoding]::UTF8)) -replace "`r`n", "`n" -replace "`r", "`n"
    [System.IO.File]::WriteAllText($lfTemp, $contentLf, (New-Object System.Text.UTF8Encoding $false))
    $formArg = "file=@$lfTemp;filename=printer.cfg"
    $raw = & curl.exe @CurlNetArgs -sS -m 15 -X POST -F 'root=config' -F $formArg "${BaseUrl}/server/files/upload"
    if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($raw)) {
        throw "Failed to upload printer.cfg from $LocalPath"
    }
    $parsed = $raw | ConvertFrom-Json
    $hasResult = ($null -ne $parsed.PSObject.Properties['result'] -and $parsed.result)
    $hasItem = ($null -ne $parsed.PSObject.Properties['item'] -and $parsed.item)
    if (-not $hasResult -and -not $hasItem) {
        throw "Unexpected upload response: $raw"
    }
}

function Wait-KlipperReady {
    param([int]$TimeoutSec = 30)
    $deadline = (Get-Date).AddSeconds($TimeoutSec)
    $lastMsg = 'unknown'
    while ((Get-Date) -lt $deadline) {
        Start-Sleep -Seconds 2
        try {
            $info = (Invoke-MoonrakerGetJson -Endpoint '/printer/info').result
            $lastMsg = "$($info.state): $($info.state_message)"
            if ($info.state -eq 'ready') {
                return $info
            }
        }
        catch {
            $lastMsg = $_.Exception.Message
        }
    }
    throw "Klipper did not reach 'ready' within ${TimeoutSec}s. Last status: $lastMsg"
}

function Show-BenchStatus {
    $info = (Invoke-MoonrakerGetJson -Endpoint '/printer/info').result
    $q = '/printer/objects/query?configfile&mcu&mcu%20CB1&temperature_sensor%20CB1_CPU&temperature_sensor%20M8P_MCU&extruder&heater_fan%20sprite_hotend_fan&fan&fan_generic%20box_fan_tmc&fan_generic%20box_fan_cb1'
    $st = (Invoke-MoonrakerGetJson -Endpoint $q).result.status

    $kin = 'unknown'
    if ($st.configfile -and $st.configfile.settings -and $st.configfile.settings.printer) {
        $kin = $st.configfile.settings.printer.kinematics
    }
    Write-Host "=== Fold Mix CB1 + M8P + Sprite Pro Status ($BaseUrl) ==="
    Write-Host ("Klipper state      : {0} ({1})" -f $info.state, $info.software_version)
    Write-Host ("Kinematics         : {0}" -f $kin)
    if ($st.PSObject.Properties['mcu'] -and $st.mcu.PSObject.Properties['mcu_version']) {
        Write-Host ("M8P [mcu]          : {0}" -f $st.mcu.mcu_version)
    }
    if ($st.PSObject.Properties['temperature_sensor CB1_CPU'] -and $st.'temperature_sensor CB1_CPU'.PSObject.Properties['temperature']) {
        Write-Host ("CB1_CPU temp       : {0:N2} C" -f $st.'temperature_sensor CB1_CPU'.temperature)
    }
    if ($st.PSObject.Properties['temperature_sensor M8P_MCU'] -and $st.'temperature_sensor M8P_MCU'.PSObject.Properties['temperature']) {
        Write-Host ("M8P_MCU temp       : {0:N2} C" -f $st.'temperature_sensor M8P_MCU'.temperature)
    }
    if ($st.PSObject.Properties['extruder'] -and $st.extruder.PSObject.Properties['temperature']) {
        $ext = $st.extruder
        Write-Host ("extruder (HE0/TH0) : {0:N2} C / target {1:N1} C (PWM {2:N1}%)" -f $ext.temperature, $ext.target, ($ext.power * 100.0))
    }
    else {
        Write-Host 'extruder (HE0/TH0) : (not enabled - safe kinematics: none baseline active)'
    }
    if ($st.PSObject.Properties['heater_fan sprite_hotend_fan'] -and $st.'heater_fan sprite_hotend_fan'.PSObject.Properties['speed']) {
        Write-Host ("FAN2 hotend_fan    : {0:N0} %" -f ($st.'heater_fan sprite_hotend_fan'.speed * 100.0))
    }
    if ($st.PSObject.Properties['fan'] -and $st.fan.PSObject.Properties['speed']) {
        Write-Host ("FAN3 part_fan      : {0:N0} %" -f ($st.fan.speed * 100.0))
    }
}

function Confirm-Sprite24VSafety {
    if ($Force) {
        Write-Warning 'Safety confirmation bypassed by -Force; operator retains responsibility.'
        return
    }
    Write-Host ''
    Write-Host '=== 24V SPRITE PRO BENCH SAFETY GATE (VERIFY ALL 6 ITEMS) ===' -ForegroundColor Yellow
    Write-Host '1. M8P USB-C cable AND VUSB jumper are BOTH REMOVED.'
    Write-Host '2. Sprite Pro HE0 (24V 40W) cold resistance measured ~12-16 ohm (nominal 14.4 ohm), wired to M8P HE0 (PA0/VBB).'
    Write-Host '3. Sprite Pro TH0 (100K NTC) cold resistance measured ~80-125 kohm at room temp, wired to M8P TH0 (PB0/GND, 2nd slot above THB).'
    Write-Host '4. Motor5 4x3 UART jumpers REMOVED (VM+VBB kept), borrowed D7 TMC2209-LA oriented correctly with Vref checked (0.60-0.85 V), and coil pairs 1-2 / 3-4 verified.'
    Write-Host '5. VF2 & VF3 fan voltage jumpers are BOTH placed horizontally on bottom row VIN (24V) for FAN2 (PF6) & FAN3 (PF8).'
    Write-Host '6. Sprite Pro nozzle is clear of wires, plastic, and flammable surfaces.'
    $ans = Read-Host 'Type YES (all caps) to confirm all 6 checks and deploy Sprite Pro bench config'
    if ($ans -cne 'YES') {
        throw 'Aborted by user (did not enter YES).'
    }
}

switch ($Action) {
    'status' {
        Show-BenchStatus
    }
    'deploySpriteBench' {
        Confirm-Sprite24VSafety
        Write-Host "Backing up current remote printer.cfg to $LocalBackupPath ..."
        & curl.exe @CurlNetArgs -sS -m 10 -o $LocalBackupPath "${BaseUrl}/server/files/config/printer.cfg"
        if ($LASTEXITCODE -ne 0) {
            Write-Warning 'Could not fetch current printer.cfg backup; rollback will still use printer_safe_kinematics_none.cfg.'
        }
        Write-Host 'Uploading printer_bench_sprite_pro.cfg ...'
        Upload-PrinterCfg -LocalPath $SpriteConfigPath
        Write-Host 'Triggering FIRMWARE_RESTART ...'
        $null = Invoke-MoonrakerPostJson -Endpoint '/printer/firmware_restart'
        $null = Wait-KlipperReady -TimeoutSec 30
        Show-BenchStatus
        Write-Host 'Check ambient extruder temperature above: must read ~15-35 C before sending any heating command!' -ForegroundColor Cyan
    }
    'off' {
        $null = Invoke-MoonrakerPostJson -Endpoint '/printer/gcode/script?script=SPRITE_OFF'
        $null = Invoke-MoonrakerPostJson -Endpoint '/printer/gcode/script?script=TURN_OFF_HEATERS'
        Write-Host 'Sent SPRITE_OFF and TURN_OFF_HEATERS.'
        Show-BenchStatus
    }
    'rollback' {
        Write-Host 'Turning off heaters, fans, and motors before rollback ...'
        try {
            $null = Invoke-MoonrakerPostJson -Endpoint '/printer/gcode/script?script=TURN_OFF_HEATERS'
            $null = Invoke-MoonrakerPostJson -Endpoint '/printer/gcode/script?script=M107'
            $null = Invoke-MoonrakerPostJson -Endpoint '/printer/gcode/script?script=M84'
            Start-Sleep -Seconds 1
        }
        catch {
            Write-Warning "Pre-rollback G-code skipped (Klipper not in ready state): $($_.Exception.Message)"
        }
        Write-Host 'Uploading printer_safe_kinematics_none.cfg (safe read-only baseline) ...'
        Upload-PrinterCfg -LocalPath $SafeConfigPath
        Write-Host 'Triggering FIRMWARE_RESTART ...'
        $null = Invoke-MoonrakerPostJson -Endpoint '/printer/firmware_restart'
        $null = Wait-KlipperReady -TimeoutSec 30
        $st = (Invoke-MoonrakerGetJson -Endpoint '/printer/objects/query?configfile&extruder').result.status
        $kin = $st.configfile.settings.printer.kinematics
        $hasExtruderSetting = ($null -ne $st.configfile.settings.PSObject.Properties['extruder'])
        if ($kin -ne 'none' -or $hasExtruderSetting) {
            throw "Rollback verification failed: kinematics=$kin, hasExtruderSetting=$hasExtruderSetting!"
        }
        Show-BenchStatus
        Write-Host 'Rollback complete: CB1 is back on safe kinematics: none baseline (no extruder, no heaters).' -ForegroundColor Green
    }
}
