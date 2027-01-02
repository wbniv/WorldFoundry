// The browser runs the Jolt sample and feeds the solved poses to WF.
// View parameters match study_striker.py. WF looks along +Y with +X to the right.
import createBlocks from './blocks.js';

export async function blockStack() {
  const sim = await createBlocks();
  const canvas = document.getElementById('canvas');
  canvas.style.cursor = 'crosshair';
  let previous = 0, held = 0, fraction = 0, aim = 0, shots = 0;
  function reset() {
    sim._reset_stack();
    shots = fraction = aim = 0;
  }
  function fire(x,z) {
    sim._shoot(x,z);
    shots++;
  }
  canvas.addEventListener('click', event=>{
    const box = canvas.getBoundingClientRect();
    const right = (event.clientX-box.left-box.width/2)/box.height;
    const up = .5-(event.clientY-box.top)/box.height;
    const tilt = Math.atan2(3.5-1.95,6.6);
    const focal = Math.sqrt(3)/2;
    const distance = (6.6-.69)/(focal*Math.cos(tilt)+up*Math.sin(tilt));
    const x = distance*right;
    const z = 3.5 + distance*(up*Math.cos(tilt)-focal*Math.sin(tilt));
    // Back-project from the front faces to the plane used by the launcher.
    fire(x*5/(5-.69), Math.max(.2,z));
  });
  reset();
  return {tick() {
    const read = window.Module._wf_read_mailbox, write = window.Module._wf_write_mailbox;
    const now = read(710), keys = read(716);
    const dt = Math.min(.1, Math.max(0,now-previous));
    previous = now;
    const pressed = keys & ~held;
    held = keys;
    if (pressed & 4096) reset();
    if (pressed & 8192) aim = Math.min(2.115,aim+.705);
    if (pressed & 16384) aim = Math.max(-2.115,aim-.705);
    if (pressed & 1) fire(aim,2.08);
    fraction += dt*60;
    const steps = Math.floor(fraction);
    fraction -= steps;
    const ptr = sim._step_stack(steps);
    if (!ptr) throw Error('Block stack simulation failed');
    const values = sim.HEAPF32.subarray(ptr/4,ptr/4+78);
    for (let i=0;i<values.length;i++) write(800+i,values[i]);
    if (!shots) {
      write(872,aim);
      write(873,-1.55);
      write(874,.45);
    }
    write(799,1);
    write(730,shots);
  }};
}
