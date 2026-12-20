"""Draw the shipping ES shaders in WebGL 2, including a restored context."""
import shutil

import pytest

from test_style_shader_compile import BACKEND, _shader, variants


def test_impasto_webgl():
    playwright = pytest.importorskip("playwright.sync_api")
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        pytest.skip("Chrome or Chromium required")
    source = BACKEND.read_text()
    header = _shader("kShaderHeader", source.split("#else\nstatic const char* kShaderHeader", 1)[0])
    programs = [
        [header + defines + _shader(stage, source) for stage in ("kVS", "kFS")]
        for defines in variants() if "WF_IMPASTO" in defines or "WF_SKYI" in defines
    ]
    with playwright.sync_playwright() as runner:
        browser = runner.chromium.launch(
            executable_path=chrome, args=["--enable-unsafe-swiftshader", "--use-angle=swiftshader"]
        )
        page = browser.new_page()
        result = page.evaluate("""async programs => {
            const canvas = document.createElement("canvas");
            canvas.width = canvas.height = 16;
            const gl = canvas.getContext("webgl2");
            function draw([vs,fs]) {
                const p = gl.createProgram();
                for (const [stage,source] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]) {
                    const shader = gl.createShader(stage);
                    gl.shaderSource(shader,source);
                    gl.compileShader(shader);
                    if (!gl.getShaderParameter(shader,gl.COMPILE_STATUS))
                        throw Error(gl.getShaderInfoLog(shader));
                    gl.attachShader(p,shader);
                }
                gl.linkProgram(p);
                if (!gl.getProgramParameter(p,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p));
                gl.useProgram(p);
                const loc = name => gl.getUniformLocation(p,"u_"+name);
                function attribute(index, values) {
                    gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
                    gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(values),gl.STATIC_DRAW);
                    gl.enableVertexAttribArray(index);
                    gl.vertexAttribPointer(index,2,gl.FLOAT,false,0,0);
                }
                attribute(0,[-1,-1,3,-1,-1,3]);
                attribute(2,[0,0,2,0,0,2]);
                gl.vertexAttrib3f(1,1,1,1);
                gl.vertexAttrib3f(3,0,0,1);
                gl.vertexAttrib1f(4,1);
                for (const [unit,pixel] of [[0,[100,100,140,255]],[2,[200,128,248,255]]]) {
                    gl.activeTexture(gl.TEXTURE0+unit);
                    gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
                    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,
                                  new Uint8Array(pixel));
                    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
                }
                gl.uniform1i(loc("relief"),2);
                gl.uniform4f(loc("reliefUV"),1,1,0,0);
                gl.uniform3f(loc("middleBlue"),0.3,0.5,0.7);
                gl.uniform1i(loc("lighting"),1);
                gl.uniform3f(loc("light_color[0]"),1,1,1);
                for (const name of ["mvp","mv"])
                    gl.uniformMatrix4fv(loc(name),false,[1,0,0,0,0,1,0,0,0,0,1,0,0,0,name==="mv"?-2:0,1]);
                function pixel(x,y,z,light=0.8) {
                    gl.uniform3f(loc("light_dir[0]"),light,0,0.6);
                    gl.uniform3f(loc("impasto"),x,y,z);
                    gl.drawArrays(gl.TRIANGLES,0,3);
                    const data = new Uint8Array(4);
                    gl.readPixels(8,8,1,1,gl.RGBA,gl.UNSIGNED_BYTE,data);
                    if (gl.getError()) throw Error("WebGL draw failed");
                    return data[0];
                }
                return vs.includes("#define WF_SKYI")
                    ? [pixel(12,0,0),pixel(12,0.95,0),pixel(0,0.95,0),pixel(0,0.95,1)]
                    : [pixel(0,0,0),pixel(1,0,0),pixel(1,0,0,-0.8)];
            }
            const first = programs.map(draw);
            const ext = gl.getExtension("WEBGL_lose_context");
            await new Promise((resolve,reject)=>{
                const timer = setTimeout(()=>reject(Error("context restore timed out")),30000);
                canvas.addEventListener("webglcontextlost", e => { e.preventDefault(); setTimeout(()=>ext.restoreContext(),50); });
                canvas.addEventListener("webglcontextrestored", () => {clearTimeout(timer);resolve();});
                ext.loseContext();
            });
            return [first,programs.map(draw)];
        }""", programs)
        browser.close()
    first, restored = result
    assert first == restored
    (flat, facing, away), (noon, shaded, lit, star) = first
    assert facing > flat > away
    assert shaded < noon < lit < star
