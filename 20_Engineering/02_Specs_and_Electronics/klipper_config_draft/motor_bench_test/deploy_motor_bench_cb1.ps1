# Fold Mix v2.1 CB1 motor-bench deployment helper
# Compatible with Windows PowerShell 5.1. Credentials are never stored here.
# Supports both SSH+HTTP mode and zero-SSH Moonraker HTTP mode (-UseHttp),
# with automatic WLAN IP binding to bypass Mihomo/Clash TUN route hijacking.
#
# Required first-boot order on a fresh V3.1.0 card (factory printer.cfg is
# NOT kinematics: none):
#   1) -Action deploySafe [-UseHttp]
#   2) -Action backup   (SSH only; refuses to keep a non-none backup)
#   3) -Action stageA / stageB [-UseHttp]
#   4) -Action rollback [-UseHttp]

[CmdletBinding()]
param(
    [ValidateSet('deploySafe', 'backup', 'stageA', 'stageB', 'rollback', 'status')]
    [string]$Action = 'status',
    [string]$HostIp = '10.221.244.1',
    [string]$BindIp = 'auto',
    [string]$User = 'biqu',
    [switch]$UseHttp,
    [switch]$Force
)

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

$ResolvedBindIp = Resolve-WlanBindIp -TargetHostIp $HostIp -RequestedBindIp $BindIp
$SshOptions = @('-o', 'KexAlgorithms=curve25519-sha256')
if ($ResolvedBindIp) {
    $SshOptions += @('-o', "BindAddress=$ResolvedBindIp")
}
$DefaultKeyPath = Join-Path $env:USERPROFILE '.ssh\sustech_intel_ed25519'
if (Test-Path -LiteralPath $DefaultKeyPath -PathType Leaf) {
    $SshOptions += @('-i', $DefaultKeyPath)
}

$CurlNetArgs = @('--noproxy', '*')
if ($ResolvedBindIp) {
    $CurlNetArgs += @('--interface', $ResolvedBindIp)
    Write-Host "Using local WLAN bind IP: $ResolvedBindIp -> $HostIp"
}
else {
    Write-Host "No matching /24 WLAN interface detected for $HostIp; using default route."
}

$Target = "$User@$HostIp"
$RemoteConfig = '~/printer_data/config/printer.cfg'
$RemoteMacros = '~/printer_data/config/macros_motor_bench_test.cfg'
$RemoteBackupDir = '~/config_backup_20261205_before_motor_test'
$RemoteBackup = "$RemoteBackupDir/printer.cfg"
$LocalSafeConfig = 'printer_safe_kinematics_none.cfg'

function Invoke-RemoteBash {
    param([Parameter(Mandatory = $true)][string]$Script)
    $normalized = $Script -replace "\r\n", "`n"
    $output = & ssh @SshOptions $Target $normalized 2>&1
    $exitCode = $LASTEXITCODE
    $output | ForEach-Object { Write-Host $_ }
    return $exitCode
}

function Test-RemoteBackupExists {
    & ssh @SshOptions $Target "test -f $RemoteBackup" | Out-Null
    $exitCode = $LASTEXITCODE
    if ($exitCode -eq 0) {
        return $true
    }
    if ($exitCode -eq 1) {
        return $false
    }
    throw "Could not check the remote backup; ssh exit code $exitCode."
}

function Test-RemoteFileIsKinematicsNone {
    param([Parameter(Mandatory = $true)][string]$RemotePath)
    $remoteCommand = @"
set -eu
grep -Eq '^[[:space:]]*kinematics:[[:space:]]*none([[:space:]]*(#.*)?)?$' $RemotePath
"@
    $exitCode = Invoke-RemoteBash -Script $remoteCommand
    if ($exitCode -eq 0) {
        return $true
    }
    if ($exitCode -eq 1) {
        return $false
    }
    throw "Failed to inspect remote file '$RemotePath' (ssh/grep exit code: $exitCode)."
}

function Test-ValidRemoteBackup {
    if (-not (Test-RemoteBackupExists)) {
        return $false
    }
    return (Test-RemoteFileIsKinematicsNone -RemotePath $RemoteBackup)
}

function Quarantine-InvalidRemoteBackup {
    Write-Warning 'Quarantining invalid remote backup (not kinematics: none)...'
    $remoteCommand = @'
set -eu
dir=~/config_backup_20261205_before_motor_test
primary=$dir/printer.cfg
if [ -f "$primary" ]; then
  if ! grep -Eq '^[[:space:]]*kinematics:[[:space:]]*none([[:space:]]*(#.*)?)?$' "$primary"; then
    rejected=$dir/printer_REJECTED_not_none_$(date +%Y%m%d_%H%M%S).cfg
    mv -f "$primary" "$rejected"
    printf 'Quarantined invalid primary backup -> %s\n' "$rejected"
  else
    printf 'Primary backup already kinematics: none; left in place.\n'
  fi
else
  printf 'No primary backup file to quarantine.\n'
fi
'@
    $exitCode = Invoke-RemoteBash -Script $remoteCommand
    if ($exitCode -ne 0) {
        throw "Failed to quarantine invalid remote backup; exit code $exitCode."
    }
}

function Invoke-Backup {
    if ($UseHttp) {
        throw 'Action "backup" requires SSH; re-run without -UseHttp.'
    }
    if (Test-RemoteBackupExists) {
        if (-not (Test-RemoteFileIsKinematicsNone -RemotePath $RemoteBackup)) {
            Write-Warning 'Primary backup is not kinematics: none; quarantining before creating a new candidate.'
            Quarantine-InvalidRemoteBackup
        }
    }

    Write-Host 'Creating a non-overwriting remote backup...'
    $remoteCommand = @'
set -eu
dir=~/config_backup_20261205_before_motor_test
mkdir -p "$dir"
if [ -e "$dir/printer.cfg" ]; then
    backup=$dir/printer_$(date +%Y%m%d_%H%M%S).cfg
else
    backup=$dir/printer.cfg
fi
cp -p ~/printer_data/config/printer.cfg "$backup"
printf 'Candidate backup: %s\n' "$backup"
sha256sum ~/printer_data/config/printer.cfg "$backup"
if ! grep -Eq '^[[:space:]]*kinematics:[[:space:]]*none([[:space:]]*(#.*)?)?$' "$backup"; then
    rejected=${backup}.REJECTED_not_none
    mv -f "$backup" "$rejected"
    printf 'REJECTED: backup is not kinematics: none -> %s\n' "$rejected"
    printf 'Deploy printer_safe_kinematics_none.cfg with -Action deploySafe first, then retry backup.\n'
    exit 2
fi
printf 'Accepted backup (kinematics: none): %s\n' "$backup"
'@
    $exitCode = Invoke-RemoteBash -Script $remoteCommand
    if ($exitCode -eq 2) {
        throw 'Backup rejected: remote printer.cfg is not kinematics: none. Run -Action deploySafe first.'
    }
    if ($exitCode -ne 0) {
        throw "Remote backup failed with exit code $exitCode."
    }
}

function Ensure-Backup {
    if (Test-ValidRemoteBackup) {
        Write-Host "Valid remote backup exists (kinematics: none): $RemoteBackup"
        return
    }
    if (Test-RemoteBackupExists) {
        Write-Warning 'Primary backup exists but is not kinematics: none; quarantining before retry.'
        Quarantine-InvalidRemoteBackup
    }
    else {
        Write-Warning 'The required valid backup is missing; creating it before deployment.'
    }
    Invoke-Backup
}

function Confirm-BenchSafety {
    if ($Force) {
        Write-Warning 'Safety confirmation bypassed by -Force; operator retains responsibility.'
        return
    }
    Write-Warning '确认已拔 VUSB、LRS-350-24 空载 24V 正常、驱动/电机已断电插稳。'
    $answer = Read-Host '确认今晚仅做空载台架测试且不执行 G28。输入 YES 继续'
    if ($answer -cne 'YES') {
        throw 'Deployment cancelled: exact confirmation YES was not entered.'
    }
}

function Get-PrinterInfo {
    $json = & curl.exe @CurlNetArgs --fail --silent --show-error "http://${HostIp}:7125/printer/info"
    $exitCode = $LASTEXITCODE
    if ($exitCode -ne 0) {
        throw "Moonraker printer/info query failed with exit code $exitCode."
    }
    return ($json -join "`n")
}

function Upload-FileHttp {
    param(
        [Parameter(Mandatory = $true)][string]$LocalPath,
        [Parameter(Mandatory = $true)][string]$RemoteFileName
    )
    if (-not (Test-Path -LiteralPath $LocalPath -PathType Leaf)) {
        throw "Local upload file is missing: $LocalPath"
    }
    $lfTemp = Join-Path $env:TEMP ("foldmix_upload_" + $RemoteFileName)
    $contentLf = ([System.IO.File]::ReadAllText($LocalPath, [System.Text.Encoding]::UTF8)) -replace "`r`n", "`n" -replace "`r", "`n"
    [System.IO.File]::WriteAllText($lfTemp, $contentLf, (New-Object System.Text.UTF8Encoding $false))
    $resp = & curl.exe @CurlNetArgs --fail --silent --show-error -X POST -F 'root=config' -F "file=@${lfTemp};filename=${RemoteFileName}" "http://${HostIp}:7125/server/files/upload"
    $exitCode = $LASTEXITCODE
    if ($exitCode -ne 0) {
        throw "Moonraker HTTP upload failed for $RemoteFileName (exit code $exitCode)."
    }
    Write-Host ($resp -join "`n")
}

function Wait-PrinterReady {
    $lastError = 'No response received.'
    for ($attempt = 1; $attempt -le 20; $attempt++) {
        try {
            $info = Get-PrinterInfo
            $parsed = $info | ConvertFrom-Json
            $state = $parsed.result.state
            if ($state -eq 'ready') {
                return $info
            }
            $lastError = "Current Klipper state is '$state'."
        }
        catch {
            $lastError = $_.Exception.Message
        }
        Start-Sleep -Seconds 2
    }
    throw "Klipper did not return state ready: $lastError"
}

function Restart-PrinterAndWait {
    $response = & curl.exe @CurlNetArgs --fail --silent --show-error --request POST "http://${HostIp}:7125/printer/restart"
    $exitCode = $LASTEXITCODE
    if ($exitCode -ne 0) {
        throw "Moonraker restart failed with exit code $exitCode."
    }
    Write-Host ($response -join "`n")
    Start-Sleep -Seconds 2
    return (Wait-PrinterReady)
}

function Deploy-LocalPrinterConfig {
    param([Parameter(Mandatory = $true)][string]$LocalFileName)

    $localConfig = Join-Path $PSScriptRoot $LocalFileName
    if (-not (Test-Path -LiteralPath $localConfig -PathType Leaf)) {
        throw "Local deployment file is missing: $localConfig"
    }

    if ($UseHttp) {
        Upload-FileHttp -LocalPath $localConfig -RemoteFileName 'printer.cfg'
    }
    else {
        & scp @SshOptions $localConfig "${Target}:$RemoteConfig"
        if ($LASTEXITCODE -ne 0) {
            throw "Could not deploy $LocalFileName."
        }
    }

    Write-Host "Deployed $LocalFileName; restarting Klipper."
    $info = Restart-PrinterAndWait
    Write-Host 'Moonraker printer/info reports state ready:'
    Write-Host $info
    return $info
}

function Invoke-DeploySafe {
    Write-Host 'Deploying local printer_safe_kinematics_none.cfg...'
    Confirm-BenchSafety
    $null = Deploy-LocalPrinterConfig -LocalFileName $LocalSafeConfig

    if (-not $UseHttp) {
        Write-Host 'Verifying remote printer.cfg is kinematics: none...'
        if (-not (Test-RemoteFileIsKinematicsNone -RemotePath $RemoteConfig)) {
            throw 'deploySafe finished but remote printer.cfg is not kinematics: none.'
        }
    }
    Write-Host 'deploySafe OK: printer_safe_kinematics_none.cfg is active (kinematics: none).'
}

function Invoke-Stage {
    param([Parameter(Mandatory = $true)][string]$StageFile)

    if ($UseHttp) {
        Write-Warning '[UseHttp] Skipping SSH backup check; ensure -Action deploySafe was run first or safe backup exists.'
    }
    else {
        Ensure-Backup
    }
    Confirm-BenchSafety

    $localConfig = Join-Path $PSScriptRoot $StageFile
    $localMacros = Join-Path $PSScriptRoot 'macros_motor_bench_test.cfg'
    foreach ($localFile in @($localConfig, $localMacros)) {
        if (-not (Test-Path -LiteralPath $localFile -PathType Leaf)) {
            throw "Local deployment file is missing: $localFile"
        }
    }

    if ($UseHttp) {
        Upload-FileHttp -LocalPath $localMacros -RemoteFileName 'macros_motor_bench_test.cfg'
        Upload-FileHttp -LocalPath $localConfig -RemoteFileName 'printer.cfg'
    }
    else {
        & scp @SshOptions $localConfig "${Target}:$RemoteConfig"
        if ($LASTEXITCODE -ne 0) {
            throw "Could not deploy $StageFile."
        }
        & scp @SshOptions $localMacros "${Target}:$RemoteMacros"
        if ($LASTEXITCODE -ne 0) {
            throw 'Could not deploy macros_motor_bench_test.cfg.'
        }
    }

    Write-Host "Deployed $StageFile; restarting Klipper."
    $info = Restart-PrinterAndWait
    Write-Host 'Moonraker printer/info reports state ready:'
    Write-Host $info
}

function Invoke-Rollback {
    if (-not $UseHttp) {
        if (Test-ValidRemoteBackup) {
            Write-Warning 'Restoring the backed-up kinematics: none configuration.'
            $remoteCommand = @'
set -eu
grep -Eq '^[[:space:]]*kinematics:[[:space:]]*none([[:space:]]*(#.*)?)?$' ~/config_backup_20261205_before_motor_test/printer.cfg
cp -p ~/config_backup_20261205_before_motor_test/printer.cfg ~/printer_data/config/printer.cfg
sha256sum ~/printer_data/config/printer.cfg
'@
            $exitCode = Invoke-RemoteBash -Script $remoteCommand
            if ($exitCode -ne 0) {
                throw "Rollback copy failed or backup lost kinematics: none during restore; exit code $exitCode."
            }
            $info = Restart-PrinterAndWait
            Write-Host 'Rollback complete from valid backup; Moonraker reports state ready:'
            Write-Host $info
            return
        }

        if (Test-RemoteBackupExists) {
            Write-Warning 'Remote backup exists but is not kinematics: none; quarantining and falling back to local safe cfg.'
            Quarantine-InvalidRemoteBackup
        }
        else {
            Write-Warning 'Valid remote backup is missing; falling back to local printer_safe_kinematics_none.cfg.'
        }
    }
    else {
        Write-Warning '[UseHttp] Deploying local printer_safe_kinematics_none.cfg via Moonraker HTTP.'
    }

    $null = Deploy-LocalPrinterConfig -LocalFileName $LocalSafeConfig
    if (-not $UseHttp) {
        if (-not (Test-RemoteFileIsKinematicsNone -RemotePath $RemoteConfig)) {
            throw 'Rollback fallback deployed safe cfg but remote printer.cfg is still not kinematics: none.'
        }
    }
    Write-Host 'Rollback complete: local safe cfg is now active (kinematics: none).'
}

function Show-Status {
    Write-Host 'Moonraker printer/info:'
    Write-Host (Get-PrinterInfo)
    if ($UseHttp) {
        Write-Host '[UseHttp] Skipping SSH printer.cfg inspection and backup check.'
        return
    }
    Write-Host 'Current printer.cfg first line and kinematics:'
    $remoteCommand = @'
printf 'First line: '
sed -n '1p' ~/printer_data/config/printer.cfg
printf 'Kinematics entries:\n'
sed -n '/^[[:space:]]*kinematics[[:space:]]*:/p' ~/printer_data/config/printer.cfg
'@
    $exitCode = Invoke-RemoteBash -Script $remoteCommand
    if ($exitCode -ne 0) {
        throw "Remote status query failed with exit code $exitCode."
    }

    if (Test-ValidRemoteBackup) {
        Write-Host "Backup status: VALID kinematics: none at $RemoteBackup"
    }
    elseif (Test-RemoteBackupExists) {
        Write-Host "Backup status: INVALID (exists but not kinematics: none) at $RemoteBackup"
    }
    else {
        Write-Host "Backup status: MISSING ($RemoteBackup)"
    }
}

switch ($Action) {
    'deploySafe' { Invoke-DeploySafe }
    'backup' { Invoke-Backup }
    'stageA' { Invoke-Stage -StageFile 'printer_bench_stageA_single_x.cfg' }
    'stageB' { Invoke-Stage -StageFile 'printer_bench_stageB_4axis.cfg' }
    'rollback' { Invoke-Rollback }
    'status' { Show-Status }
}
