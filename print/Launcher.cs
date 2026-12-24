using System;
using System.Diagnostics;
using System.IO;
using System.Text;

class Launcher {
    static string Quote(string value) {
        var result = new StringBuilder("\"");
        int slashes = 0;
        foreach (char c in value) {
            if (c == '\\') { slashes++; continue; }
            result.Append('\\', c == '"' ? slashes * 2 + 1 : slashes);
            result.Append(c);
            slashes = 0;
        }
        return result.Append('\\', slashes * 2).Append('"').ToString();
    }

    static string ResolveRepoRoot() {
        string envRoot = Environment.GetEnvironmentVariable("XCPC_CLI_ROOT");
        if (!string.IsNullOrWhiteSpace(envRoot) && Directory.Exists(envRoot.Trim())) {
            return envRoot.Trim();
        }
        string baseDir = AppDomain.CurrentDomain.BaseDirectory;
        string pointer = Path.Combine(baseDir, "xcpc-cli.root");
        if (File.Exists(pointer)) {
            string text = File.ReadAllText(pointer, Encoding.UTF8).Trim();
            if (!string.IsNullOrWhiteSpace(text) && Directory.Exists(text)) {
                return text;
            }
        }
        if (File.Exists(Path.Combine(baseDir, "print", "printfile.py"))) {
            return baseDir;
        }
        DirectoryInfo parent = Directory.GetParent(baseDir.TrimEnd('\\', '/'));
        if (parent != null && File.Exists(Path.Combine(parent.FullName, "print", "printfile.py"))) {
            return parent.FullName;
        }
        throw new FileNotFoundException("Cannot locate XCPC-CLI root. Run scripts\\install.ps1 or set XCPC_CLI_ROOT.");
    }

    static string ResolvePython(string repoRoot) {
        string venvPython = Path.Combine(repoRoot, ".venv", "Scripts", "python.exe");
        if (File.Exists(venvPython)) {
            return venvPython;
        }
        string localAppData = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
        string py313 = Path.Combine(localAppData, "Programs", "Python", "Python313", "python.exe");
        if (File.Exists(py313)) {
            return py313;
        }
        return "python.exe";
    }

    static int Main(string[] args) {
        try {
            string repoRoot = ResolveRepoRoot();
            string script = Path.Combine(repoRoot, "print", "printfile.py");
            if (!File.Exists(script)) {
                throw new FileNotFoundException("Missing print script: " + script);
            }
            string python = ResolvePython(repoRoot);
            var command = new StringBuilder("-X utf8 ");
            command.Append(Quote(script));
            foreach (string argument in args) command.Append(' ').Append(Quote(argument));
            var start = new ProcessStartInfo(python, command.ToString()) {
                UseShellExecute = false
            };
            start.EnvironmentVariables["XCPC_CLI_ROOT"] = repoRoot;
            using (var process = Process.Start(start)) {
                process.WaitForExit();
                return process.ExitCode;
            }
        } catch (Exception error) {
            Console.Error.WriteLine("printfile: " + error.Message);
            return 1;
        }
    }
}
