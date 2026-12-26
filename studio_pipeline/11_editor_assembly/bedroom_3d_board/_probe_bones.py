import functools, http.server, socketserver, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

SERVE_ROOT = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline\11_editor_assembly")
HTML = SERVE_ROOT / "bedroom_3d_board" / "_bone_probe.html"
HTML.write_text("""<!DOCTYPE html><html><head><script type="importmap">{"imports":{"three":"/sc01_3d/node_modules/three/build/three.module.js","three/addons/":"/sc01_3d/node_modules/three/examples/jsm/"}}</script></head><body><script type="module">
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const g = await new GLTFLoader().loadAsync('/bedroom_3d_board/assets/characters/readyplayer.me.glb');
const s = g.scene;
s.updateMatrixWorld(true);
const out = { bones: [] };
const hbox = new THREE.Box3().setFromObject(s);
out.bbox = { min: hbox.min.toArray(), max: hbox.max.toArray() };
s.traverse(o => {
  if (o.isBone && /Hips|Spine|Neck|Head|Shoulder|Arm|Leg|Foot|Toe/i.test(o.name)) {
    const wp = new THREE.Vector3(); o.getWorldPosition(wp);
    const q = new THREE.Quaternion(); o.getWorldQuaternion(q);
    out.bones.push({ name: o.name, wp: wp.toArray().map(n=>+n.toFixed(3)), rot: o.rotation.toArray().slice(0,3).map(n=>+n.toFixed(3)), q: q.toArray().map(n=>+n.toFixed(3)) });
  }
});
// Test LeftArm/RightArm drop + LeftLeg bend + Spine lean
function testBone(parentName, childName) {
  let p, c; s.traverse(o => { if (o.isBone && o.name===parentName) p=o; if (o.isBone && o.name===childName) c=o; });
  if (!p || !c) return [];
  const q0 = p.quaternion.clone();
  const res = [];
  for (const [ax, ang] of [['x',1.1],['x',-1.1],['z',1.1],['z',-1.1]]) {
    p.quaternion.copy(q0);
    if (ax==='x') p.rotateX(ang); else p.rotateZ(ang);
    s.updateMatrixWorld(true);
    const pw = new THREE.Vector3(); p.getWorldPosition(pw);
    const cw = new THREE.Vector3(); c.getWorldPosition(cw);
    res.push({ ax, ang, rel: cw.sub(pw).toArray().map(n=>+n.toFixed(3)) });
  }
  p.quaternion.copy(q0); s.updateMatrixWorld(true);
  return res;
}
out.tests = {
  LeftUpLeg: testBone('LeftUpLeg', 'LeftLeg'),
  LeftLeg: testBone('LeftLeg', 'LeftFoot'),
  LeftArm: testBone('LeftArm', 'LeftForeArm'),
  RightArm: testBone('RightArm', 'RightForeArm'),
  Spine1: testBone('Spine1', 'Neck'),
  Head: testBone('Head', 'HeadTop_End'),
};
window.__OUT = out;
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
        pg = b.new_page()
        pg.goto(f"http://127.0.0.1:{port}/bedroom_3d_board/_bone_probe.html", wait_until="networkidle")
        pg.wait_for_function("!!window.__OUT", timeout=30000)
        import json
        out = pg.evaluate("window.__OUT")
        print("BBOX:", out["bbox"])
        for bn, arr in out.get("tests", {}).items():
            print(f"=== {bn} ===")
            for t in arr: print(" ", t)
        print("BONES:", [x["name"] for x in out["bones"]])
        b.close()
finally:
    httpd.shutdown()
    HTML.unlink(missing_ok=True)
