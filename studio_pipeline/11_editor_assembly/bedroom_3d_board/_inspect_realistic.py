import functools, http.server, socketserver, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

SERVE = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline\11_editor_assembly")
OUT = SERVE / "bedroom_3d_board" / "previews" / "realistic_ethan_preview.png"
HTML = SERVE / "bedroom_3d_board" / "_inspect_ethan.html"
HTML.write_text("""<!DOCTYPE html><html><head><style>*{margin:0;padding:0}body{background:#111827;width:1280px;height:720px;overflow:hidden}</style>
<script type="importmap">{"imports":{"three":"/sc01_3d/node_modules/three/build/three.module.js","three/addons/":"/sc01_3d/node_modules/three/examples/jsm/"}}</script></head><body><canvas id="gl" width="1280" height="720"></canvas>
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
const floor=new THREE.Mesh(new THREE.CircleGeometry(2.5,48),new THREE.MeshStandardMaterial({color:0x1e293b,roughness:0.65})); floor.rotation.x=-Math.PI/2; scene.add(floor);
const loader=new GLTFLoader();
const g=await loader.loadAsync('/bedroom_3d_board/assets/characters/ethan_casual.glb');
const m=g.scene; m.updateMatrixWorld(true);
const b=new THREE.Box3().setFromObject(m);
const sz=b.getSize(new THREE.Vector3());
m.scale.setScalar(1.76 / Math.max(0.01, sz.y));
m.updateMatrixWorld(true);
const b2=new THREE.Box3().setFromObject(m);
m.position.y -= b2.min.y;
m.updateMatrixWorld(true);
scene.add(m);
const bones=[]; m.traverse(o=>{ if(o.isBone) bones.push(o.name); });
const mats=[]; m.traverse(o=>{ if(o.isMesh) mats.push(o.material?.name || o.name); });

// Render 3-panel split: full front, 3/4 body, portrait close-up!
r.setScissorTest(true);
const cams = [
  { vp:[0,0,426,720], pos:[0,1.0,2.85], look:[0,0.92,0], fov:38 },
  { vp:[426,0,427,720], pos:[1.45,1.15,2.15], look:[0,0.95,0], fov:38 },
  { vp:[853,0,427,720], pos:[0.12,1.58,0.88], look:[0,1.52,0], fov:32 },
];
for (const c of cams) {
  r.setViewport(...c.vp); r.setScissor(...c.vp);
  const cam=new THREE.PerspectiveCamera(c.fov, c.vp[2]/c.vp[3], 0.05, 30);
  cam.position.set(...c.pos); cam.lookAt(...c.look);
  r.render(scene, cam);
}
window.__INFO = { bones, mats: [...new Set(mats)], anims: g.animations.map(a=>a.name) };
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
        pg.goto(f'http://127.0.0.1:{port}/bedroom_3d_board/_inspect_ethan.html',wait_until='load')
        pg.wait_for_function('!!window.__INFO',timeout=60000)
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT))
        info=pg.evaluate('window.__INFO')
        print("ANIMS:", info["anims"])
        print("MATS:", info["mats"])
        print("BONES_COUNT:", len(info["bones"]))
        print("BONES:", info["bones"][:30])
        br.close()
finally:
    httpd.shutdown()
    HTML.unlink(missing_ok=True)
