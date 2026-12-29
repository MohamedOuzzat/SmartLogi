"use client";
import { useEffect, useRef } from "react";
import { FRAGMENT } from "./shader.frag";

const VERTEX = "attribute vec2 a; void main() { gl_Position = vec4(a, 0.0, 1.0); }";
const COLORS = new Float32Array(24); // u_colors[8], first 5 used (low to high)
COLORS.set([0.043, 0.059, 0.102, 0.192, 0.18, 0.506, 0.388, 0.4, 0.945, 0.78, 0.824, 0.996, 1, 1, 1]);
const STATIC: [string, number, number, number, number][] = [
  ["u_shape", 1.5, 0.4, 0.5, 0],
  ["u_surface", 2.4, 1.05, 0, 1],
  ["u_finish", 0, 0, 0, 0.03],
  ["u_transform", 1, 0, 0, 1],
  ["u_space", 0, 0, 0, 0], // cursor off
  ["u_cursor", 0, 4, 0, 0.46],
];

export function ShaderBackground() {
  const ref = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = ref.current!;
    const gl = canvas.getContext("webgl", { antialias: false });
    if (!gl) return; // the CSS colour behind stays visible

    const still = matchMedia("(prefers-reduced-motion: reduce)");
    let frame = 0;
    let scene: WebGLUniformLocation | null = null;
    const start = performance.now();

    function init() {
      const g = gl!;
      const program = g.createProgram()!;
      for (const [type, source] of [[g.VERTEX_SHADER, VERTEX], [g.FRAGMENT_SHADER, FRAGMENT]] as const) {
        const shader = g.createShader(type)!;
        g.shaderSource(shader, source);
        g.compileShader(shader);
        if (!g.getShaderParameter(shader, g.COMPILE_STATUS)) console.error(g.getShaderInfoLog(shader));
        g.attachShader(program, shader);
      }
      g.linkProgram(program);
      if (!g.getProgramParameter(program, g.LINK_STATUS)) return;
      g.useProgram(program);
      g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer());
      g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); // one fullscreen triangle
      const a = g.getAttribLocation(program, "a");
      g.enableVertexAttribArray(a);
      g.vertexAttribPointer(a, 2, g.FLOAT, false, 0, 0);
      g.uniform3fv(g.getUniformLocation(program, "u_colors[0]"), COLORS);
      for (const [name, ...v] of STATIC) g.uniform4f(g.getUniformLocation(program, name), ...v);
      scene = g.getUniformLocation(program, "u_scene");
    }

    function draw() {
      frame = 0;
      if (!scene) return;
      const ratio = Math.min(devicePixelRatio || 1, 2);
      const w = Math.round(canvas.clientWidth * ratio);
      const h = Math.round(canvas.clientHeight * ratio);
      if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; gl!.viewport(0, 0, w, h); }
      gl!.uniform4f(scene, w, h, ((performance.now() - start) / 1000) * 1.52, 5);
      gl!.drawArrays(gl!.TRIANGLES, 0, 3);
      if (!still.matches) play();
    }
    function play() { if (!frame && !document.hidden) frame = requestAnimationFrame(draw); }
    function pause() { cancelAnimationFrame(frame); frame = 0; }
    const onVisibility = () => (document.hidden ? pause() : play());
    const onLost = (e: Event) => { e.preventDefault(); pause(); scene = null; };
    const onRestored = () => { init(); play(); };

    init();
    draw();
    document.addEventListener("visibilitychange", onVisibility);
    window.addEventListener("resize", play);
    still.addEventListener("change", play);
    canvas.addEventListener("webglcontextlost", onLost);
    canvas.addEventListener("webglcontextrestored", onRestored);
    return () => {
      pause();
      document.removeEventListener("visibilitychange", onVisibility);
      window.removeEventListener("resize", play);
      still.removeEventListener("change", play);
      canvas.removeEventListener("webglcontextlost", onLost);
      canvas.removeEventListener("webglcontextrestored", onRestored);
    };
  }, []);

  return <div className="shader" aria-hidden><canvas ref={ref} /></div>;
}
