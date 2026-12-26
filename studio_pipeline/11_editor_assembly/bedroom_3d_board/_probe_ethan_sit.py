import functools, http.server, socketserver, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

SERVE = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline\11_editor_assembly")
OUT = SERVE / "bedroom_3d_board" / "previews" / "ethan_aim_sit_check.png"
HTML = SERVE / "bedroom_3d_board" / "_probe_aim.html"
HTML.write_text("""<!DOCTYPE html><html><head><style>*{margin:0;padding:0}body{background:#0f172a;width:1280px;height:720px;overflow:hidden}</style>
<script type="importmap">{"imports":{"three":"/sc01_3d/node_modules/three/build/three.module.js","three/addons/":"/sc01_3d/node_modules/three/examples/jsm/"}}</script></head><body><canvas id="gl" width="1280" height="720"></canvas>
<script type="module">
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
const r=new THREE.WebGLRenderer({canvas:document.getElementById("gl"),antialias:true,preserveDrawingBuffer:true});
r.setSize(1280,720,false); r.outputColorSpace=THREE.SRGBColorSpace; r.toneMapping=THREE.ACESFilmicToneMapping; r.toneMappingExposure=1.1;
const scene=new THREE.Scene(); scene.background=new THREE.Color(0x162033);
scene.add(new THREE.HemisphereLight(0xdbeafe,0x1e293b,0.9));
const k=new THREE.DirectionalLight(0xffe4bc,2.4);k.position.set(2,4,3);scene.add(k);
const fl=new THREE.Mesh(new THREE.PlaneGeometry(8,8),new THREE.MeshStandardMaterial({color:0x273449,roughness:0.85}));fl.rotation.x=-Math.PI/2;scene.add(fl);
// Reference bed mattress box (top Y=0.56, front edge at X=0)
const bed=new THREE.Mesh(new THREE.BoxGeometry(1.4,0.56,1.4),new THREE.MeshStandardMaterial({color:0xcbd5e1,roughness:0.9}));bed.position.set(0.7,0.28,0);scene.add(bed);
const g=await new GLTFLoader().loadAsync("/bedroom_3d_board/assets/characters/ethan_casual.glb");
const hero=g.scene;
const keep=["Body","Hair","Outfit_original","Skin_original"];
hero.traverse(o=>{ if(o.isMesh) o.visible=keep.includes(o.name); });
hero.updateMatrixWorld(true);
const b=new THREE.Box3().setFromObject(hero);
hero.scale.setScalar(1.76/Math.max(0.01,b.getSize(new THREE.Vector3()).y));
hero.updateMatrixWorld(true);
scene.add(hero);
const bones={}; hero.traverse(o=>{if(o.isBone) bones[o.name]=o;});
const rest={}; Object.entries(bones).forEach(([n,o])=>{rest[n]={p:o.position.clone(),q:o.quaternion.clone()};});

// Bulletproof world-space limb aiming!
function aimBone(boneName, childName, targetWorldDir) {
  const bone = bones[boneName], child = bones[childName];
  if (!bone || !child) return;
  hero.updateMatrixWorld(true);
  const pB = new THREE.Vector3(), pC = new THREE.Vector3();
  bone.getWorldPosition(pB); child.getWorldPosition(pC);
  const curDir = pC.sub(pB).normalize();
  const tgtDir = targetWorldDir.clone().normalize();
  const dqWorld = new THREE.Quaternion().setFromUnitVectors(curDir, tgtDir);
  const qParentW = new THREE.Quaternion();
  bone.parent.getWorldQuaternion(qParentW);
  const qBoneW = new THREE.Quaternion();
  bone.getWorldQuaternion(qBoneW);
  qBoneW.premultiply(dqWorld);
  bone.quaternion.copy(qParentW.invert().multiply(qBoneW));
  hero.updateMatrixWorld(true);
}

// Pose Ethan seated facing -X cleanly on mattress edge (X=0, top Y=0.56)
Object.entries(bones).forEach(([n,o])=>{o.position.copy(rest[n].p);o.quaternion.copy(rest[n].q);});
hero.position.set(0,0,0);
hero.rotation.set(0, -Math.PI/2, 0);
hero.updateMatrixWorld(true);

const fwd  = new THREE.Vector3(-1, 0, 0);
const up   = new THREE.Vector3(0, 1, 0);
const left = new THREE.Vector3(0, 0, 1);  // hero's left side when facing -X

// Thighs straight forward (-X), slight natural hip spread & slight downward thigh slope
aimBone("mixamorigLeftUpLeg",  "mixamorigLeftLeg",  fwd.clone().addScaledVector(left,  0.10).addScaledVector(up, -0.04));
aimBone("mixamorigRightUpLeg", "mixamorigRightLeg", fwd.clone().addScaledVector(left, -0.10).addScaledVector(up, -0.04));
// Shins hanging cleanly straight down (-Y) with slight natural tuck
aimBone("mixamorigLeftLeg",    "mixamorigLeftFoot",  new THREE.Vector3(-0.08, -1, 0.04));
aimBone("mixamorigRightLeg",   "mixamorigRightFoot", new THREE.Vector3(-0.08, -1, -0.04));
// Feet flat horizontal pointing forward (-X)
aimBone("mixamorigLeftFoot",   "mixamorigLeftToeBase",  new THREE.Vector3(-1, -0.06, 0.08));
aimBone("mixamorigRightFoot",  "mixamorigRightToeBase", new THREE.Vector3(-1, -0.06, -0.08));
// Arms relaxed down from shoulders toward knees, forearms resting gently across thighs!
aimBone("mixamorigLeftArm",      "mixamorigLeftForeArm", new THREE.Vector3(-0.28, -0.92,  0.22));
aimBone("mixamorigRightArm",     "mixamorigRightForeArm",new THREE.Vector3(-0.28, -0.92, -0.22));
aimBone("mixamorigLeftForeArm",  "mixamorigLeftHand",    new THREE.Vector3(-0.88, -0.26, -0.35));
aimBone("mixamorigRightForeArm", "mixamorigRightHand",   new THREE.Vector3(-0.88, -0.26,  0.35));

hero.updateMatrixWorld(true);
const hipW = new THREE.Vector3(); bones["mixamorigHips"].getWorldPosition(hipW);
const footW = new THREE.Vector3(); bones["mixamorigLeftFoot"].getWorldPosition(footW);
// Seat hips at y=0.68 (top of mattress 0.56 + ~0.12 hip thickness), knees clearly clear of X=0 edge!
hero.position.set(0.24, 0.68 - hipW.y, 0);
hero.updateMatrixWorld(true);
const footFinal = new THREE.Vector3(); bones["mixamorigLeftFoot"].getWorldPosition(footFinal);
const kneeFinal = new THREE.Vector3(); bones["mixamorigLeftLeg"].getWorldPosition(kneeFinal);

r.setScissorTest(true);
const rp=(vp,pos,look)=>{r.setViewport(...vp);r.setScissor(...vp);const c=new THREE.PerspectiveCamera(40,vp[2]/vp[3],0.05,20);c.position.set(...pos);c.lookAt(...look);r.render(scene,c);};
rp([0,0,640,720],[0.0,0.92,2.75],[-0.08,0.72,0]);       // Side profile
rp([640,0,640,720],[-1.95,1.15,1.65],[0.02,0.72,0]);   // Front 3/4 view
window.__RES={hipY:0.68, knee:[+kneeFinal.x.toFixed(2),+kneeFinal.y.toFixed(2)], foot:[+footFinal.x.toFixed(2),+footFinal.y.toFixed(2)]};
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
        pg.goto(f'http://127.0.0.1:{h.server_address[1]}/bedroom_3d_board/_probe_aim.html',wait_until='load')
        pg.wait_for_function('!!window.__RES',timeout=60000)
        print("COORDS:", pg.evaluate("window.__RES"))
        pg.wait_for_timeout(200)
        pg.screenshot(path=str(OUT))
        b.close()
finally:
    h.shutdown()
    HTML.unlink(missing_ok=True)
