// Count actual calls made on this canvas, including any additional WebGL passes.
export function drawMeter(canvas) {
  const context = canvas.getContext;
  let calls = 0, triangles = 0;
  canvas.getContext = function(...args) {
    const gl = context.apply(this,args);
    if (!gl || args[0] !== 'webgl2') return gl;
    this.getContext = context;
    for (const key of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced']) {
      const draw = gl[key];
      gl[key] = function(...args) {
        calls++;
        const instances = key.endsWith('Instanced') ? args[args.length-1] : 1;
        const count = key.startsWith('drawElements') ? args[1] : args[2];
        if (args[0] === gl.TRIANGLES) triangles += Math.floor(count/3)*instances;
        return draw.apply(this,args);
      };
    }
    return gl;
  };
  return () => {
    const stats = {calls,triangles};
    calls = triangles = 0;
    return stats;
  };
}
