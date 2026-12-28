; Inno Setup script for IP Lookup Utility (needs Inno Setup 7).
; Run build_setup.py, which passes in the version from "IP Lookup Utility.py".

#ifndef AppVersion
  #error AppVersion is not set. Run build_setup.py instead of compiling this file directly.
#endif

#define AppName "IP Lookup Utility"
#define AppExe "IP Lookup Utility.exe"
#define AppUrl "https://github.com/CwGmZ971/IP-Lookup-Utility"

[Setup]
; Never change AppId: it is how Windows knows a new version replaces the old one.
AppId={{0ED78847-E994-4320-9B9A-4A4B9AAD7922}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=CwGmZ971
AppPublisherURL={#AppUrl}
AppSupportURL={#AppUrl}/issues
AppUpdatesURL={#AppUrl}/releases
VersionInfoVersion={#AppVersion}
SetupArchitecture=x64
DefaultDirName={autopf}\{#AppName}
DisableProgramGroupPage=yes
LicenseFile=LICENSE
SetupIconFile=Icon\LOGO.ico
UninstallDisplayIcon={app}\{#AppExe}
WizardStyle=modern
OutputDir=dist
OutputBaseFilename=IPLookupSetup

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[InstallDelete]
; Clear the previous version's bundled libraries so stale files don't pile up.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\{#AppName}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "LICENSE"; DestDir: "{app}"; DestName: "LICENSE.txt"; Flags: ignoreversion

[Icons]
; WorkingDir matters: the app loads LOGO.ico from its working directory.
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent

[Code]
const
  OldKey = 'Software\Microsoft\Windows\CurrentVersion\Uninstall\IP Lookup Utility';

{ Versions up to 2.5.0 used an NSIS installer that Inno Setup knows nothing
  about. Remove that copy first so people don't end up with two. }
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Uninstaller: String;
  ResultCode: Integer;
begin
  Result := '';
  if not RegQueryStringValue(HKLM32, OldKey, 'UninstallString', Uninstaller) then
    if not RegQueryStringValue(HKCU, OldKey, 'UninstallString', Uninstaller) then
      Exit;

  Uninstaller := RemoveQuotes(Uninstaller);
  if not FileExists(Uninstaller) then
    Exit;

  { _?= makes the NSIS uninstaller run in place, so we can wait for it. It must
    be the last parameter and must not be quoted, even with spaces in the path. }
  if (not Exec(Uninstaller, '/S _?=' + ExtractFileDir(Uninstaller), '',
               SW_HIDE, ewWaitUntilTerminated, ResultCode)) or (ResultCode <> 0) then
  begin
    Result := 'The previous version could not be removed. Close IP Lookup Utility, ' +
              'uninstall it from Windows Settings, then run this setup again.';
    Exit;
  end;

  { Running in place means it can't delete itself. }
  DeleteFile(Uninstaller);
  RemoveDir(ExtractFileDir(Uninstaller));
end;
