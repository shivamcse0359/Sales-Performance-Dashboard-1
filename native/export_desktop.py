"""Export using the native Desktop app on a disposable Windows user desktop."""
import pathlib, subprocess, time, zipfile
from pywinauto import Desktop, keyboard
from pywinauto.application import Application
from pywinauto.timings import Timings
Timings.fast()
root=pathlib.Path.cwd()
exe=pathlib.Path("C:/Program Files/Microsoft Power BI Desktop/bin/PBIDesktop.exe")
out=root/"powerbi/MarginScope.pbix"
out.unlink(missing_ok=True)
app=Application(backend="uia").start(f'"{exe}" "{root / "powerbi/MarginScope.pbip"}"',wait_for_idle=False)
desk=Desktop(backend="uia")
def windows():
    return [w for w in desk.windows() if w.element_info.process_id==app.process or "Power BI" in w.window_text() or w.window_text() in ("Save As","Save as")]
def observe():
    for w in windows():
        print("WINDOW",repr(w.window_text()),flush=True)
        try:
            print("CONTROLS",[(c.element_info.control_type,c.window_text()[:110]) for c in w.descendants() if c.is_visible() and c.window_text()][:120],flush=True)
        except Exception as e: print(type(e).__name__,flush=True)
def named(win,names,types):
    for control in win.descendants():
        if control.element_info.control_type in types and control.window_text().strip().lower() in names and control.is_visible() and control.is_enabled():
            return control
def click(control):
    try: control.invoke()
    except Exception: control.click_input()
def wait_for(fn,limit,desc):
    end=time.monotonic()+limit
    while time.monotonic()<end:
        try:
            value=fn()
            if value:return value
        except Exception:pass
        time.sleep(2)
    observe()
    raise RuntimeError("Timed out waiting for "+desc)
def ready():
    for w in windows():
        if "MarginScope" in w.window_text() and named(w,{"home","refresh"},{"Button","TabItem","MenuItem"}):
            return w
    return None
win=wait_for(ready,100,"the project report")
win.set_focus()
subprocess.run(["powershell.exe","-NoProfile","-File","native/refresh_model.ps1"],check=True,timeout=240)
win.set_focus()
keyboard.send_keys("{F12}")
time.sleep(2)
def dialog():
    for w in windows():
        for c in [w]+w.descendants(control_type="Window"):
            if c.window_text().strip().lower()=="save as" and c.descendants(control_type="Edit"):
                return c
        browse=named(w,{"browse","browse this device","browse this pc"},{"Button","ListItem","Hyperlink","MenuItem"})
        if browse:click(browse)
    return None
try:
    save=wait_for(dialog,10,"Save As dialog")
except RuntimeError:
    win.set_focus();keyboard.send_keys("^+s");save=wait_for(dialog,25,"Save As dialog")
save.set_focus()
for comb in save.descendants(control_type="ComboBox"):
    try:
        choices=comb.texts()
        comb.expand()
        choices=comb.descendants(control_type="ListItem")
        hit=next((v for v in choices if ".pbix" in v.window_text().lower()),None)
        if hit:
            hit.select()
            try: comb.collapse()
            except Exception: pass
            break
        comb.collapse()
    except Exception:pass
edits=[ed for ed in save.descendants(control_type="Edit") if ed.is_visible() and ed.is_enabled()]
edit=next((ed for ed in edits if ed.element_info.automation_id in ("1001","FileNameControlHost") or "file name" in ed.element_info.name.lower()),None)
if edit is None:
    observe();raise RuntimeError("File-name edit control unavailable")
edit.set_edit_text(str(out))
time.sleep(2)
save.capture_as_image().save(str(root/"reports/native_save_dialog.png"))
try:
    button=wait_for(lambda:named(save,{"save","&save"},{"Button","SplitButton"}),8,"enabled Save control")
    click(button)
except RuntimeError:
    observe()
    save.set_focus()
    keyboard.send_keys("%s")
wait_for(lambda:out.is_file() and zipfile.is_zipfile(out),80,"a native PBIX container")
with zipfile.ZipFile(out) as z:
    assert "DataModel" in z.namelist() and z.getinfo("DataModel").file_size>0
win.capture_as_image().save(str(root/"reports/native_powerbi.png"))
print("Native file saved",out.name,out.stat().st_size)

