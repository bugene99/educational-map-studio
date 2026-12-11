"""Comprueba si los trazados CNMH proyectados en Robinson (catalogRows) llegan a mostrarse en algún estado seleccionable."""
import json, os
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get("EMS_CHROMIUM","/usr/bin/chromium"));p=b.new_page();p.goto("http://127.0.0.1:3012/educational-map-studio/",timeout=120000)
    r=p.evaluate("""()=>{const hits=[];let n=0;
      for(const scope of ['world','continent','country','colombia','department']){$('scope').value=scope;changeScope();
        const opts=[...$('regionSelect').options].map(o=>o.value);for(const v of (opts.length?opts:[null])){if(v!==null){$('regionSelect').value=v;chooseRegion();}
          $('showRivers').checked=true;update();n++;
          const vis=getComputedStyle($('embeddedRivers')).display!=='none';
          if(vis&&!localProjection)hits.push([scope,activeRegion?.name]);}}
      return {estados:n,embeddedRivers_visible_en_Robinson:hits}}""")
    print(json.dumps(r,ensure_ascii=False))
    json.dump(r,open("alcance_catalogo_robinson.json","w"),ensure_ascii=False,indent=1)
    b.close()
