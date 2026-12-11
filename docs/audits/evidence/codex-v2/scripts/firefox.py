"""Firefox ESR mediante WebDriver BiDi nativo. Requiere Firefox escuchando en 9224."""
from pathlib import Path
from itertools import count
import base64
import json
from websockets.sync.client import connect

out=Path(__file__).resolve().parent
ids=count(1)
events=[]
data={}
with connect("ws://127.0.0.1:9224/session",open_timeout=10,max_size=16_000_000) as ws:
    def call(method,**params):
        i=next(ids)
        ws.send(json.dumps(dict(id=i,method=method,params=params)))
        while True:
            r=json.loads(ws.recv(timeout=35))
            if r.get("id")==i:
                if "error" in r:
                    raise RuntimeError(r)
                return r["result"]
            if r.get("type")=="event":
                events.append(r)
    data["session"]=call("session.new",capabilities={"alwaysMatch":{"acceptInsecureCerts":False}})["capabilities"]["browserVersion"]
    call("session.subscribe",events=["log.entryAdded"])
    c=call("browsingContext.create",type="tab")["context"]
    def capture(name):
        img=call("browsingContext.captureScreenshot",context=c)["data"]
        (out/name).write_bytes(base64.b64decode(img))
    def screen(w,h):
        call("browsingContext.setViewport",context=c,viewport={"width":w,"height":h},devicePixelRatio=1)
    def script(code):
        r=call("script.evaluate",expression=code,target={"context":c},awaitPromise=True,resultOwnership="none")
        if r["type"]!="success":
            raise RuntimeError(r)
        return json.loads(r["result"]["value"]) if "value" in r["result"] else None
    screen(1440,900)
    data["navigation"]=call("browsingContext.navigate",context=c,url="http://127.0.0.1:3012/educational-map-studio/",wait="complete")
    data["world_view"]=script("""JSON.stringify({text:document.querySelector('#zoomLabel').textContent,view:document.querySelector('#map').getAttribute('viewBox')})""")
    data["colombia"]=script("""(() => {
      const scope=document.querySelector('#scope'); scope.value='colombia';
      scope.dispatchEvent(new Event('change',{bubbles:true}));
      const m=document.querySelector('#map'),prev=m.getAttribute('viewBox');
      document.querySelector('#plus').click();const zoom=m.getAttribute('viewBox');
      document.querySelector('#reset').click();const reset=m.getAttribute('viewBox');
      return JSON.stringify({label:document.querySelector('#zoomLabel').textContent,zoom:prev!==zoom,reset:prev===reset});
    })()""")
    capture("firefox-colombia-1440.png")
    screen(390,844)
    data["narrow"]=script("""JSON.stringify({width:innerWidth,scrollWidth:document.documentElement.scrollWidth,
       mapWidth:document.querySelector('#map').getBoundingClientRect().width})""")
    data["preview"]=script("""(async()=>{document.querySelector('#quickPreview').click();
      const d=document.querySelector('#printDialog'),i=document.querySelector('#printImage');
      await i.decode();
      return JSON.stringify({open:d.open,width:i.naturalWidth,height:i.naturalHeight});
    })()""")
    capture("firefox-previa-390.png")
    data["errors"]=[e["params"]["text"] for e in events if e["method"]=="log.entryAdded" and e["params"]["level"]=="error"]
    call("browsingContext.close",context=c)
    call("session.end")
(out/"firefox.json").write_text(json.dumps(data,ensure_ascii=False,indent=2))
print(data)
