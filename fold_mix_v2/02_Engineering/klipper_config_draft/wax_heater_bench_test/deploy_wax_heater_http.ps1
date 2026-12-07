# Fold Mix R4.0 - Group 8 Zero-SSH HTTP Helper for Wax Heater Bench Test
# Uses Moonraker HTTP API (port 7125, trusted on 10.0.0.0/8) with --noproxy '*'.
# NO SSH private key and NO Linux password required on Group 8's laptop.

[CmdletBinding()]
param(
    [ValidateSet('status', 'deployWaxHeater', 'off', 'rollback')]
    [string]$Action = 'status',

    [string]$HostIp = '10.117.16.1',

    [int]$Port = 7125
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BaseUrl = "http://${HostIp}:${Port}"
$WaxConfigPath = Join-Path $ScriptDir 'printer_bench_wax_heater_only.cfg'
$SafeConfigPath = Join-Path $ScriptDir 'printer_safe_3node_can_none.cfg'
$LocalBackupPath = Join-Path $env:TEMP 'foldmix_wax_bench_backup_printer.cfg'

function Invoke-MoonrakerGetJson {
    param([Parameter(Mandatory = $true)][string]$Endpoint)
    $raw = & curl.exe --noproxy '*' -sS -m 8 "${BaseUrl}${Endpoint}"
    if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($raw)) {
        throw "Moonraker GET failed: ${BaseUrl}${Endpoint} (confirm Wi-Fi is on CB1 2.4 GHz hotspot 10.117.16.x)."
    }
    return ($raw | ConvertFrom-Json)
}

function Invoke-MoonrakerPostJson {
    param([Parameter(Mandatory = $true)][string]$Endpoint)
    $raw = & curl.exe --noproxy '*' -sS -m 10 -X POST "${BaseUrl}${Endpoint}"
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
    if (-not (Test-Path -LiteralPath $LocalPath)) {
        throw "Missing local config file: $LocalPath"
    }
    # Normalize CRLF -> LF (UTF-8 no BOM) so Windows git core.autocrlf never uploads CR to Linux Klipper
    $lfTemp = Join-Path $env:TEMP 'foldmix_upload_lf_printer.cfg'
    $contentLf = ([System.IO.File]::ReadAllText($LocalPath, [System.Text.Encoding]::UTF8)) -replace "`r`n", "`n" -replace "`r", "`n"
    [System.IO.File]::WriteAllText($lfTemp, $contentLf, (New-Object System.Text.UTF8Encoding $false))
    $formArg = "file=@$lfTemp;filename=printer.cfg"
    $raw = & curl.exe --noproxy '*' -sS -m 15 -X POST -F 'root=config' -F $formArg "${BaseUrl}/server/files/upload"
    if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($raw)) {
        throw "Failed to upload printer.cfg from $LocalPath"
    }
    $parsed = $raw | ConvertFrom-Json
    if (-not $parsed.result) {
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
    $q = '/printer/objects/query?configfile&mcu&mcu%20EBBCan&mcu%20CB1&temperature_sensor%20CB1_CPU&temperature_sensor%20M8P_MCU&temperature_sensor%20EBB36_MCU&heater_generic%20wax_heater&fan_generic%20wax_cooling_fan'
    $st = (Invoke-MoonrakerGetJson -Endpoint $q).result.status

    $kin = 'unknown'
    if ($st.configfile -and $st.configfile.settings -and $st.configfile.settings.printer) {
        $kin = $st.configfile.settings.printer.kinematics
    }
    Write-Host "=== Fold Mix CB1 + M8P + EBB36 Status ($BaseUrl) ==="
    Write-Host ("Klipper state : {0} ({1})" -f $info.state, $info.software_version)
    Write-Host ("Kinematics    : {0}" -f $kin)
    if ($st.PSObject.Properties['mcu'] -and $st.mcu.PSObject.Properties['mcu_version']) {
        Write-Host ("M8P [mcu]     : {0}" -f $st.mcu.mcu_version)
    }
    if ($st.PSObject.Properties['mcu EBBCan'] -and $st.'mcu EBBCan'.PSObject.Properties['mcu_version']) {
        Write-Host ("EBB36 [EBBCan]: {0}" -f $st.'mcu EBBCan'.mcu_version)
    }
    if ($st.PSObject.Properties['temperature_sensor CB1_CPU'] -and $st.'temperature_sensor CB1_CPU'.PSObject.Properties['temperature']) {
        Write-Host ("CB1_CPU temp  : {0:N2} C" -f $st.'temperature_sensor CB1_CPU'.temperature)
    }
    if ($st.PSObject.Properties['temperature_sensor M8P_MCU'] -and $st.'temperature_sensor M8P_MCU'.PSObject.Properties['temperature']) {
        Write-Host ("M8P_MCU temp  : {0:N2} C" -f $st.'temperature_sensor M8P_MCU'.temperature)
    }
    if ($st.PSObject.Properties['temperature_sensor EBB36_MCU'] -and $st.'temperature_sensor EBB36_MCU'.PSObject.Properties['temperature']) {
        Write-Host ("EBB36_MCU temp: {0:N2} C" -f $st.'temperature_sensor EBB36_MCU'.temperature)
    }
    if ($st.PSObject.Properties['heater_generic wax_heater'] -and $st.'heater_generic wax_heater'.PSObject.Properties['temperature']) {
        $wh = $st.'heater_generic wax_heater'
        Write-Host ("wax_heater    : {0:N2} C / target {1:N1} C (PWM {2:N1}%)" -f $wh.temperature, $wh.target, ($wh.power * 100.0))
    }
    else {
        Write-Host 'wax_heater    : (not enabled - safe read-only baseline active)'
    }
}

function Confirm-Wax24VSafety {
    Write-Host ''
    Write-Host '=== 24V WAX HEATER SAFETY GATE (MUST VERIFY ALL 5 ITEMS) ===' -ForegroundColor Yellow
    Write-Host '1. M8P USB-C cable AND EBB36 USB-C cable are BOTH UNPLUGGED.'
    Write-Host '2. M8P VUSB jumper AND EBB36 VUSB jumper are BOTH REMOVED (both 120R CAN jumpers remain ON).'
    Write-Host '3. 24V power connected to M8P POWER(+/-) and EBB36 VIN/GND with verified polarity (M8P MOTOR_POWER left disconnected).'
    Write-Host '4. 24V 30W heater cold resistance measured ~16-23 ohm (nominal 19.2 ohm) wired to EBB36 HE0 (PB13/VIN).'
    Write-Host '5. Bambu A1 100K NTC 3950 measured ~80-120 kohm at room temp wired to EBB36 TH0 (PA3/GND), PT1000 jumper OPEN, sensor physically clamped in heater block.'
    $ans = Read-Host 'Type YES (all caps) to confirm all 5 safety checks and deploy wax heater config'
    if ($ans -cne 'YES') {
        throw 'Aborted by user (did not enter YES).'
    }
}

switch ($Action) {
    'status' {
        Show-BenchStatus
    }
    'deployWaxHeater' {
        Confirm-Wax24VSafety
        Write-Host "Backing up current remote printer.cfg to $LocalBackupPath ..."
        & curl.exe --noproxy '*' -sS -m 10 -o $LocalBackupPath "${BaseUrl}/server/files/config/printer.cfg"
        if ($LASTEXITCODE -ne 0) {
            Write-Warning 'Could not fetch current printer.cfg backup; rollback will still use printer_safe_3node_can_none.cfg.'
        }
        Write-Host 'Uploading printer_bench_wax_heater_only.cfg ...'
        Upload-PrinterCfg -LocalPath $WaxConfigPath
        Write-Host 'Triggering FIRMWARE_RESTART ...'
        $null = Invoke-MoonrakerPostJson -Endpoint '/printer/firmware_restart'
        $null = Wait-KlipperReady -TimeoutSec 30
        Show-BenchStatus
        Write-Host 'Check ambient wax_heater temperature above: must read ~15-35 C before sending any heating command!' -ForegroundColor Cyan
    }
    'off' {
        $null = Invoke-MoonrakerPostJson -Endpoint '/printer/gcode/script?script=WAX_OFF'
        $null = Invoke-MoonrakerPostJson -Endpoint '/printer/gcode/script?script=TURN_OFF_HEATERS'
        Write-Host 'Sent WAX_OFF and TURN_OFF_HEATERS.'
        Show-BenchStatus
    }
    'rollback' {
        Write-Host 'Turning off heaters before rollback ...'
        try {
            $null = Invoke-MoonrakerPostJson -Endpoint '/printer/gcode/script?script=TURN_OFF_HEATERS'
            Start-Sleep -Seconds 1
        }
        catch {
            Write-Warning "TURN_OFF_HEATERS skipped (Klipper not in ready state): $($_.Exception.Message)"
        }
        Write-Host 'Uploading printer_safe_3node_can_none.cfg (safe 3-node read-only baseline) ...'
        Upload-PrinterCfg -LocalPath $SafeConfigPath
        Write-Host 'Triggering FIRMWARE_RESTART ...'
        $null = Invoke-MoonrakerPostJson -Endpoint '/printer/firmware_restart'
        $null = Wait-KlipperReady -TimeoutSec 30
        $st = (Invoke-MoonrakerGetJson -Endpoint '/printer/objects/query?configfile&heater_generic%20wax_heater').result.status
        $kin = $st.configfile.settings.printer.kinematics
        $hasHeaterSetting = ($null -ne $st.configfile.settings.PSObject.Properties['heater_generic wax_heater'])
        $hasHeaterTemp = ($st.PSObject.Properties['heater_generic wax_heater'] -and ($null -ne $st.'heater_generic wax_heater'.PSObject.Properties['temperature']))
        if ($kin -ne 'none' -or $hasHeaterSetting -or $hasHeaterTemp) {
            throw "Rollback verification failed: kinematics=$kin, hasHeaterSetting=$hasHeaterSetting!"
        }
        Show-BenchStatus
        Write-Host 'Rollback complete: CB1 is back on safe read-only 3-node CAN baseline (no heaters, no motors).' -ForegroundColor Green
    }
}
