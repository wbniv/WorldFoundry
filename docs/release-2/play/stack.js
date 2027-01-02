// Jolt owns the nine blocks and the shot. WF reads their poses after each step.
import createBlocks from './blocks.js';

export async function blockStack() {
  const sim = await createBlocks();
  const canvas = document.getElementById('canvas');
  canvas.style.cursor = 'crosshair';
  let previous = 0, held = 0, fraction, aim, shots;
  function reset() {
    sim._reset_stack();
    shots = fraction = 0;
    aim = .74;
  }
  function fire(height) {
    sim._shoot(height);
    shots++;
  }
  canvas.addEventListener('click', event=>{
    // Intersect the viewing ray with the front of the stack in study_striker.py.
    const box = canvas.getBoundingClientRect();
    const right = (event.clientX-box.left-box.width/2)/box.height;
    const up = .5-(event.clientY-box.top)/box.height;
    const pan = Math.atan2(.82,5.6);
    const tilt = Math.atan2(3-1.32,Math.hypot(.82,5.6));
    const focal = Math.sqrt(3)/2;
    const forward = focal*Math.cos(tilt)+up*Math.sin(tilt);
    const distance = (5.6-.435)/(forward*Math.cos(pan)+right*Math.sin(pan));
    fire(Math.max(.74,3 + distance*(up*Math.cos(tilt)-focal*Math.sin(tilt))));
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
    if (pressed & 8192) aim = Math.min(2.34,aim+.4);
    if (pressed & 16384) aim = Math.max(.74,aim-.4);
    if (pressed & 1) fire(aim);
    fraction += dt*60;
    const steps = Math.floor(fraction);
    fraction -= steps;
    const ptr = sim._step_stack(steps);
    if (!ptr) throw Error('Block stack simulation failed');
    const values = sim.HEAPF32.subarray(ptr/4,ptr/4+60);
    for (let i=0;i<values.length;i++) write(800+i,values[i]);
    if (!shots) {
      write(854,-4.6);
      write(855,0);
      write(856,aim);
    }
    write(799,1);
    write(730,shots);
  }};
}
