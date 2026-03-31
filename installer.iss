; ============================================================
; RZ Upscaller - Inno Setup Installer Script
; ============================================================
;
; Prerequisites:
;   - Install Inno Setup 6 dari https://jrsoftware.org/isinfo.php
;   - Pastikan dist\RZ Upscaller.exe sudah di-build dulu (python build.py)
;
; Cara compile:
;   1. Buka file ini di Inno Setup Compiler
;   2. Klik Build > Compile
;   3. Hasilnya di folder Output/
; ============================================================

#define MyAppName "RZ Upscaller"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "RZ Upscaller"
#define MyAppURL "https://github.com/rezars19/rz-upscaller"
#define MyAppExeName "RZ Upscaller.exe"
#define MyAppCopyright "Copyright © 2026 RZ Upscaller"

[Setup]
; AppId UNIK — berbeda dari RZ Studio & RZ Autometadata!
AppId={{D8E7F6A5-B4C3-2109-8765-432109FEDCBA}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} v{#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
AppCopyright={#MyAppCopyright}

DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes

OutputDir=Output
OutputBaseFilename=RZ_Upscaller_Setup_v{#MyAppVersion}
SetupIconFile=icon.ico

Compression=lzma2/ultra64
SolidCompression=yes
LZMAUseSeparateProcess=yes
LZMANumBlockThreads=4

WizardStyle=modern

PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog

VersionInfoVersion={#MyAppVersion}.0
VersionInfoCompany={#MyAppPublisher}
VersionInfoCopyright={#MyAppCopyright}
VersionInfoProductName={#MyAppName}
VersionInfoProductVersion={#MyAppVersion}

UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName}

MinVersion=10.0

CloseApplications=yes
RestartApplications=no
DisableReadyPage=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: checkablealone

[Files]
; Main executable
Source: "dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

; Icon & Logo
Source: "icon.ico"; DestDir: "{app}"; Flags: ignoreversion
Source: "logo.png"; DestDir: "{app}"; Flags: ignoreversion

; FFmpeg (bundled for video encoding)
Source: "ffmpeg\ffmpeg.exe"; DestDir: "{app}\ffmpeg"; Flags: ignoreversion skipifsourcedoesntexist

; RealESRGAN engine (bundled for local upscaling)
Source: "realesrgan-engine\realesrgan-ncnn-vulkan.exe"; DestDir: "{app}\realesrgan-engine"; Flags: ignoreversion skipifsourcedoesntexist
Source: "realesrgan-engine\vcomp140.dll"; DestDir: "{app}\realesrgan-engine"; Flags: ignoreversion skipifsourcedoesntexist
Source: "realesrgan-engine\vcomp140d.dll"; DestDir: "{app}\realesrgan-engine"; Flags: ignoreversion skipifsourcedoesntexist
Source: "realesrgan-engine\models\*.bin"; DestDir: "{app}\realesrgan-engine\models"; Flags: ignoreversion skipifsourcedoesntexist
Source: "realesrgan-engine\models\*.param"; DestDir: "{app}\realesrgan-engine\models"; Flags: ignoreversion skipifsourcedoesntexist

[Icons]
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\icon.ico"; Tasks: desktopicon
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\icon.ico"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"

[Registry]
Root: HKCU; Subkey: "Software\{#MyAppPublisher}\{#MyAppName}"; ValueType: string; ValueName: "Version"; ValueData: "{#MyAppVersion}"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\{#MyAppPublisher}\{#MyAppName}"; ValueType: string; ValueName: "InstallPath"; ValueData: "{app}"; Flags: uninsdeletekey

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"

[Code]
function IsAppRunning(): Boolean;
var
  ResultCode: Integer;
begin
  Result := False;
  if Exec('cmd.exe', '/C tasklist /FI "IMAGENAME eq {#MyAppExeName}" 2>NUL | find /I "{#MyAppExeName}" >NUL',
           '', SW_HIDE, ewWaitUntilTerminated, ResultCode) then
  begin
    Result := (ResultCode = 0);
  end;
end;

function CloseRunningApp(): Boolean;
var
  ResultCode: Integer;
begin
  Result := True;
  if IsAppRunning() then
  begin
    if MsgBox('{#MyAppName} sedang berjalan.' + #13#10 +
              'Tutup aplikasi untuk melanjutkan instalasi?',
              mbConfirmation, MB_YESNO) = IDYES then
    begin
      Exec('cmd.exe', '/C taskkill /F /IM {#MyAppExeName}', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
      Sleep(1000);
    end
    else
    begin
      Result := False;
    end;
  end;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  if not CloseRunningApp() then
  begin
    Result := '{#MyAppName} masih berjalan. Tutup aplikasi terlebih dahulu.';
  end;
end;

function InitializeUninstall(): Boolean;
var
  ResultCode: Integer;
begin
  Result := True;
  if IsAppRunning() then
  begin
    if MsgBox('{#MyAppName} sedang berjalan.' + #13#10 +
              'Tutup aplikasi untuk melanjutkan uninstall?',
              mbConfirmation, MB_YESNO) = IDYES then
    begin
      Exec('cmd.exe', '/C taskkill /F /IM {#MyAppExeName}', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
      Sleep(1000);
    end
    else
    begin
      Result := False;
    end;
  end;
end;
