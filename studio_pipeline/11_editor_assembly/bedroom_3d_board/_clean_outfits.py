import functools, http.server, socketserver, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

SERVE = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline\11_editor_assembly")
OUT = SERVE / "bedroom_3d_board" / "previews" / "realistic_clean_casual.png"
HTML = SERVE / "bedroom_3d_board" / "_clean_c.html"
HTML.write_text("""<!DOCTYPE html><html><head><style>*{margin:0;padding:0}body{background:#0f172a;width:1280px;height:720px;overflow:hidden;font-family:Segoe UI,sans-serif}.lbl{position:absolute;bottom:20px;color:#f8fafc;font-size:15px;font-weight:700;background:rgba(15,23,42,0.85);padding:6px 12px;border-radius:999px;transform:translateX(-50%)}</style>
<script type="importmap">{"imports":{"three":"/sc01_3d/node_modules/three/build/three.module.js","three/addons/":"/sc01_3d/node_modules/three/examples/jsm/"}}</script></head><body><canvas id="gl" width="1280" height="720"></canvas>
<div class="lbl" style="left:16%">ethan · original</div>
<div class="lbl" style="left:39%">ethan · tee+trousers</div>
<div class="lbl" style="left:62%">andre · original</div>
<div class="lbl" style="left:84%">carlos · original</div>
<script type="module">
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RGBELoader } from "three/addons/loaders/RGBELoader.js";
const r=new THREE.WebGLRenderer({canvas:document.getElementById("gl"),antialias:true,preserveDrawingBuffer:true});
r.setSize(1280,720,false); r.outputColorSpace=THREE.SRGBColorSpace; r.toneMapping=THREE.ACESFilmicToneMapping; r.toneMappingExposure=1.08;
const scene=new THREE.Scene(); scene.background=new THREE.Color(0x131d2f);
try{const h=await new RGBELoader().loadAsync("/bedroom_3d_board/assets/hdri/studio_small_09.hdr");h.mapping=THREE.EquirectangularReflectionMapping;scene.environment=h;scene.environmentIntensity=0.45;}catch(e){}
scene.add(new THREE.HemisphereLight(0xcbe3ff,0x2a2420,0.65));
const key=new THREE.DirectionalLight(0xffe4bc,2.6);key.position.set(2.5,3.5,3.5);scene.add(key);
const fl=new THREE.Mesh(new THREE.PlaneGeometry(14,8),new THREE.MeshStandardMaterial({color:0x1e293b,roughness:0.65}));fl.rotation.x=-Math.PI/2;scene.add(fl);
const loader=new GLTFLoader();
const cfg=[
  ["ethan_casual.glb", ["Body","Hair","Outfit_original","Skin_original"]],
  ["ethan_casual.glb", ["Body","Hair","Shoes","Top_tee","Skin_tee","Trousers"]],
  ["andre_casual.glb", ["Body","Hair","Outfit_original","Skin_original"]],
  ["carlos_casual.glb", ["Body","Hair","Outfit_original","Skin_original"]],
];
for(let i=0;i<cfg.length;i++){
  const [f, keep]=cfg[i];
  const g=await loader.loadAsync("/bedroom_3d_board/assets/characters/"+f);
  const m=g.scene;
  m.traverse(o=>{ if(o.isMesh) o.visible = keep.includes(o.name); });
  m.updateMatrixWorld(true);
  const b=new THREE.Box3().setFromObject(m);
  m.scale.setScalar(1.76/Math.max(0.01,b.getSize(new THREE.Vector3()).y));
  m.updateMatrixWorld(true);
  const b2=new THREE.Box3().setFromObject(m);
  m.position.set((i-1.5)*1.18,-b2.min.y,0);
  m.rotation.y=0.18;
  scene.add(m);
}
const cam=new THREE.PerspectiveCamera(36,1280/720,0.05,30);cam.position.set(0,1.02,3.85);cam.lookAt(0,0.92,0);
r.render(scene,cam);window.__OK=1;
</script></body></html>""", encoding="utf-8")

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class T(socketserver.ThreadingMixIn,socketserver.TCPServer):
    daemon_threads=True; allow_reuse_address=True
h=T(('127.0.0.1',0),functools.partial(Q,directory=str(SERVE)))
threading.Thread(target=h.serve_forever,daemon=True).start()
try:
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True,args=['--use-gl=angle','--use-angle=swiftshader-webgl','--enable-unsafe-swiftshader'])
        pg=b.new_page(viewport={'width':1280,'height':720})
        pg.goto(f'http://127.0.0.1:{h.server_address[1]}/bedroom_3d_board/_clean_c.html',wait_until='load')
        pg.wait_for_function('!!window.__OK',timeout=90000)
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT))
        print('SAVED:', OUT)
        b.close()
finally:
    h.shutdown()
    HTML.unlink(missing_ok=True)
