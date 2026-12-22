"use client";

import { useEffect, useRef } from "react";
import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";

export type LayoutKey = "tasting" | "game" | "gallery";

type Props = {
  layout: LayoutKey;
  showFlow: boolean;
  onSelect: (id: string) => void;
};

const C = {
  anchor: "#051c2c",
  beacon: "#fed141",
  horizon: "#003c71",
  canvas: "#f5e1a4",
  coral: "#e9503e",
};

function signTexture(title: string, subtitle: string, bg = C.horizon, accent = C.beacon) {
  const canvas = document.createElement("canvas");
  canvas.width = 1024;
  canvas.height = 640;
  const x = canvas.getContext("2d")!;
  x.fillStyle = bg;
  x.fillRect(0, 0, canvas.width, canvas.height);
  x.fillStyle = accent;
  x.beginPath();
  x.moveTo(0, 430);
  x.bezierCurveTo(220, 340, 420, 540, 640, 410);
  x.bezierCurveTo(790, 325, 900, 430, 1024, 350);
  x.lineTo(1024, 640);
  x.lineTo(0, 640);
  x.fill();
  x.strokeStyle = C.canvas;
  x.globalAlpha = 0.22;
  x.lineWidth = 7;
  for (let i = -200; i < 1100; i += 100) {
    x.beginPath();
    x.arc(i, 230, 145, 0.15, Math.PI - 0.15);
    x.stroke();
  }
  x.globalAlpha = 1;
  x.textAlign = "center";
  x.textBaseline = "middle";
  x.fillStyle = C.canvas;
  x.font = "88px Bronco, Impact, sans-serif";
  x.fillText(title.toUpperCase(), 512, 210);
  x.fillStyle = bg === C.canvas ? C.anchor : C.canvas;
  x.font = "600 28px Arial, sans-serif";
  x.fillText(subtitle.toUpperCase(), 512, 305);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 8;
  return texture;
}

function wheelTexture() {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 1024;
  const x = canvas.getContext("2d")!;
  const colors = [C.beacon, C.coral, C.canvas, "#55b7d7", C.beacon, C.canvas];
  for (let i = 0; i < 6; i++) {
    x.beginPath();
    x.moveTo(512, 512);
    x.arc(512, 512, 475, (i * Math.PI) / 3, ((i + 1) * Math.PI) / 3);
    x.closePath();
    x.fillStyle = colors[i];
    x.fill();
  }
  x.beginPath();
  x.arc(512, 512, 480, 0, Math.PI * 2);
  x.strokeStyle = C.anchor;
  x.lineWidth = 45;
  x.stroke();
  x.beginPath();
  x.arc(512, 512, 95, 0, Math.PI * 2);
  x.fillStyle = C.horizon;
  x.fill();
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  return texture;
}

export function BoothScene({ layout, showFlow, onSelect }: Props) {
  const mountRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const mount = mountRef.current;
    if (!mount) return;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(C.anchor);
    scene.fog = new THREE.Fog(C.anchor, 8, 15);

    const camera = new THREE.PerspectiveCamera(34, mount.clientWidth / mount.clientHeight, 0.1, 100);
    camera.position.set(5.5, 3.8, 5.8);
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(mount.clientWidth, mount.clientHeight);
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    mount.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.07;
    controls.target.set(0, 1.15, 0);
    controls.minDistance = 4.2;
    controls.maxDistance = 10;
    controls.maxPolarAngle = Math.PI / 2.02;

    scene.add(new THREE.HemisphereLight(0xf5e1a4, 0x051c2c, 2.2));
    const key = new THREE.DirectionalLight(0xffffff, 3.4);
    key.position.set(4, 7, 5);
    key.castShadow = true;
    scene.add(key);
    const glow = new THREE.PointLight(0xfed141, 12, 7);
    glow.position.set(0, 2.2, 1.4);
    scene.add(glow);

    const root = new THREE.Group();
    scene.add(root);
    const textureLoader = new THREE.TextureLoader();
    const artworkFiles: Record<string, string> = {
      header: "/artwork/01-booth-header.webp",
      backdrop: "/artwork/02-main-backdrop.webp",
      product: "/artwork/03-product-standee.webp",
      checkin: "/artwork/04-checkin-standee.webp",
      cutout: "/artwork/05-captain-cutout.webp",
      tablecloth: "/artwork/06-tablecloth-front.webp",
      wheel: "/artwork/07-wheel-face.webp",
    };
    const applyArtwork = (mesh: THREE.Mesh, id: string) => {
      const url = artworkFiles[id];
      if (!url) return;
      textureLoader.load(url, (texture) => {
        texture.colorSpace = THREE.SRGBColorSpace;
        texture.anisotropy = Math.min(renderer.capabilities.getMaxAnisotropy(), 8);
        const mat = mesh.material as THREE.MeshStandardMaterial;
        if (mat.map) mat.map.dispose();
        mat.map = texture;
        mat.color.set(0xffffff);
        mat.needsUpdate = true;
      });
    };
    const material = (color: string, roughness = 0.76) => new THREE.MeshStandardMaterial({ color, roughness });
    const box = (size: [number, number, number], pos: [number, number, number], color: string) => {
      const mesh = new THREE.Mesh(new THREE.BoxGeometry(...size), material(color));
      mesh.position.set(...pos);
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      root.add(mesh);
      return mesh;
    };

    box([3.5, 0.12, 3.5], [0, -0.08, 0], C.canvas);
    const grid = new THREE.GridHelper(12, 24, 0x315364, 0x173949);
    grid.position.y = -0.13;
    scene.add(grid);
    [[-1.5, -1.5], [1.5, -1.5], [-1.5, 1.5], [1.5, 1.5]].forEach(([x, z]) =>
      box([0.08, 2.65, 0.08], [x, 1.28, z], C.canvas),
    );
    box([3.2, 0.1, 3.2], [0, 2.62, 0], C.canvas);
    const roof = box([3.35, 0.08, 3.35], [0, 2.74, 0], C.beacon);
    roof.rotation.z = 0.015;

    const panel = (
      id: string,
      size: [number, number],
      pos: [number, number, number],
      title: string,
      subtitle: string,
      bg?: string,
      accent?: string,
    ) => {
      const mesh = new THREE.Mesh(
        new THREE.PlaneGeometry(...size),
        new THREE.MeshStandardMaterial({ map: signTexture(title, subtitle, bg, accent), roughness: 0.64 }),
      );
      mesh.position.set(...pos);
      mesh.userData.hotspot = id;
      root.add(mesh);
      applyArtwork(mesh, id);
      return mesh;
    };

    panel("backdrop", [3, 1.714], [0, 1, -1.47], "Ahoy!", "Welcome aboard");
    panel("header", [3, 0.45], [0, 2.38, 1.51], "Steersman", "Steer your own way", C.beacon, C.horizon);
    const product = panel("product", [0.8, 2], [-1.35, 1.03, -0.72], "Our crew", "Craft beer + hard soda", C.canvas, C.beacon);
    const checkin = panel("checkin", [0.8, 2], [1.35, 1.03, -0.72], "Spin", "Win the goods", C.coral, C.beacon);

    const table = new THREE.Group();
    const tabletop = new THREE.Mesh(new THREE.BoxGeometry(1.65, 0.08, 0.72), material(C.anchor));
    tabletop.position.y = 0.92;
    table.add(tabletop);
    const cloth = new THREE.Mesh(new THREE.BoxGeometry(1.58, 0.82, 0.66), material(C.beacon));
    cloth.position.y = 0.47;
    cloth.userData.hotspot = "tablecloth";
    table.add(cloth);
    const clothArtwork = new THREE.Mesh(
      new THREE.PlaneGeometry(1.54, 0.64),
      new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.76 }),
    );
    clothArtwork.position.set(0, 0.47, 0.336);
    clothArtwork.userData.hotspot = "tablecloth";
    table.add(clothArtwork);
    applyArtwork(clothArtwork, "tablecloth");
    root.add(table);
    for (let i = 0; i < 5; i++) {
      const can = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.28, 20), material([C.coral, C.canvas, C.horizon, "#55b7d7", C.beacon][i]));
      can.position.set(-0.48 + i * 0.24, 1.1, 0);
      table.add(can);
    }

    const wheel = new THREE.Group();
    const disc = new THREE.Mesh(
      new THREE.CircleGeometry(0.48, 64),
      new THREE.MeshStandardMaterial({ map: wheelTexture(), roughness: 0.55, side: THREE.DoubleSide }),
    );
    disc.position.y = 1.25;
    disc.userData.hotspot = "wheel";
    wheel.add(disc);
    applyArtwork(disc, "wheel");
    const pole = new THREE.Mesh(new THREE.BoxGeometry(0.08, 1.45, 0.08), material(C.canvas));
    pole.position.y = 0.65;
    pole.position.z = -0.06;
    wheel.add(pole);
    const foot = new THREE.Mesh(new THREE.BoxGeometry(0.78, 0.08, 0.35), material(C.anchor));
    foot.position.y = 0.04;
    wheel.add(foot);
    root.add(wheel);

    const cutout = new THREE.Mesh(
      new THREE.PlaneGeometry(1.5, 1.5),
      new THREE.MeshStandardMaterial({ transparent: true, alphaTest: 0.08, side: THREE.DoubleSide }),
    );
    applyArtwork(cutout, "cutout");
    cutout.position.y = 0.78;
    cutout.userData.hotspot = "cutout";
    root.add(cutout);

    const flow = new THREE.Group();
    const pointsByLayout: Record<LayoutKey, THREE.Vector3[]> = {
      tasting: [new THREE.Vector3(0, 0.03, 2.4), new THREE.Vector3(0, 0.03, 0.7), new THREE.Vector3(1.1, 0.03, -0.25), new THREE.Vector3(0, 0.03, -1.1)],
      game: [new THREE.Vector3(1.35, 0.03, 2.4), new THREE.Vector3(1.1, 0.03, 0.2), new THREE.Vector3(0, 0.03, 0.45), new THREE.Vector3(-0.9, 0.03, -1.0)],
      gallery: [new THREE.Vector3(-1.2, 0.03, 2.4), new THREE.Vector3(-1.15, 0.03, -0.65), new THREE.Vector3(0, 0.03, -1.2), new THREE.Vector3(1.15, 0.03, -0.65)],
    };
    const curve = new THREE.CatmullRomCurve3(pointsByLayout[layout]);
    const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 50, 0.026, 8, false), material(C.coral, 0.45));
    flow.add(tube);
    pointsByLayout[layout].slice(1).forEach((p) => {
      const arrow = new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.22, 4), material(C.coral));
      arrow.position.copy(p);
      arrow.rotation.x = Math.PI / 2;
      flow.add(arrow);
    });
    root.add(flow);
    flow.visible = showFlow;

    const layouts: Record<LayoutKey, { table: [number, number, number]; wheel: [number, number, number]; cutout: [number, number, number]; productR: number; checkR: number }> = {
      tasting: { table: [0, 0, 0.72], wheel: [1.12, 0, 0.2], cutout: [-0.7, 0, 0.25], productR: 0.13, checkR: -0.13 },
      game: { table: [-0.35, 0, 0.38], wheel: [1.05, 0, 0.72], cutout: [-0.7, 0, -0.2], productR: 0.22, checkR: -0.4 },
      gallery: { table: [0, 0, -0.12], wheel: [1.18, 0, -0.58], cutout: [-0.7, 0, 0.65], productR: 0.43, checkR: -0.43 },
    };
    const chosen = layouts[layout];
    table.position.set(...chosen.table);
    wheel.position.set(...chosen.wheel);
    cutout.position.x = chosen.cutout[0];
    cutout.position.z = chosen.cutout[2];
    product.rotation.y = chosen.productR;
    checkin.rotation.y = chosen.checkR;

    const raycaster = new THREE.Raycaster();
    const pointer = new THREE.Vector2();
    const hit = (event: PointerEvent) => {
      const rect = renderer.domElement.getBoundingClientRect();
      pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
      pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;
      raycaster.setFromCamera(pointer, camera);
      return raycaster.intersectObjects(root.children, true).find((i) => i.object.userData.hotspot);
    };
    const onMove = (e: PointerEvent) => { renderer.domElement.style.cursor = hit(e) ? "pointer" : "grab"; };
    const onDown = (e: PointerEvent) => {
      const found = hit(e);
      if (found) onSelect(found.object.userData.hotspot);
    };
    renderer.domElement.addEventListener("pointermove", onMove);
    renderer.domElement.addEventListener("pointerdown", onDown);

    const resize = () => {
      if (!mount) return;
      camera.aspect = mount.clientWidth / mount.clientHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(mount.clientWidth, mount.clientHeight);
    };
    window.addEventListener("resize", resize);
    let frame = 0;
    const animate = () => {
      frame = requestAnimationFrame(animate);
      controls.update();
      disc.rotation.z += 0.0015;
      renderer.render(scene, camera);
    };
    animate();

    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("resize", resize);
      renderer.domElement.removeEventListener("pointermove", onMove);
      renderer.domElement.removeEventListener("pointerdown", onDown);
      controls.dispose();
      renderer.dispose();
      scene.traverse((obj) => {
        if (obj instanceof THREE.Mesh) {
          obj.geometry.dispose();
          const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
          mats.forEach((m) => {
            if (m instanceof THREE.MeshStandardMaterial && m.map) m.map.dispose();
            m.dispose();
          });
        }
      });
      mount.removeChild(renderer.domElement);
    };
  }, [layout, showFlow, onSelect]);

  return <div className="booth-canvas" ref={mountRef} aria-label="Mô hình 3D booth Steersman có thể xoay và phóng to" />;
}
