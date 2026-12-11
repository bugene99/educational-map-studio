"""Comprobaciones de interacción y accesibilidad en viewport móvil emulado."""
import json
from auditar import AXE_PATH, OUT, open_page, sync_playwright, view

data={}
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path="/usr/bin/chromium")
    p=open_page(b,"tactil",(390,844),True)
    p.tap("#plus")
    assert "133" in p.inner_text("#zoomLabel")
    d=p.context.new_cdp_session(p)
    p.evaluate("""() => {window.auditEvents=[]; const m=document.querySelector("#map"); for(const k of ["pointerdown","pointermove","pointerup","pointercancel","lostpointercapture"]) m.addEventListener(k,e=>auditEvents.push([e.type,e.pointerType,e.button,e.isPrimary,e.clientX,e.clientY]));}""")
    def drag():
        box=p.locator("#map").bounding_box()
        x,y=box["x"]+box["width"]/2,box["y"]+box["height"]/2
        d.send("Input.dispatchTouchEvent",{"type":"touchStart","touchPoints":[{"x":x,"y":y}]})
        for dx in (12,30,50):
            d.send("Input.dispatchTouchEvent",{"type":"touchMove","touchPoints":[{"x":x+dx,"y":y+10}]})
            p.wait_for_timeout(80)
        d.send("Input.dispatchTouchEvent",{"type":"touchEnd","touchPoints":[]})
    initial=view(p)
    drag()
    data["locked_stays"]=view(p)==initial
    data["locked_events"]=p.evaluate("auditEvents.splice(0)")
    p.tap("#lockMap")
    data["lock_attr"]=p.get_attribute("#map","data-locked")
    data["touch_action"]=p.locator("#map").evaluate("(e)=>getComputedStyle(e).touchAction")
    drag()
    data["unlocked_events"]=p.evaluate("auditEvents.splice(0)")
    data["after"]=[initial,view(p)]
    data["unlocked_moves"]=view(p)!=initial
    p.tap("#reset")
    p.tap("#quickPreview")
    p.locator("#printImage").evaluate("(e)=>e.decode()")
    data["preview_visible"]=p.locator("#printDialog").is_visible()
    p.add_script_tag(path=AXE_PATH)
    axe="""async () => {
      const r=await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});
      return {violations:r.violations.map(x=>({id:x.id,nodes:x.nodes.map(n=>[n.target,n.failureSummary])})),
              incomplete:r.incomplete.map(x=>x.id),passed:r.passes.length};
    }"""
    data["axe_preview"]=p.evaluate(axe)
    p.keyboard.press("Escape")
    data["focus_after_close"]=p.evaluate("document.activeElement.id")
    p.set_viewport_size({"width":320,"height":568})
    p.tap("#tab-export-section")
    p.wait_for_timeout(500)
    data["axe_narrow_export"]=p.evaluate(axe)
    p.screenshot(path=OUT/"contraste-guardar-320.png")
    data["png_access"] = [p.locator("#quickPNG").is_visible(),p.locator("#png").is_visible()]
    b.close()
(OUT/"tactil.json").write_text(json.dumps(data,ensure_ascii=False,indent=2))
print(json.dumps(data,ensure_ascii=False,indent=2),flush=True)
