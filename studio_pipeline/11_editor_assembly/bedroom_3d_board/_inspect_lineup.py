import functools, http.server, socketserver, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

SERVE = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline\11_editor_assembly")
OUT = SERVE / "bedroom_3d_board" / "previews" / "realistic_lineup_casual.png"
HTML = SERVE / "bedroom_3d_board" / "_inspect_lineup.html"
HTML.write_text("""<!DOCTYPE html><html><head><style>*{margin:0;padding:0}body{background:#0f172a;width:1280px;height:720px;overflow:hidden;font-family:Segoe UI,sans-serif}canvas{display:block}.lbl{position:absolute;bottom:20px;color:#f8fafc;font-size:16px;font-weight:700;background:rgba(15,23,42,0.82);padding:6px 14px;border-radius:999px;transform:translateX(-50%)}</style>
<script type="importmap">{"imports":{"three":"/sc01_3d/node_modules/three/build/three.module.js","three/addons/":"/sc01_3d/node_modules/three/examples/jsm/"}}</script></head><body><canvas id="gl" width="1280" height="720"></canvas>
<div class="lbl" style="left:17%">ethan_casual (Tee)</div>
<div class="lbl" style="left:50%">andre_casual (Tee)</div>
<div class="lbl" style="left:83%">carlos_casual (Tee)</div>
<script type="module">
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
const r = new THREE.WebGLRenderer({canvas:document.getElementById('gl'),antialias:true,preserveDrawingBuffer:true});
r.setSize(1280,720,false); r.outputColorSpace=THREE.SRGBColorSpace; r.toneMapping=THREE.ACESFilmicToneMapping; r.toneMappingExposure=1.08;
const scene=new THREE.Scene(); scene.background=new THREE.Color(0x131d2f);
try { const hdr = await new RGBELoader().loadAsync('/bedroom_3d_board/assets/hdri/studio_small_09.hdr'); hdr.mapping=THREE.EquirectangularReflectionMapping; scene.environment=hdr; scene.environmentIntensity=0.45; } catch(e){}
scene.add(new THREE.HemisphereLight(0xcbe3ff,0x2a2420,0.65));
const key=new THREE.DirectionalLight(0xffe4bc,2.6); key.position.set(2.5,3.5,3.5); scene.add(key);
const rim=new THREE.DirectionalLight(0x60a5fa,0.9); rim.position.set(-2.5,2.0,-2.0); scene.add(rim);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(14,8),new THREE.MeshStandardMaterial({color:0x1e293b,roughness:0.65})); floor.rotation.x=-Math.PI/2; scene.add(floor);
const loader=new GLTFLoader();
const files=['ethan_casual.glb','andre_casual.glb','carlos_casual.glb'];
const report={};
for (let i=0;i<files.length;i++) {
  const g=await loader.loadAsync('/bedroom_3d_board/assets/characters/'+files[i]);
  const m=g.scene;
  const meshes=[];
  m.traverse(o=>{
    if (o.isMesh) {
      const mn=(o.material?.name||'');
      const nm=(o.name||'');
      meshes.push(nm+'::'+mn);
      if (/formal|shirt/i.test(mn) || /formal|shirt/i.test(nm)) {
        o.visible = false;
      }
      if (/m002_body|body/i.test(mn) && !/head|opacity/i.test(mn)) {
        // Keep base body only if not overlapping Trousers/Tee - check visually!
      }
    }
  });
  m.updateMatrixWorld(true);
  const b=new THREE.Box3().setFromObject(m);
  const sz=b.getSize(new THREE.Vector3());
  m.scale.setScalar(1.76 / Math.max(0.01, sz.y));
  m.updateMatrixWorld(true);
  const b2=new THREE.Box3().setFromObject(m);
  m.position.set((i-1)*1.45, -b2.min.y, 0);
  m.rotation.y = 0.22;
  scene.add(m);
  report[files[i]] = meshes;
}
const cam=new THREE.PerspectiveCamera(36,1280/720,0.05,30);
cam.position.set(0,1.05,3.75); cam.lookAt(0,0.92,0);
r.render(scene,cam);
window.__REP = report;
</script></body></html>""", encoding="utf-8")

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class T(socketserver.ThreadingMixIn, socketserver.TCPServer):
    daemon_threads=True; allow_reuse_address=True
httpd=T(('127.0.0.1',0),functools.partial(Q,directory=str(SERVE)))
port=httpd.server_address[1]
threading.Thread(target=httpd.serve_forever,daemon=True).start()
try:
    with sync_playwright() as p:
        br=p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",headless=True,args=["--use-gl=angle","--use-angle=swiftshader-webgl","--enable-unsafe-swiftshader"])
        pg=br.new_page(viewport={'width':1280,'height':720})
        pg.goto(f'http://127.0.0.1:{port}/bedroom_3d_board/_inspect_lineup.html',wait_until='load')
        pg.wait_for_function('!!window.__REP',timeout=90000)
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT))
        rep=pg.evaluate('window.__REP')
        for k,v in rep.items():
            print(f"=== {k} ===")
            print(" ", v)
        br.close()
finally:
    httpd.shutdown()
    HTML.unlink(missing_ok=True)
