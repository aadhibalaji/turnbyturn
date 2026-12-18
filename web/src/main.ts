import { WebGLRenderer } from "three";

// Placeholder only: an empty cream canvas. The graph scene arrives in M10,
// and it will draw solver traces, never states invented here.
const CREAM = 0xf7f1e3;

const canvas = document.querySelector<HTMLCanvasElement>("#scene");
if (!canvas) throw new Error("missing #scene canvas");

const renderer = new WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(window.devicePixelRatio);
renderer.setClearColor(CREAM);

function draw(): void {
  renderer.setSize(window.innerWidth, window.innerHeight, false);
  renderer.clear();
}

window.addEventListener("resize", draw);
draw();
