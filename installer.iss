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
; Writes a log to the user's Temp folder (Setup Log <date> #<number>.txt).
SetupLogging=yes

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
  { Must match AppId above, followed by _is1. }
  NewKey = 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{0ED78847-E994-4320-9B9A-4A4B9AAD7922}_is1';
  { Versions up to 2.5.0 used an NSIS installer, which registered itself here. }
  OldKey = 'Software\Microsoft\Windows\CurrentVersion\Uninstall\IP Lookup Utility';

{ Ask before reinstalling the same version or going back to an older one. }
function InitializeSetup(): Boolean;
var
  Installed: String;
  InstalledVer, ThisVer: Int64;
  Order: Integer;
begin
  Result := True;
  if WizardSilent then
    Exit;
  if not RegQueryStringValue(HKLM, NewKey, 'DisplayVersion', Installed) then
    Exit;
  if not (StrToVersion(Installed, InstalledVer) and StrToVersion('{#AppVersion}', ThisVer)) then
    Exit;

  Order := ComparePackedVersion(ThisVer, InstalledVer);
  if Order = 0 then
    Result := MsgBox('{#AppName} ' + Installed + ' is already installed.' + #13#10#13#10 +
                     'Do you want to reinstall it?', mbConfirmation, MB_YESNO) = IDYES
  else if Order < 0 then
    Result := MsgBox('A newer version of {#AppName} (' + Installed + ') is already installed.' + #13#10#13#10 +
                     'Do you want to replace it with version {#AppVersion}?',
                     mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES;
end;

{ Find the old uninstaller. It may be registered under this account, another
  account (if a different admin approved the install), or the whole machine. }
function FindOldUninstaller(): String;
var
  Users: TArrayOfString;
  I: Integer;
begin
  Result := '';
  if RegQueryStringValue(HKCU, OldKey, 'UninstallString', Result) then
  begin
    Result := RemoveQuotes(Result);
    if FileExists(Result) then Exit;
  end;
  if RegQueryStringValue(HKLM32, OldKey, 'UninstallString', Result) then
  begin
    Result := RemoveQuotes(Result);
    if FileExists(Result) then Exit;
  end;
  if RegGetSubkeyNames(HKU, '', Users) then
    for I := 0 to GetArrayLength(Users) - 1 do
      if RegQueryStringValue(HKU, Users[I] + '\' + OldKey, 'UninstallString', Result) then
      begin
        Result := RemoveQuotes(Result);
        if FileExists(Result) then Exit;
      end;
  { Not registered: try the folder it used by default. }
  Result := ExpandConstant('{commonpf32}\{#AppName}\uninstall.exe');
  if not FileExists(Result) then
    Result := '';
end;

{ Windows won't open a running program for writing. }
function IsRunning(const FileName: String): Boolean;
var
  Stream: TFileStream;
begin
  Result := False;
  if not FileExists(FileName) then
    Exit;
  try
    Stream := TFileStream.Create(FileName, $0012); { read/write, exclusive }
    Stream.Free;
  except
    Result := True;
  end;
end;

{ Remove entries and shortcuts that point at the old copy. }
procedure CleanOldTraces();
var
  Users: TArrayOfString;
  I: Integer;
  Menu: String;
begin
  RegDeleteKeyIncludingSubkeys(HKCU, OldKey);
  RegDeleteKeyIncludingSubkeys(HKLM32, OldKey);
  if RegGetSubkeyNames(HKU, '', Users) then
    for I := 0 to GetArrayLength(Users) - 1 do
      RegDeleteKeyIncludingSubkeys(HKU, Users[I] + '\' + OldKey);

  for I := 0 to 1 do
  begin
    if I = 0 then
      Menu := ExpandConstant('{userprograms}\{#AppName}')
    else
      Menu := ExpandConstant('{commonprograms}\{#AppName}');
    DeleteFile(Menu + '\IP Lookup Utility.lnk');
    DeleteFile(Menu + '\IP Lookup Utility Website.lnk');
    DeleteFile(Menu + '\Uninstall IP Lookup Utility.lnk');
    RemoveDir(Menu);
  end;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Uninstaller, Dir: String;
  ResultCode: Integer;
begin
  Result := '';
  Uninstaller := FindOldUninstaller();
  if Uninstaller = '' then
  begin
    Log('Old NSIS version: not found.');
    CleanOldTraces();
    Exit;
  end;

  Dir := ExtractFileDir(Uninstaller);
  Log('Old NSIS version: found in ' + Dir);

  while IsRunning(Dir + '\IP Lookup Utility.exe') or IsRunning(Dir + '\IP_Lookup_Utility.exe') do
    if SuppressibleMsgBox('The old version of {#AppName} is open. Close it, then click Retry.',
                          mbError, MB_RETRYCANCEL, IDCANCEL) <> IDRETRY then
    begin
      Result := 'The old version of {#AppName} is still open. Close it, then run this setup again.';
      Exit;
    end;

  { _?= makes the NSIS uninstaller run in place, so we can wait for it. It must
    be the last parameter and must not be quoted, even with spaces in the path. }
  if Exec(Uninstaller, '/S _?=' + Dir, '', SW_HIDE, ewWaitUntilTerminated, ResultCode) then
    Log('Old NSIS version: uninstaller exit code ' + IntToStr(ResultCode))
  else
    Log('Old NSIS version: uninstaller failed to start: ' + SysErrorMessage(ResultCode));

  { It reports success even when files are left behind, so clear up whatever
    remains. Only names the app installed are touched, in case the user chose a
    folder that holds other things. }
  DelTree(Dir + '\_internal', True, True, True);
  DeleteFile(Dir + '\Icon\LOGO.ico');
  RemoveDir(Dir + '\Icon');
  DeleteFile(Dir + '\IP Lookup Utility.exe');
  DeleteFile(Dir + '\IP_Lookup_Utility.exe');
  DeleteFile(Dir + '\IP Lookup Utility website.url');
  DeleteFile(Dir + '\LICENSE');
  DeleteFile(Dir + '\LICENSE.txt');
  DeleteFile(Dir + '\README.md');
  DeleteFile(Uninstaller);
  RemoveDir(Dir);

  if FileExists(Dir + '\IP Lookup Utility.exe') or FileExists(Dir + '\IP_Lookup_Utility.exe')
     or DirExists(Dir + '\_internal') then
  begin
    Log('Old NSIS version: files are still there.');
    Result := 'The old version could not be fully removed. Delete this folder, then run this setup again:' + #13#10#13#10 +
              Dir;
    Exit;
  end;

  CleanOldTraces();
  Log('Old NSIS version: removed.');
end;
