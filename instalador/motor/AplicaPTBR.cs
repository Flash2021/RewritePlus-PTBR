// Aplica / remove a tradução PT-BR do Rewrite+ (chamado pelo instalador Inno Setup).
// Compilar (na pasta instalador\): C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /nologo /optimize /platform:x64 /win32icon:imagens\icone.ico /out:motor\AplicaPTBR.exe motor\AplicaPTBR.cs
//   AplicaPTBR.exe instala   "<pasta do jogo>" "<pasta do pacote>"
//   AplicaPTBR.exe desinstala "<pasta do jogo>"
//   AplicaPTBR.exe confere   "<pasta do jogo>" "<pasta com o manifesto>"   (só confere versão, jogo fechado e espaço; não grava nada)
// manifesto.txt: TIPO|caminho|sha1_original|sha1_ptbr|fonte   (C = copia arquivo, P = remendo de vídeo .omvp)
// Os originais vão para <jogo>\PTBR_Traducao\original\ (movidos, sem cópia) e voltam na desinstalação.
// Códigos de saída: 0 ok, 2 arquivo de outra versão, 3 jogo aberto, 4 sem espaço, 5 erro ao gravar (tudo desfeito), 9 uso errado.
using System;
using System.Collections.Generic;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using System.Threading;
using System.Windows.Forms;
using System.Drawing;

class Item {
    public string Tipo, Rel, ShaO, ShaP, Fonte;
}

class AplicaPTBR {
    static string Jogo, Pacote, Guarda, LogPath, Saida; static bool SoConfere;
    static StringBuilder Log = new StringBuilder();
    static Form Janela; static Label Rotulo; static ProgressBar Barra;
    static volatile int Codigo = 9;
    static volatile string Mensagem = "";

    static void L(string s) { lock (Log) Log.AppendLine(DateTime.Now.ToString("HH:mm:ss ") + s); }

    static string Sha(string f) {
        if (!File.Exists(f)) return "-";
        using (var s = new FileStream(f, FileMode.Open, FileAccess.Read, FileShare.Read, 1 << 20))
        using (var h = SHA1.Create()) {
            var b = h.ComputeHash(s); var sb = new StringBuilder();
            foreach (var x in b) sb.Append(x.ToString("x2"));
            return sb.ToString();
        }
    }

    static List<Item> LeManifesto(string f) {
        var r = new List<Item>();
        foreach (var l in File.ReadAllLines(f, Encoding.UTF8)) {
            if (l.Trim() == "" || l.StartsWith("#")) continue;
            var p = l.Split('|');
            r.Add(new Item { Tipo = p[0], Rel = p[1], ShaO = p[2], ShaP = p[3], Fonte = p.Length > 4 ? p[4] : "" });
        }
        return r;
    }

    static void Status(string s, int v, int max) {
        try {
            Janela.BeginInvoke((MethodInvoker)delegate {
                Rotulo.Text = s; Barra.Maximum = Math.Max(1, max); Barra.Value = Math.Min(v, Barra.Maximum);
            });
        } catch { }
    }

    static bool PodeGravar(string f) {
        if (!File.Exists(f)) return true;
        try { using (new FileStream(f, FileMode.Open, FileAccess.ReadWrite, FileShare.None)) { } return true; }
        catch (Exception e) { L("travado: " + f + ": " + e.Message); return false; }
    }

    static void AplicaRemendo(string orig, string remendo, string saida) {
        using (var o = new FileStream(orig, FileMode.Open, FileAccess.Read, FileShare.Read, 1 << 20))
        using (var r = new BinaryReader(new FileStream(remendo, FileMode.Open, FileAccess.Read, FileShare.Read, 1 << 20)))
        using (var w = new FileStream(saida, FileMode.Create, FileAccess.Write, FileShare.None, 1 << 20)) {
            if (Encoding.ASCII.GetString(r.ReadBytes(4)) != "OMVP") throw new Exception("remendo inválido");
            r.ReadUInt32(); long tam = r.ReadInt64();
            var buf = new byte[1 << 20];
            while (true) {
                int t = r.ReadByte();
                if (t == 2) break;
                if (t == 0) {
                    long a = r.ReadInt64(), n = r.ReadInt64();
                    o.Position = a;
                    while (n > 0) {
                        int k = o.Read(buf, 0, (int)Math.Min(buf.Length, n));
                        if (k <= 0) throw new Exception("original curto");
                        w.Write(buf, 0, k); n -= k;
                    }
                } else if (t == 1) {
                    long n = r.ReadInt64();
                    while (n > 0) {
                        int k = r.Read(buf, 0, (int)Math.Min(buf.Length, n));
                        if (k <= 0) throw new Exception("remendo curto");
                        w.Write(buf, 0, k); n -= k;
                    }
                } else throw new Exception("remendo inválido (op)");
            }
            if (w.Length != tam) throw new Exception("tamanho final errado");
        }
    }

    static void Move(string de, string para) {
        Directory.CreateDirectory(Path.GetDirectoryName(para));
        if (File.Exists(para)) File.Delete(para);
        File.Move(de, para);
    }

    static void Instala() {
        var itens = LeManifesto(Path.Combine(Pacote, "manifesto.txt"));
        // 1) conferir tudo antes de mexer
        // tradução de versão anterior já instalada: o arquivo dela pode ser trocado (o original está guardado)
        var antigo = new Dictionary<string, string>();
        string manAnt = Path.Combine(Jogo, "PTBR_Traducao", "manifesto.txt");
        if (File.Exists(manAnt)) foreach (var x in LeManifesto(manAnt)) antigo[x.Rel] = x.ShaP;
        var fazer = new List<Item>(); var refazer = new HashSet<string>(); long precisa = 0; int i = 0;
        foreach (var it in itens) {
            Status("Conferindo os arquivos do jogo... (" + (++i) + " de " + itens.Count + ")", i, itens.Count);
            string alvo = Path.Combine(Jogo, it.Rel), guarda = Path.Combine(Guarda, it.Rel);
            if (!PodeGravar(alvo)) { Mensagem = it.Rel; Codigo = 3; return; }   // jogo aberto
            string s = Sha(alvo);
            bool guardado = Sha(guarda) == it.ShaO;
            if (s == it.ShaP && guardado) continue;          // já traduzido
            if (s != it.ShaO) {
                string sa;
                if (guardado && antigo.TryGetValue(it.Rel, out sa) && sa == s) refazer.Add(it.Rel);
                else { L("versão diferente: " + it.Rel + " sha " + s); Mensagem = it.Rel; Codigo = 2; return; }
            }
            if (!PodeGravar(alvo)) { Mensagem = it.Rel; Codigo = 3; return; }
            fazer.Add(it);
            string fonte = Path.Combine(Pacote, it.Fonte);
            precisa += it.Tipo == "P" || !File.Exists(fonte) ? new FileInfo(alvo).Length + (it.Tipo == "P" ? (64 << 20) : 0) : new FileInfo(fonte).Length;
        }
        long livre = new DriveInfo(Path.GetPathRoot(Path.GetFullPath(Jogo))).AvailableFreeSpace;
        L("a fazer " + fazer.Count + ", precisa " + (precisa >> 20) + " MB, livre " + (livre >> 20) + " MB");
        if (SoConfere) precisa += 1100L << 20;      // o pacote ainda vai ser extraído na pasta do jogo
        if (livre < precisa + (200L << 20)) { Mensagem = ((precisa + (200L << 20)) >> 20) + " MB"; Codigo = 4; return; }
        if (SoConfere) { Codigo = 0; return; }
        // 2) gravar, guardando o original; qualquer erro desfaz tudo
        var feitos = new List<Item>(); i = 0;
        try {
            foreach (var it in fazer) {
                Status("Gravando a tradução... " + it.Rel + " (" + (++i) + " de " + fazer.Count + ")", i, fazer.Count);
                string alvo = Path.Combine(Jogo, it.Rel), guarda = Path.Combine(Guarda, it.Rel), tmp = alvo + ".ptbr_tmp";
                if (refazer.Contains(it.Rel)) Move(alvo, alvo + ".ptbr_old");
                else Move(alvo, guarda);
                feitos.Add(it);
                if (it.Tipo == "P") AplicaRemendo(guarda, Path.Combine(Pacote, it.Fonte), tmp);
                else File.Copy(Path.Combine(Pacote, it.Fonte), tmp, true);
                string s = Sha(tmp);
                if (s != it.ShaP) throw new Exception("conferência falhou: " + it.Rel + " " + s);
                File.Move(tmp, alvo);
            }
        } catch (Exception e) {
            L("ERRO: " + e.ToString());
            Status("Erro ao gravar. Devolvendo os arquivos originais...", 0, 1);
            foreach (var it in feitos) {
                string alvo = Path.Combine(Jogo, it.Rel), guarda = Path.Combine(Guarda, it.Rel);
                try { if (File.Exists(alvo + ".ptbr_tmp")) File.Delete(alvo + ".ptbr_tmp"); } catch { }
                try {
                    if (File.Exists(alvo)) File.Delete(alvo);
                    if (refazer.Contains(it.Rel)) Move(alvo + ".ptbr_old", alvo); else Move(guarda, alvo);
                } catch (Exception e2) { L("ERRO ao devolver " + it.Rel + ": " + e2.Message); }
            }
            Codigo = 5; return;
        }
        foreach (var r in refazer) try { File.Delete(Path.Combine(Jogo, r) + ".ptbr_old"); } catch { }
        File.Copy(Path.Combine(Pacote, "manifesto.txt"), Path.Combine(Jogo, "PTBR_Traducao", "manifesto.txt"), true);
        L("instalado: " + fazer.Count + " arquivos gravados, " + (itens.Count - fazer.Count) + " já estavam traduzidos");
        Codigo = 0;
    }

    static void Desinstala() {
        string man = Path.Combine(Jogo, "PTBR_Traducao", "manifesto.txt");
        if (!File.Exists(man)) { Codigo = 0; return; }
        var itens = LeManifesto(man);
        foreach (var it in itens)
            if (!PodeGravar(Path.Combine(Jogo, it.Rel))) { Mensagem = it.Rel; Codigo = 3; return; }
        int i = 0, falhas = 0;
        foreach (var it in itens) {
            Status("Devolvendo os arquivos originais... (" + (++i) + " de " + itens.Count + ")", i, itens.Count);
            string alvo = Path.Combine(Jogo, it.Rel), guarda = Path.Combine(Guarda, it.Rel);
            try {
                string s = Sha(alvo);
                if (s == it.ShaO) { if (File.Exists(guarda)) File.Delete(guarda); continue; }
                if (s != it.ShaP && s != "-") { L("trocado por outro (atualização?), fica: " + it.Rel); continue; }
                if (Sha(guarda) != it.ShaO) { L("original guardado não confere: " + it.Rel); falhas++; continue; }
                if (File.Exists(alvo)) File.Delete(alvo);
                File.Move(guarda, alvo);
            } catch (Exception e) { L("ERRO " + it.Rel + ": " + e.Message); falhas++; }
        }
        L("desinstalado, falhas " + falhas);
        Codigo = falhas == 0 ? 0 : 5;
    }

    [STAThread]
    static int Main(string[] a) {
        if (a.Length < 2) return 9;
        Jogo = a[1]; Pacote = a.Length > 2 ? a[2] : "";
        SoConfere = a[0] == "confere";
        Guarda = Path.Combine(Jogo, "PTBR_Traducao", "original");
        Saida = SoConfere ? Pacote : Path.Combine(Jogo, "PTBR_Traducao");     // conferir não cria nada na pasta do jogo
        Directory.CreateDirectory(Saida);
        LogPath = Path.Combine(Saida, a[0] == "instala" ? "instalacao_log.txt" : a[0] == "confere" ? "conferencia_log.txt" : "desinstalacao_log.txt");
        Application.EnableVisualStyles();
        Janela = new Form { Text = "Rewrite+ - Tradução PT-BR", Width = 560, Height = 140, FormBorderStyle = FormBorderStyle.FixedDialog,
            MaximizeBox = false, MinimizeBox = false, StartPosition = FormStartPosition.CenterScreen, ControlBox = false, TopMost = true };
        try { Janela.Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }
        Rotulo = new Label { Left = 15, Top = 15, Width = 520, Height = 36, Text = "Preparando..." };
        Barra = new ProgressBar { Left = 15, Top = 55, Width = 515, Height = 22 };
        Janela.Controls.Add(Rotulo); Janela.Controls.Add(Barra);
        Janela.Shown += delegate {
            var t = new Thread(delegate () {
                try { if (a[0] == "instala" || SoConfere) Instala(); else if (a[0] == "desinstala") Desinstala(); }
                catch (Exception e) { L("ERRO geral: " + e); Codigo = 5; }
                try { Janela.BeginInvoke((MethodInvoker)delegate { Janela.Close(); }); } catch { }
            });
            t.IsBackground = true; t.Start();
        };
        Application.Run(Janela);
        L("código " + Codigo + " " + Mensagem);
        try { File.AppendAllText(LogPath, Log.ToString(), Encoding.UTF8); } catch { }
        try { File.WriteAllText(Path.Combine(Saida, "ultimo_erro.txt"), Mensagem, new UTF8Encoding(false)); } catch { }
        return Codigo;
    }
}
