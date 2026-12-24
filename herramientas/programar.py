"""Deja en Windows las tareas que publican lo aprobado y miden los resultados. Corren con la sesión iniciada.
  python herramientas/programar.py              las crea o actualiza
  python herramientas/programar.py --quitar     las borra
Lo que hace cada corrida queda en plan/automatico.log."""
import subprocess, sys
from datetime import datetime
from pathlib import Path
R = Path(__file__).resolve().parent.parent
LOG = R/'plan/automatico.log'
TAREAS = {'Publicar': ("New-ScheduledTaskTrigger -Once -At (Get-Date).Date -RepetitionInterval (New-TimeSpan -Minutes 15)", 'publicar'),
          'Medir': ("New-ScheduledTaskTrigger -Daily -At 09:00", 'medir')}
NOMBRE = 'Reels MG - '

def ps(c):
    r = subprocess.run(['powershell', '-NoProfile', '-Command', "$ErrorActionPreference='Stop'; "+c], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr.strip() or 'PowerShell falló')
    return r.stdout.strip()
def q(s): return "'"+str(s).replace("'", "''")+"'"

def correr(que):
    """La llaman las tareas: corre instagram.py sin ventana y anota solo si hubo algo que decir."""
    r = subprocess.run([sys.executable, '-X', 'utf8', str(R/'herramientas/instagram.py'), que], cwd=R, capture_output=True, text=True, encoding='utf-8', creationflags=subprocess.CREATE_NO_WINDOW)
    t = (r.stdout+r.stderr).strip()
    if t:
        LOG.parent.mkdir(exist_ok=True)
        with open(LOG, 'a', encoding='utf-8') as h: h.write(f'{datetime.now():%Y-%m-%d %H:%M} {que}: {t}\n')
    return r.returncode

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--correr'] and a[1:] in (['publicar'], ['medir']): sys.exit(correr(a[1]))
    if a == ['--quitar']:
        for n in TAREAS: ps(f"Get-ScheduledTask -TaskName {q(NOMBRE+n)} -ErrorAction SilentlyContinue | Unregister-ScheduledTask -Confirm:$false")
        print('Tareas borradas')
    elif not a:
        exe = Path(sys.executable).with_name('pythonw.exe')
        for n, (cuando, que) in TAREAS.items():
            arg = f'"{Path(__file__).resolve()}" --correr {que}'
            ps(f"$a = New-ScheduledTaskAction -Execute {q(exe)} -Argument {q(arg)} -WorkingDirectory {q(R)}; $t = {cuando}; "
               "$s = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 30); "
               f"Register-ScheduledTask -TaskName {q(NOMBRE+n)} -Action $a -Trigger $t -Settings $s -Force | Out-Null")
            print('Programada:', NOMBRE+n)
    else: sys.exit(__doc__)
