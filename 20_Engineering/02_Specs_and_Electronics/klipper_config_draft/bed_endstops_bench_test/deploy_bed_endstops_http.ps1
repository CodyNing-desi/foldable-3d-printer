# Fold Mix R4.0 - Zero-SSH HTTP Helper for Heated Bed & 4-Channel Endstops Bench Test
# Compatible with Windows PowerShell 5.1. Credentials are never stored here.
# Uses Moonraker HTTP API (port 7125, trusted on 10.0.0.0/8) with --noproxy '*'
# and automatic WLAN IP binding to bypass Mihomo/Clash TUN route hijacking.

[CmdletBinding()]
param(
    [ValidateSet('status', 'deployBedEndstops', 'off', 'rollback')]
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
$BenchConfigPath = Join-Path $ScriptDir 'printer_bench_bed_endstops.cfg'
$SafeConfigPath = Join-Path (Split-Path -Parent $ScriptDir) 'motor_bench_test\printer_safe_kinematics_none.cfg'
$LocalBackupPath = Join-Path $env:TEMP 'foldmix_bed_endstops_backup_printer.cfg'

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
    $lfTemp = Join-Path $env:TEMP 'foldmix_bed_endstops_upload_lf_printer.cfg'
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
    $q = '/printer/objects/query?configfile&mcu&mcu%20CB1&temperature_sensor%20CB1_CPU&temperature_sensor%20M8P_MCU&heater_bed&fan_generic%20box_fan_tmc&fan_generic%20box_fan_cb1&gcode_button%20endstop_x&gcode_button%20endstop_y&gcode_button%20endstop_z_left&gcode_button%20endstop_z_right'
    $st = (Invoke-MoonrakerGetJson -Endpoint $q).result.status

    $kin = 'unknown'
    if ($st.configfile -and $st.configfile.settings -and $st.configfile.settings.printer) {
        $kin = $st.configfile.settings.printer.kinematics
    }
    Write-Host "=== Fold Mix CB1 + M8P + Bed/Endstops Status ($BaseUrl) ==="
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
    if ($st.PSObject.Properties['heater_bed'] -and $st.heater_bed.PSObject.Properties['temperature']) {
        $bed = $st.heater_bed
        Write-Host ("heater_bed (PF5/PB1): {0:N2} C / target {1:N1} C (PWM {2:N1}%)" -f $bed.temperature, $bed.target, ($bed.power * 100.0))
    }
    else {
        Write-Host 'heater_bed (PF5/PB1): (not enabled - safe kinematics: none baseline active)'
    }
    $btnList = @(
        @{ Key = 'gcode_button endstop_x'; Label = 'endstop_x  (PF4/M1)' },
        @{ Key = 'gcode_button endstop_y'; Label = 'endstop_y  (PF3/M2)' },
        @{ Key = 'gcode_button endstop_z_left'; Label = 'endstop_zl (PF2/M3)' },
        @{ Key = 'gcode_button endstop_z_right'; Label = 'endstop_zr (PF1/M4)' }
    )
    foreach ($b in $btnList) {
        if ($st.PSObject.Properties[$b.Key] -and $st.($b.Key).PSObject.Properties['state']) {
            Write-Host ("{0} : {1}" -f $b.Label, $st.($b.Key).state)
        }
    }
}

function Confirm-BedEndstopsSafety {
    if ($Force) {
        Write-Warning 'Safety confirmation bypassed by -Force; operator retains responsibility.'
        return
    }
    Write-Host ''
    Write-Host '=== 24V BED & 4-ENDSTOP BENCH SAFETY GATE (VERIFY ALL 6 ITEMS) ===' -ForegroundColor Yellow
    Write-Host '1. M8P USB-C cable AND VUSB jumper are BOTH REMOVED.'
    Write-Host '2. E5 multimeter check PASSED: bed plate to NTC AND bed plate to heater wires are both OL (no buzz); cold R ~ 4.0 ohm (max_power=0.85).'
    Write-Host '3. BED-Power (5/6) is - (black, top) / + (red, bottom), BED-OUT (7/8) & THB (PB1) are tight, and red cover is closed.'
    Write-Host '4. M1-M4 STOP (PF4/PF3/PF2/PF1) use SIG + GND pins ONLY (NO +5V pin!).'
    Write-Host '5. Sprite Pro TH0 shield wire is insulated with tape, and Group 8 legacy wax heater remains disconnected.'
    Write-Host '6. Desktop 220V E-stop is within reach and heated bed surface is clear of flammable items.'
    $ans = Read-Host 'Type YES (all caps) to confirm all 6 checks and deploy Bed+Endstops bench config'
    if ($ans -cne 'YES') {
        throw 'Aborted by user (did not enter YES).'
    }
}

switch ($Action) {
    'status' {
        Show-BenchStatus
    }
    'deployBedEndstops' {
        Confirm-BedEndstopsSafety
        Write-Host "Backing up current remote printer.cfg to $LocalBackupPath ..."
        & curl.exe @CurlNetArgs -sS -m 10 -o $LocalBackupPath "${BaseUrl}/server/files/config/printer.cfg"
        if ($LASTEXITCODE -ne 0) {
            Write-Warning 'Could not fetch current printer.cfg backup; rollback will still use printer_safe_kinematics_none.cfg.'
        }
        Write-Host 'Uploading printer_bench_bed_endstops.cfg ...'
        Upload-PrinterCfg -LocalPath $BenchConfigPath
        Write-Host 'Triggering FIRMWARE_RESTART ...'
        $null = Invoke-MoonrakerPostJson -Endpoint '/printer/firmware_restart'
        $null = Wait-KlipperReady -TimeoutSec 30
        Show-BenchStatus
        Write-Host 'Check ambient heater_bed temp above (~15-35 C) and verify all 4 endstop states before heating!' -ForegroundColor Cyan
    }
    'off' {
        $null = Invoke-MoonrakerPostJson -Endpoint '/printer/gcode/script?script=BED_OFF'
        $null = Invoke-MoonrakerPostJson -Endpoint '/printer/gcode/script?script=TURN_OFF_HEATERS'
        Write-Host 'Sent BED_OFF and TURN_OFF_HEATERS.'
        Show-BenchStatus
    }
    'rollback' {
        Write-Host 'Turning off heaters before rollback ...'
        try {
            $null = Invoke-MoonrakerPostJson -Endpoint '/printer/gcode/script?script=TURN_OFF_HEATERS'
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
        $st = (Invoke-MoonrakerGetJson -Endpoint '/printer/objects/query?configfile').result.status
        $kin = $st.configfile.settings.printer.kinematics
        $hasBedSetting = ($null -ne $st.configfile.settings.PSObject.Properties['heater_bed'])
        if ($kin -ne 'none' -or $hasBedSetting) {
            throw "Rollback verification failed: kinematics=$kin, hasBedSetting=$hasBedSetting!"
        }
        Show-BenchStatus
        Write-Host 'Rollback complete: CB1 is back on safe kinematics: none baseline (no steppers, no heater_bed).' -ForegroundColor Green
    }
}
