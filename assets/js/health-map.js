// The 3D map: each state is a block whose height and colour show its figure.
import * as T from '../vendor/three.min.js';

// Turns longitude and latitude into flat map positions, about 10 units wide, centred on Nigeria.
export function project(p) { return [(p[0] - 8.67) * 0.835, (p[1] - 9.08) * 0.85]; }

export function createMap(box, shapes, on) {
  const renderer = new T.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(Math.min(2, devicePixelRatio));
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFShadowMap;
  const canvas = renderer.domElement; box.append(canvas);
  const label = document.createElement('p'); label.className = 'map-label'; label.hidden = true; box.append(label);

  const scene = new T.Scene(), camera = new T.PerspectiveCamera(30, 1, 0.1, 100), world = new T.Group();
  world.rotation.x = -Math.PI / 2; scene.add(world);
  scene.add(new T.HemisphereLight(0xffffff, 0xb9c9bf, 2.2));
  const sun = new T.DirectionalLight(0xffffff, 2.4); sun.position.set(-6, 11, 5); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -11, right: 11, top: 11, bottom: -11, near: 1, far: 40 }); sun.shadow.radius = 6; scene.add(sun);
  const ground = new T.Mesh(new T.PlaneGeometry(13, 11), new T.ShadowMaterial({ opacity: 0.16 })); ground.receiveShadow = true; ground.position.z = -0.01; world.add(ground);

  const blocks = {};
  for (const name in shapes) {
    const outline = shapes[name].map(poly => {
      const s = new T.Shape(poly[0].map(p => new T.Vector2(...project(p))));
      s.holes = poly.slice(1).map(h => new T.Path(h.map(p => new T.Vector2(...project(p))))); return s;
    });
    const shape = new T.ExtrudeGeometry(outline, { depth: 1, bevelEnabled: false });
    const cap = new T.MeshBasicMaterial(), side = new T.MeshLambertMaterial();
    const mesh = new T.Mesh(shape, [cap, side]); mesh.name = name; mesh.castShadow = true; mesh.scale.z = 0.05;
    const edge = new T.LineSegments(new T.EdgesGeometry(shape, 50), new T.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.75 }));
    mesh.add(edge); world.add(mesh);
    // Labels sit on the middle of the state's largest part.
    const ring = shapes[name].map(p => p[0]).sort((a, b) => b.length - a.length)[0].map(project);
    let area = 0, cx = 0, cy = 0;
    ring.forEach((a, i) => { const b = ring[(i + 1) % ring.length], c = a[0] * b[1] - b[0] * a[1]; area += c; cx += (a[0] + b[0]) * c; cy += (a[1] + b[1]) * c; });
    blocks[name] = { mesh, cap, side, edge, x: cx / (3 * area), y: cy / (3 * area), height: 0.05, goal: 0.05, color: new T.Color('#dfe7e2'), want: new T.Color('#dfe7e2') };
  }

  const controls = new T.OrbitControls(camera, canvas);
  controls.enableZoom = false; controls.enablePan = false; controls.enableDamping = true;
  controls.minPolarAngle = 0.05; controls.maxPolarAngle = 1.25; controls.target.set(0, 0, 0.35);
  canvas.style.touchAction = 'pan-y'; // a finger can still scroll the page
  let zoom = 1, frame = 0, selected = '', hovered = '', dead = false;

  function place() {
    const w = box.clientWidth, h = box.clientHeight; if (!w || !h) return;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.zoom = zoom * Math.min(1, camera.aspect / 1.5); camera.updateProjectionMatrix(); draw();
  }
  function home() { zoom = 1; camera.position.set(0, 9.8, 10.7); controls.target.set(0, 0, 0.35); controls.update(); place(); }
  function draw() { if (!frame && !dead) frame = requestAnimationFrame(step); }
  function step() {
    frame = 0; let moving = controls.update();
    for (const n in blocks) {
      const b = blocks[n], gap = b.goal - b.height;
      if (Math.abs(gap) > 0.004) { b.height += on.still ? gap : gap * 0.13; moving = true; } else b.height = b.goal;
      b.color.lerp(b.want, on.still ? 1 : 0.16);
      if (Math.abs(b.color.r - b.want.r) + Math.abs(b.color.g - b.want.g) + Math.abs(b.color.b - b.want.b) > 0.01) moving = true; else b.color.copy(b.want);
      b.mesh.scale.z = b.height; b.cap.color.copy(b.color); b.side.color.copy(b.color).multiplyScalar(0.72);
    }
    renderer.render(scene, camera); tag(); if (moving) draw();
  }
  function tag() {
    const n = hovered || selected, b = blocks[n]; label.hidden = !b; if (!b) return;
    const v = world.localToWorld(new T.Vector3(b.x, b.y, b.height)).project(camera);
    label.textContent = on.label(n);
    const x = (v.x + 1) / 2 * box.clientWidth, half = label.offsetWidth / 2 + 4;
    label.style.left = Math.max(half, Math.min(box.clientWidth - half, x)) + 'px'; label.style.top = Math.max(34, (1 - v.y) / 2 * box.clientHeight - 8) + 'px';
  }
  const ray = new T.Raycaster(), meshes = Object.values(blocks).map(b => b.mesh);
  function under(e) {
    const r = canvas.getBoundingClientRect();
    ray.setFromCamera(new T.Vector2((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2), camera);
    const hit = ray.intersectObjects(meshes, false)[0]; return hit ? hit.object.name : '';
  }
  let down = null;
  canvas.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
  canvas.addEventListener('pointerup', e => { if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 6) { const n = under(e); if (n) on.pick(n); } down = null; });
  canvas.addEventListener('pointermove', e => { if (e.buttons || e.pointerType === 'touch') return; const n = under(e); if (n !== hovered) { hovered = n; canvas.style.cursor = n ? 'pointer' : 'grab'; draw(); } });
  canvas.addEventListener('pointerleave', () => { hovered = ''; draw(); });
  controls.addEventListener('change', draw);
  const watch = new ResizeObserver(place); watch.observe(box);
  home();

  return {
    // looks: { state: { color, height 0 to 1, faint } }
    update(looks, pick) {
      selected = blocks[pick] ? pick : '';
      for (const n in blocks) {
        const b = blocks[n], l = looks[n];
        b.goal = 0.12 + l.height * 1.5; b.want.set(l.color);
        b.edge.material.color.set(n === selected ? '#12261b' : '#ffffff'); b.edge.material.opacity = n === selected ? 1 : l.faint ? 0.5 : 0.75;
      }
      draw();
    },
    zoom(k) { zoom = Math.max(0.7, Math.min(3, zoom * k)); place(); },
    home,
    ready() { on.still = true; if (frame) cancelAnimationFrame(frame); step(); on.still = on.calm; },
    destroy() { dead = true; cancelAnimationFrame(frame); watch.disconnect(); controls.dispose(); renderer.dispose(); canvas.remove(); label.remove(); }
  };
}
