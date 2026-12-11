"""Muestrea color del texto y fondo de Guardar tras tocar la pestaña."""
import json
from auditar import OUT, open_page, sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path="/usr/bin/chromium")
    p=open_page(b,"contraste",(320,568),True)
    tab=p.locator("#tab-export-section")
    tab.evaluate("""e=>{window.samples=[];e.addEventListener('click',()=>{
      const t0=performance.now(), col=(v)=>v.match(/[\\d.]+/g).slice(0,3).map(Number);
      const lum=rgb=>rgb.map(c=>c/255).map(c=>c<=.04045?c/12.92:((c+.055)/1.055)**2.4)
                .reduce((a,c,i)=>a+c*[.2126,.7152,.0722][i],0);
      const sample=()=>{const {color,backgroundColor}=getComputedStyle(e);
        const l=[lum(col(color)),lum(col(backgroundColor))].sort((a,b)=>a-b),
              ms=Math.round(performance.now()-t0);
        samples.push({ms,color,backgroundColor,ratio:(l[1]+.05)/(l[0]+.05)});
        if(ms<300)requestAnimationFrame(sample);
      };
      requestAnimationFrame(sample);
    },{once:true});}""")
    tab.tap()
    p.wait_for_function("samples.at(-1)?.ms>=300")
    data=p.evaluate("samples")
    b.close()
(OUT/"contraste.json").write_text(json.dumps(data,indent=2))
print(data)
