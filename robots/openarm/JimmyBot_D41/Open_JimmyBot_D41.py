"""Run in Isaac Sim Script Editor with timeline stopped. Choose BRAKE, WARD or NAV."""
MODE="BRAKE"
from pathlib import Path
import os,asyncio,runpy,sys,tempfile,zipfile,shutil,builtins
import omni.usd,omni.timeline,omni.kit.app
async def launch_openarm(mode):
    if not omni.timeline.get_timeline_interface().is_stopped():
        raise RuntimeError("Stop the timeline first.")
    if getattr(builtins,"_ward_isaac_runtime",None) or getattr(builtins,"_ward_brake_panel",None):
        raise RuntimeError("Restart Isaac Sim before switching controllers.")
    ctx=omni.usd.get_context()
    if ctx.get_stage() and any(x.dirty for x in ctx.get_stage().GetLayerStack() if not x.anonymous):
        raise RuntimeError("Save your current changes first.")
    if mode not in ("BRAKE","WARD","NAV"): raise ValueError(mode)
    folder=Path("/workspace")
    archive=folder/"JimmyBot_D41.zip"
    out=folder/archive.stem
    if not out.exists():
        if not archive.is_file(): raise FileNotFoundError(archive)
        with tempfile.TemporaryDirectory(dir=folder) as t:
            with zipfile.ZipFile(archive) as z:
                for k in z.namelist():
                    if not (Path(t)/k).resolve().is_relative_to(Path(t).resolve()):raise ValueError(k)
                z.extractall(t)
            (Path(t)/archive.stem).rename(out)
    scene=out/("OpenArm_Brake.usda" if mode=="BRAKE" else "OpenArm_Ward.usda")
    if not scene.is_file(): raise FileNotFoundError(scene)
    if not ctx.get_stage() or ctx.get_stage().GetRootLayer().realPath!=str(scene):
        ok,err=await ctx.open_stage_async(str(scene))
        if not ok:raise RuntimeError(str(err))
    for _ in range(8):await omni.kit.app.get_app().next_update_async()
    st=ctx.get_stage()
    if st.GetRootLayer().realPath!=str(scene) or st.GetCompositionErrors():raise RuntimeError("Check USD dependencies")
    print("OpenArm ready",scene)
    if mode=="BRAKE":runpy.run_path(str(out/"OpenArm_panel.py"),run_name="__main__")
    else:
        nav=out/"navigation"
        os.environ["WARD_BUNDLE_DIR"]=str(nav)
        sys.path.insert(0,str(nav))
        try:
            runpy.run_path(str(nav/"ward_isaac_audit.py"),run_name="__main__")
            if mode=="NAV":runpy.run_path(str(nav/"ward_isaac_setup.py"),run_name="__main__")
        finally:sys.path.remove(str(nav))
_openarm_task=asyncio.ensure_future(launch_openarm(MODE))
