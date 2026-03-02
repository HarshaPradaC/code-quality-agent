import * as vscode from 'vscode';
import { spawn } from 'child_process';
import * as path from 'path';

export function activate(context: vscode.ExtensionContext) {
  const cmd = vscode.commands.registerCommand('cq.analyzeActiveFile', async () => {
    const editor = vscode.window.activeTextEditor;
    if (!editor) {
      vscode.window.showWarningMessage("No active file open.");
      return;
    }

    const filePath = editor.document.fileName;
    const root = vscode.workspace.workspaceFolders?.[0]?.uri.fsPath || context.extensionPath;
    const analyzerPath = path.join(root, "core", "analyze.py");

    vscode.window.showInformationMessage(`Running analyzer on ${path.basename(filePath)}...`);

    const pythonExe = process.platform === 'win32'
      ? path.join(root, '.venv', 'Scripts', 'python.exe')
      : path.join(root, '.venv', 'bin', 'python');

    const proc = spawn(pythonExe, [analyzerPath, filePath], { cwd: root });
    let out = '', err = '';

    proc.stdout.on('data', (d) => out += d.toString());
    proc.stderr.on('data', (d) => err += d.toString());
    proc.on('close', () => {
      if (!out.trim()) {
        vscode.window.showErrorMessage(`Analyzer failed: ${err}`);
        return;
      }

      try {
        const result = JSON.parse(out);
        showDiagnostics(result, editor.document.uri);
        showOutput(result);
      } catch {
        vscode.window.showErrorMessage("Analyzer output not valid JSON.");
      }
    });
  });

  context.subscriptions.push(cmd);
}

function showDiagnostics(report: any, uri: vscode.Uri) {
  const collection = vscode.languages.createDiagnosticCollection('cq');
  const diagnostics: vscode.Diagnostic[] = [];
  const msgs: string[] = report?.lint?.messages || [];
  const lineRe = /\(line\s+(\d+)\)/i;

  msgs.forEach(m => {
    const match = lineRe.exec(m);
    const line = match ? parseInt(match[1], 10) - 1 : 0;
    const range = new vscode.Range(line, 0, line, 120);
    diagnostics.push(new vscode.Diagnostic(range, m, vscode.DiagnosticSeverity.Information));
  });

  const feedback = report?.readability?.feedback || [];
  feedback.forEach((f: any) => {
    const line = (f.line || 1) - 1;
    const msg = `[${f.rule}] ${f.where || ""} ${f.detail || ""}`;
    diagnostics.push(new vscode.Diagnostic(new vscode.Range(line, 0, line, 120), msg, vscode.DiagnosticSeverity.Hint));
  });

  collection.set(uri, diagnostics);
}

function showOutput(report: any) {
  const chan = vscode.window.createOutputChannel("Code Quality");
  chan.clear();
  chan.appendLine("=== Code Quality Report ===");
  chan.appendLine(JSON.stringify(report, null, 2));
  chan.show(true);
  const score = report?.quality_score ?? "N/A";
  vscode.window.setStatusBarMessage(`Quality Score: ${score}/100`, 5000);
}

export function deactivate() {}
