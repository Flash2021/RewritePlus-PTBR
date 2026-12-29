; Instalador da tradução PT-BR de Rewrite+ (Steam, appid 1680000)
; Montar antes: ferramentas\faz_remendo.py (vídeos) e ferramentas\monta_instalador.py (pacote + manifesto).
; Compilar: ISCC.exe Rewrite_PTBR.iss   (/DTeste para o teste em cópia)
; Troca: SceneEN.pck (roteiro), GameexeEN.dat (nomes), 623 imagens g00 e 13 vídeos .omv (remendados no PC do jogador).
; Opcional (caixa "Restaurar cenas da versão japonesa"): 7 CGs g00 da versão japonesa (cenas_jp\ + manifesto_jp.txt).
; Os originais vão para PTBR_Traducao\original (movidos); desinstalar devolve todos.

#define AppVer "1.0"
#define Repo "RewritePlus-PTBR"

#ifdef Teste
  #define MeuId "{{3B91D6E2-0000-4A57-9C3E-1680000000AA}"
#else
  #define MeuId "{{3B91D6E2-7C14-4A57-9C3E-16800007F2B1}"
#endif

[Setup]
AppId={#MeuId}
AppName=Rewrite+ - Tradução PT-BR
AppVersion={#AppVer}
AppVerName=Rewrite+ - Tradução PT-BR {#AppVer}
AppPublisher=Flash21
DefaultDirName={code:GetGameDir}
AppendDefaultDirName=no
DirExistsWarning=no
DisableProgramGroupPage=yes
UsePreviousAppDir=no
DisableWelcomePage=no
DisableDirPage=yes
DisableReadyPage=no
UninstallFilesDir={app}\PTBR_Traducao
UninstallDisplayName=Rewrite+ - Tradução PT-BR
#ifdef Teste
PrivilegesRequired=lowest
#else
PrivilegesRequired=admin
#endif
WizardStyle=modern
WizardImageFile=imagens\wizard.bmp
WizardSmallImageFile=imagens\wizard_pequena.bmp
SetupIconFile=imagens\icone.ico
UninstallDisplayIcon={uninstallexe}
Compression=lzma2/max
SolidCompression=yes
LZMANumBlockThreads=4
DiskSpanning=no
OutputDir=saida
#ifdef Teste
OutputBaseFilename=teste
#else
OutputBaseFilename=RewritePlus_Traducao_PTBR_v{#AppVer}
#endif
ShowLanguageDialog=no

[Languages]
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Messages]
WelcomeLabel2=Este assistente vai instalar em Rewrite+ (versão Steam) a tradução para português do Brasil, feita a partir do japonês original, com o inglês de apoio.%n%nTudo em português: o roteiro inteiro de todas as rotas, os nomes, menus, opções, mapa, galeria, fichas, dicas e as legendas dos vídeos (abertura, finais e o vídeo do Yoshino).%n%nFeche o jogo antes de continuar. São precisos uns 3 GB livres no disco do jogo.
FinishedHeadingLabel=Tradução instalada!
FinishedLabel=É só abrir o jogo pela Steam: o português entra no lugar do inglês.%n%nAs conquistas da Steam e o jogo salvo não são afetados.%n%nSe a Steam restaurar os arquivos, execute este instalador de novo.
FinishedLabelNoIcons=É só abrir o jogo pela Steam: o português entra no lugar do inglês.%n%nAs conquistas da Steam e o jogo salvo não são afetados.%n%nSe a Steam restaurar os arquivos, execute este instalador de novo.
BeveledLabel=Tradução PT-BR: Flash21

[Tasks]
Name: "cenasjp"; Description: "Restaurar cenas da versão japonesa (7 CGs: Akane, Kotori e Lucia)"; GroupDescription: "Opcional:"; Flags: unchecked

[Files]
Source: "arquivos\*"; DestDir: "{app}\PTBR_Traducao\pacote\arquivos"; Flags: ignoreversion recursesubdirs createallsubdirs deleteafterinstall
Source: "videos\*.omvp"; DestDir: "{app}\PTBR_Traducao\pacote\videos"; Flags: ignoreversion deleteafterinstall
Source: "manifesto.txt"; DestDir: "{app}\PTBR_Traducao\pacote"; Flags: ignoreversion deleteafterinstall
Source: "cenas_jp\*"; DestDir: "{app}\PTBR_Traducao\pacote\cenas_jp"; Tasks: cenasjp; Flags: ignoreversion recursesubdirs createallsubdirs deleteafterinstall
Source: "manifesto_jp.txt"; DestDir: "{tmp}"; Flags: dontcopy
Source: "motor\AplicaPTBR.exe"; DestDir: "{app}\PTBR_Traducao"; Flags: ignoreversion
Source: "imagens\creditos.bmp"; DestDir: "{tmp}"; Flags: dontcopy
Source: "motor\AplicaPTBR.exe"; DestDir: "{tmp}"; DestName: "confere.exe"; Flags: dontcopy
Source: "manifesto.txt"; DestDir: "{tmp}"; DestName: "manifesto.txt"; Flags: dontcopy
Source: "LEIAME.txt"; DestDir: "{app}\PTBR_Traducao"; Flags: ignoreversion isreadme

[UninstallDelete]
Type: filesandordirs; Name: "{app}\PTBR_Traducao"

[Code]
const
  GAMEDIR = 'Rewrite+';
  GAMEEXE = 'SiglusEngine_SteamEN.exe';

var
  ExePage: TInputFileWizardPage;
  StatusLabel: TNewStaticText;
  Pronto: Boolean;

function JogoEm(Dir: String): Boolean;
begin
  Result := FileExists(AddBackslash(Dir) + GAMEEXE) and
            FileExists(AddBackslash(Dir) + 'SceneEN.pck') and
            FileExists(AddBackslash(Dir) + 'GameexeEN.dat') and
            DirExists(AddBackslash(Dir) + 'g00') and DirExists(AddBackslash(Dir) + 'mov');
end;

function SteamLibDir(Lib: String): String;
begin
  Result := AddBackslash(Lib) + 'steamapps\common\' + GAMEDIR;
end;

// procura nas bibliotecas da Steam e em caminhos comuns de todas as unidades
function BuscaJogo: String;
var
  Steam, Line, P: String;
  Lines: TArrayOfString;
  I, A, B: Integer;
  L: Char;
begin
  Result := '';
  if not RegQueryStringValue(HKCU, 'Software\Valve\Steam', 'SteamPath', Steam) then
    if not RegQueryStringValue(HKLM, 'SOFTWARE\WOW6432Node\Valve\Steam', 'InstallPath', Steam) then
      Steam := '';
  StringChangeEx(Steam, '/', '\', True);
  if (Steam <> '') and JogoEm(SteamLibDir(Steam)) then begin
    Result := SteamLibDir(Steam); exit;
  end;
  if (Steam <> '') and LoadStringsFromFile(AddBackslash(Steam) + 'steamapps\libraryfolders.vdf', Lines) then
    for I := 0 to GetArrayLength(Lines) - 1 do begin
      Line := Trim(Lines[I]);
      if Pos('"path"', Line) = 1 then begin
        P := Copy(Line, 7, Length(Line));
        A := Pos('"', P);
        if A > 0 then begin
          P := Copy(P, A + 1, Length(P));
          B := Pos('"', P);
          if B > 0 then begin
            P := Copy(P, 1, B - 1);
            StringChangeEx(P, '\\', '\', True);
            if JogoEm(SteamLibDir(P)) then begin
              Result := SteamLibDir(P); exit;
            end;
          end;
        end;
      end;
    end;
  for I := Ord('C') to Ord('Z') do begin
    L := Chr(I);
    if not DirExists(L + ':\') then continue;
    if JogoEm(SteamLibDir(L + ':\Program Files (x86)\Steam')) then Result := SteamLibDir(L + ':\Program Files (x86)\Steam')
    else if JogoEm(SteamLibDir(L + ':\Program Files\Steam')) then Result := SteamLibDir(L + ':\Program Files\Steam')
    else if JogoEm(SteamLibDir(L + ':\SteamLibrary')) then Result := SteamLibDir(L + ':\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Steam')) then Result := SteamLibDir(L + ':\Steam')
    else if JogoEm(SteamLibDir(L + ':\Games\SteamLibrary')) then Result := SteamLibDir(L + ':\Games\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Games\Steam')) then Result := SteamLibDir(L + ':\Games\Steam')
    else if JogoEm(SteamLibDir(L + ':\Jogos\SteamLibrary')) then Result := SteamLibDir(L + ':\Jogos\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Jogos\Steam')) then Result := SteamLibDir(L + ':\Jogos\Steam');
    if Result <> '' then exit;
  end;
end;

function GetGameDir(Param: String): String;
begin
  Result := BuscaJogo;
  if Result = '' then Result := ExpandConstant('{commonpf32}\Steam\steamapps\common\') + GAMEDIR;
end;

procedure AtualizaStatus(Achou: Boolean);
begin
  if Achou then
    StatusLabel.Caption := 'Jogo encontrado automaticamente. Confira o caminho acima e clique em Avançar.'
  else
    StatusLabel.Caption := 'Não encontrei o jogo automaticamente. Clique em Procurar e selecione o "' + GAMEEXE + '".';
end;

procedure BuscaClick(Sender: TObject);
var
  D: String;
begin
  StatusLabel.Caption := 'Procurando...';
  D := BuscaJogo;
  if D <> '' then ExePage.Values[0] := AddBackslash(D) + GAMEEXE;
  AtualizaStatus(D <> '');
end;

procedure FaixaCreditos(Pagina: TNewNotebookPage; Texto: TNewStaticText);
var
  Img: TBitmapImage;
begin
  Img := TBitmapImage.Create(WizardForm);
  Img.Parent := Pagina;
  Img.Stretch := True;
  Img.Left := Texto.Left;
  Img.Width := Texto.Width;
  Img.Height := Img.Width * 120 div 760;
  Img.Top := Pagina.Height - Img.Height - ScaleY(14);
  Img.Bitmap.LoadFromFile(ExpandConstant('{tmp}\creditos.bmp'));
  if Texto.Top + Texto.Height > Img.Top - ScaleY(6) then
    Texto.Height := Img.Top - ScaleY(6) - Texto.Top;
end;

procedure AbreApoio(Sender: TObject);
var
  Err: Integer;
begin
  ShellExecAsOriginalUser('open', 'https://livepix.gg/flash21', '', '', SW_SHOWNORMAL, ewNoWait, Err);
end;

procedure AbreRepo(Sender: TObject);
var
  Err: Integer;
begin
  ShellExecAsOriginalUser('open', 'https://github.com/Flash2021/{#Repo}', '', '', SW_SHOWNORMAL, ewNoWait, Err);
end;

function CriaLink(Y: Integer; Texto: String): TNewStaticText;
begin
  Result := TNewStaticText.Create(WizardForm);
  Result.Parent := WizardForm.FinishedPage;
  Result.Left := WizardForm.FinishedLabel.Left;
  Result.Top := Y;
  Result.Caption := Texto;
  Result.Font.Color := clBlue;
  Result.Font.Style := [fsUnderline];
  Result.Cursor := crHand;
end;

procedure LinksApoio;
var
  Y: Integer;
  L: TNewStaticText;
begin
  { logo acima da faixa de créditos (mesma conta de FaixaCreditos) }
  Y := WizardForm.FinishedPage.Height - (WizardForm.FinishedLabel.Width * 120 div 760) - ScaleY(14) - ScaleY(8) - ScaleY(34);
  L := CriaLink(Y, 'Apoie o tradutor (opcional): livepix.gg/flash21');
  L.OnClick := @AbreApoio;
  L := CriaLink(Y + ScaleY(17), 'Arquivos da tradução no GitHub');
  L.OnClick := @AbreRepo;
  if WizardForm.FinishedLabel.Top + WizardForm.FinishedLabel.Height > Y - ScaleY(6) then
    WizardForm.FinishedLabel.Height := Y - ScaleY(6) - WizardForm.FinishedLabel.Top;
end;

procedure InitializeWizard;
var
  D: String;
  Btn: TNewButton;
begin
  ExtractTemporaryFile('creditos.bmp');
  FaixaCreditos(WizardForm.WelcomePage, WizardForm.WelcomeLabel2);
  FaixaCreditos(WizardForm.FinishedPage, WizardForm.FinishedLabel);
  LinksApoio;
  WizardForm.BeveledLabel.Font.Color := $8C3A22;
  WizardForm.BeveledLabel.Font.Style := [fsBold];
  ExePage := CreateInputFilePage(wpWelcome, 'Localizar o jogo',
    'Selecione o executável de Rewrite+.',
    'Selecione o arquivo "' + GAMEEXE + '" que fica na pasta do jogo.' + #13#10 +
    'Na Steam: clique com o botão direito no jogo > Gerenciar > Ver arquivos locais.');
  ExePage.Add('Executável do jogo:', 'Rewrite+|' + GAMEEXE + '|Executáveis (*.exe)|*.exe', '.exe');
  Btn := TNewButton.Create(ExePage);
  Btn.Parent := ExePage.Surface;
  Btn.Caption := 'Busca automática';
  Btn.Width := ScaleX(140);
  Btn.Height := WizardForm.NextButton.Height;
  Btn.Top := ExePage.Edits[0].Top + ExePage.Edits[0].Height + ScaleY(12);
  Btn.Left := 0;
  Btn.OnClick := @BuscaClick;
  StatusLabel := TNewStaticText.Create(ExePage);
  StatusLabel.Parent := ExePage.Surface;
  StatusLabel.Top := Btn.Top + Btn.Height + ScaleY(10);
  StatusLabel.Left := 0;
  StatusLabel.Width := ExePage.SurfaceWidth;
  StatusLabel.AutoSize := False;
  StatusLabel.WordWrap := True;
  StatusLabel.Height := ScaleY(40);
  D := WizardForm.DirEdit.Text;          // /DIR= da linha de comando, ou o padrão (busca automática)
  if not JogoEm(D) then D := BuscaJogo;
  if D <> '' then ExePage.Values[0] := AddBackslash(D) + GAMEEXE;
  AtualizaStatus(D <> '');
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  Exe: String;
begin
  Result := True;
  if CurPageID = ExePage.ID then begin
    Exe := Trim(ExePage.Values[0]);
    if (Exe = '') or not FileExists(Exe) then begin
      MsgBox('Selecione o arquivo "' + GAMEEXE + '".', mbError, MB_OK);
      Result := False;
    end else if CompareText(ExtractFileName(Exe), GAMEEXE) <> 0 then begin
      MsgBox('O arquivo escolhido não é o "' + GAMEEXE + '".' + #13#10 +
             'Selecione o executável que fica na pasta do jogo.', mbError, MB_OK);
      Result := False;
    end else if not JogoEm(ExtractFileDir(Exe)) then begin
      MsgBox('Não encontrei os arquivos do jogo (SceneEN.pck, GameexeEN.dat e as pastas g00 e mov) na pasta do executável escolhido.', mbError, MB_OK);
      Result := False;
    end else
      WizardForm.DirEdit.Text := ExtractFileDir(Exe);
  end;
end;

// D = pasta onde o AplicaPTBR deixou ultimo_erro.txt
function LeErro(D: String): String;
var
  S: AnsiString;
begin
  Result := '';
  if LoadStringFromFile(AddBackslash(D) + 'ultimo_erro.txt', S) then Result := Trim(UTF8Decode(S));
end;

function MsgCodigo(R: Integer; G: String): String;
begin
  case R of
    2: Result := 'O arquivo "' + LeErro(G) + '" não é da versão para a qual a tradução foi feita' +
                 ' (o jogo pode ter sido atualizado ou ter outra modificação).' + #13#10#13#10 +
                 'Nada foi alterado. Na Steam, use "Verificar integridade dos arquivos" e execute o instalador de novo.' +
                 ' Se o erro continuar, o jogo foi atualizado e a tradução precisa ser ajustada.';
    3: Result := 'Não consegui abrir os arquivos do jogo para gravar (o jogo está aberto?). Feche o jogo e tente de novo. Nada foi alterado.';
    4: Result := 'Falta espaço no disco do jogo (são precisos uns ' + LeErro(G) + ' livres). Nada foi alterado.';
  else
    Result := 'Não foi possível gravar a tradução, e os arquivos do jogo voltaram ao original (código ' + IntToStr(R) + ').' + #13#10 +
              'Veja PTBR_Traducao\instalacao_log.txt na pasta do jogo.';
  end;
end;

// caixa marcada: junta as linhas das cenas japonesas ao manifesto (M)
procedure JuntaCenasJP(M: String);
var
  S: AnsiString;
begin
  if not WizardIsTaskSelected('cenasjp') then exit;
  ExtractTemporaryFile('manifesto_jp.txt');
  if LoadStringFromFile(ExpandConstant('{tmp}\manifesto_jp.txt'), S) then
    SaveStringToFile(M, #13#10 + S, True);
end;

// caixa desmarcada: se uma instalação anterior trocou as cenas, devolve as da Steam
procedure DevolveCenasSteam(G: String);
var
  N: TArrayOfString;
  I: Integer;
  A, O: String;
begin
  if WizardIsTaskSelected('cenasjp') then exit;
  N := ['FGAK04A', 'FGAK04B', 'FGKT05', 'FGLC02A', 'FGLC02B', 'FGLC02C', 'mn_ex_cm_tm_item_fglc02a'];
  for I := 0 to GetArrayLength(N) - 1 do begin
    A := G + 'g00\' + N[I] + '.g00';
    O := G + 'PTBR_Traducao\original\g00\' + N[I] + '.g00';
    if FileExists(O) then begin
      DeleteFile(A);
      RenameFile(O, A);
    end;
  end;
end;

// confere tudo ANTES de extrair qualquer arquivo: versão de cada arquivo, jogo fechado e espaço em disco
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  R: Integer;
  T: String;
begin
  Result := '';
  if not JogoEm(WizardDirValue) then begin
    Result := 'Não encontrei o Rewrite+ na pasta escolhida. Nada foi alterado.';
    exit;
  end;
  ExtractTemporaryFile('confere.exe');
  ExtractTemporaryFile('manifesto.txt');
  T := ExpandConstant('{tmp}');
  JuntaCenasJP(T + '\manifesto.txt');
  if not Exec(T + '\confere.exe', 'confere ' + AddQuotes(RemoveBackslash(WizardDirValue)) + ' ' + AddQuotes(T),
              '', SW_SHOW, ewWaitUntilTerminated, R) then R := 9;
  if R <> 0 then Result := MsgCodigo(R, T);
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  G: String;
  R: Integer;
begin
  if CurStep <> ssPostInstall then exit;
  G := ExpandConstant('{app}\');
  WizardForm.StatusLabel.Caption := 'Aplicando a tradução (roteiro, imagens e vídeos)...';
  WizardForm.FilenameLabel.Caption := '';
  JuntaCenasJP(G + 'PTBR_Traducao\pacote\manifesto.txt');
  DevolveCenasSteam(G);
  repeat
    if not Exec(G + 'PTBR_Traducao\AplicaPTBR.exe', 'instala ' + AddQuotes(RemoveBackslash(G)) + ' ' + AddQuotes(G + 'PTBR_Traducao\pacote'),
                '', SW_SHOW, ewWaitUntilTerminated, R) then R := 9;
    if R = 0 then break;
  until SuppressibleMsgBox(MsgCodigo(R, G + 'PTBR_Traducao'), mbError, MB_RETRYCANCEL, IDCANCEL) <> IDRETRY;
  Pronto := R = 0;
  if not Pronto then begin
    WizardForm.FinishedHeadingLabel.Caption := 'A tradução não foi instalada';
    WizardForm.FinishedLabel.Caption := 'Os arquivos do jogo continuam como estavam. Feche o jogo, confira o espaço em disco e execute o instalador de novo.';
  end;
end;

// a caixa do LEIAME cobria a faixa de créditos
procedure CurPageChanged(CurPageID: Integer);
begin
  if CurPageID = wpFinished then WizardForm.RunList.Height := ScaleY(24);
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  G: String;
  R: Integer;
begin
  if CurUninstallStep <> usUninstall then exit;
  G := ExpandConstant('{app}\');
  if not FileExists(G + 'PTBR_Traducao\AplicaPTBR.exe') then exit;
  repeat
    if not Exec(G + 'PTBR_Traducao\AplicaPTBR.exe', 'desinstala ' + AddQuotes(RemoveBackslash(G)), '', SW_SHOW, ewWaitUntilTerminated, R) then R := 9;
    if R = 0 then exit;
  until SuppressibleMsgBox('Não foi possível restaurar todos os arquivos do jogo (talvez ele esteja aberto).' + #13#10#13#10 +
              'Feche o jogo e clique em Repetir. Se cancelar, use na Steam "Verificar integridade dos arquivos".',
              mbError, MB_RETRYCANCEL, IDCANCEL) <> IDRETRY;
  Abort;
end;
