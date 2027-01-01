// Count actual calls made on this canvas, including any additional WebGL passes.
export function drawMeter(canvas) {
  const context = canvas.getContext;
  let calls = 0, triangles = 0, assignments = 0;
  canvas.getContext = function(...args) {
    const gl = context.apply(this,args);
    if (!gl || args[0] !== 'webgl2') return gl;
    this.getContext = context;
    // The scene-lighting pass uploads the number of active fixtures as u_count.
    // A value remains in effect until that program receives another upload.
    const locations = new WeakMap(), lamps = new WeakMap();
    const {getUniformLocation,uniform1i,useProgram} = gl;
    let current;
    gl.getUniformLocation = function(program,name) {
      const location = getUniformLocation.call(this,program,name);
      if (location && name === 'u_count') locations.set(location,program);
      return location;
    };
    gl.uniform1i = function(location,value) {
      if (locations.has(location)) lamps.set(locations.get(location),value);
      return uniform1i.call(this,location,value);
    };
    gl.useProgram = function(program) {
      current = program;
      return useProgram.call(this,program);
    };
    for (const key of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced']) {
      const draw = gl[key];
      gl[key] = function(...args) {
        calls++;
        assignments += lamps.get(current) || 0;
        const instances = key.endsWith('Instanced') ? args[args.length-1] : 1;
        const count = key.startsWith('drawElements') ? args[1] : args[2];
        if (args[0] === gl.TRIANGLES) triangles += Math.floor(count/3)*instances;
        return draw.apply(this,args);
      };
    }
    return gl;
  };
  return () => {
    const stats = {calls,triangles,assignments};
    calls = triangles = assignments = 0;
    return stats;
  };
}
