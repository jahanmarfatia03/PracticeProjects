$WshShell = New-Object -comObject WScript.Shell

# Paths
# Paths
$SilentTarget = "C:\Users\marfa\Documents\AntiGrav\PracticeProjects\Project4\silent_launcher.vbs"
$InteractiveTarget = "C:\Users\marfa\Documents\AntiGrav\PracticeProjects\Project4\interactive_launcher.vbs"
$WorkingDir = "C:\Users\marfa\Documents\AntiGrav\PracticeProjects\Project4"
$IconLocation = "C:\Windows\System32\shell32.dll,241" # 241 is typically a generic icon, decent default
# Icon 241 in shell32.dll is often a screen/monitor icon in recent Windows versions.

# 1. Desktop Shortcut
$DesktopPath = [Environment]::GetFolderPath("Desktop")
$ShortcutFile = "$DesktopPath\Hardware Monitor App.lnk"
$Shortcut = $WshShell.CreateShortcut($ShortcutFile)
$Shortcut.TargetPath = $InteractiveTarget
$Shortcut.WorkingDirectory = $WorkingDir
$Shortcut.IconLocation = $IconLocation
$Shortcut.Description = "Launches Hardware Monitor Backend"
$Shortcut.Save()
Write-Host "Created Desktop Shortcut at: $ShortcutFile"

# 2. Startup Shortcut (Auto-Run)
$StartupPath = [Environment]::GetFolderPath("Startup") 
$StartupFile = "$StartupPath\HardwareMonitorAutoStart.lnk"
$StartupShortcut = $WshShell.CreateShortcut($StartupFile)
$StartupShortcut.TargetPath = $SilentTarget
$StartupShortcut.WorkingDirectory = $WorkingDir
$StartupShortcut.IconLocation = $IconLocation
$StartupShortcut.Description = "Auto-starts Hardware Monitor for Data Collection"
$StartupShortcut.Save()
Write-Host "Created Startup Shortcut at: $StartupFile"
