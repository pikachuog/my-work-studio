import functools, http.server, socketserver, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

SERVE_ROOT = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline\11_editor_assembly")
OUT = SERVE_ROOT / "bedroom_3d_board" / "previews" / "casual_lineup_v2.png"
HTML = SERVE_ROOT / "bedroom_3d_board" / "_casual_lineup.html"
HTML.write_text("""<!DOCTYPE html><html><head><style>*{margin:0;padding:0}body{background:#111827;width:1280px;height:720px;overflow:hidden;font-family:Segoe UI,sans-serif}canvas{display:block}.lbl{position:absolute;bottom:24px;color:#f8fafc;font-size:18px;font-weight:700;background:rgba(15,23,42,0.8);padding:6px 14px;border-radius:999px;transform:translateX(-50%)}</style><script type="importmap">{"imports":{"three":"/sc01_3d/node_modules/three/build/three.module.js","three/addons/":"/sc01_3d/node_modules/three/examples/jsm/"}}</script></head><body><canvas id="gl" width="1280" height="720"></canvas>
<div class="lbl" style="left:16%">Casual_Male</div>
<div class="lbl" style="left:39%">Casual2_Male</div>
<div class="lbl" style="left:61%">Casual3_Male</div>
<div class="lbl" style="left:84%">UAL1_Standard</div>
<script type="module">
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const r = new THREE.WebGLRenderer({ canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true });
r.setSize(1280, 720, false); r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.25;
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x131d30);
scene.add(new THREE.HemisphereLight(0xe0f2fe, 0x1e293b, 1.4));
const key = new THREE.DirectionalLight(0xfff4df, 2.2); key.position.set(2, 4, 4); scene.add(key);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(20, 10), new THREE.MeshStandardMaterial({color:0x1e293b, roughness:0.7}));
floor.rotation.x = -Math.PI/2; scene.add(floor);
const cam = new THREE.PerspectiveCamera(36, 1280/720, 0.1, 30); cam.position.set(0, 1.15, 5.2); cam.lookAt(0, 0.90, 0);
const loader = new GLTFLoader();
const names = ['Casual_Male.glb', 'Casual2_Male.glb', 'Casual3_Male.glb', 'UAL1_Standard.glb'];
const info = {};
for (let i = 0; i < names.length; i++) {
  const g = await loader.loadAsync('/bedroom_3d_board/assets/characters/' + names[i]);
  const s = g.scene;
  const mats = [];
  s.traverse(n => {
    if (n.isMesh) {
      const m = n.material;
      mats.push(m?.name || n.name);
      if (/skin/i.test(m?.name || '')) {
        n.material = new THREE.MeshStandardMaterial({ color: 0xdfb08c, roughness: 0.78, metalness: 0.0 });
      }
      if (/eye|eyebrow/i.test(m?.name || '')) {
        n.material = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.4 });
      }
    }
  });
  s.updateMatrixWorld(true);
  const b = new THREE.Box3().setFromObject(s);
  const sz = b.getSize(new THREE.Vector3());
  s.scale.setScalar(1.72 / sz.y);
  s.updateMatrixWorld(true);
  const b2 = new THREE.Box3().setFromObject(s);
  s.position.set((i - 1.5) * 1.25, -b2.min.y, 0);
  s.rotation.y = 0.25;
  scene.add(s);
  info[names[i]] = { anims: g.animations.map(a=>a.name), mats: [...new Set(mats)] };
}
r.render(scene, cam);
window.__INFO = info;
</script></body></html>""", encoding="utf-8")

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class T(socketserver.ThreadingMixIn, socketserver.TCPServer):
    daemon_threads = True; allow_reuse_address = True

httpd = T(("127.0.0.1", 0), functools.partial(Q, directory=str(SERVE_ROOT)))
port = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe", headless=True, args=["--use-gl=angle","--use-angle=swiftshader-webgl","--enable-unsafe-swiftshader"])
        pg = b.new_page(viewport={"width":1280,"height":720})
        pg.goto(f"http://127.0.0.1:{port}/bedroom_3d_board/_casual_lineup.html", wait_until="networkidle")
        pg.wait_for_function("!!window.__INFO", timeout=30000)
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT))
        info = pg.evaluate("window.__INFO")
        for k, v in info.items():
            print(f"=== {k} ===")
            print("  ANIMS:", v["anims"][:12])
            print("  MATS: ", v["mats"])
        b.close()
finally:
    httpd.shutdown()
    HTML.unlink(missing_ok=True)
