-- Compare the depth already saved for the ground lights to the depth just
-- after the hulls. That gives the silhouettes of visible parts, including
-- holes in the rig, without drawing a second copy of the army.
local contours={}
local shader,depth,width,height
function contours.start()
  if not (gl.CreateTexture and gl.CopyToTexture) then return end
  shader=gl.CreateShader({
    vertex=[[#version 150 compatibility
      void main(){ gl_Position=vec4(gl_Vertex.xy,0.,1.); }]],
    fragment=VFS.LoadFile("shaders/contour.frag"),
    uniformInt={ground=0,hulls=1},
    uniformFloat={clipScale=Platform.glSupportClipSpaceControl and 1 or 2},
  })
  if not shader then Spring.Echo("Caldera Command: contours disabled",gl.GetShaderLog()) end
end

local function screen()
  gl.Vertex(-1,-1) gl.Vertex(3,-1) gl.Vertex(-1,3)
end
function contours.draw(ground)
  if not (shader and ground) then return end
  local w,h=gl.GetViewSizes()
  if width~=w or height~=h then
    if depth then gl.DeleteTexture(depth) end
    depth=gl.CreateTexture(w,h,{
      format=GL.DEPTH_COMPONENT24,min_filter=GL.NEAREST,mag_filter=GL.NEAREST,
      wrap_s=GL.CLAMP_TO_EDGE,wrap_t=GL.CLAMP_TO_EDGE,
    })
    width,height=w,h
    if depth then Spring.Echo("CALDERA contours online",w,h) end
  end
  if not depth then return end
  gl.CopyToTexture(depth,0,0,0,0,w,h)
  gl.Texture(0,ground)
  gl.Texture(1,depth)
  gl.UseShader(shader)
  gl.UniformMatrix("invProj","projectioninverse")
  gl.Uniform("pixel",1/w,1/h)
  gl.Blending(GL.SRC_ALPHA,GL.ONE_MINUS_SRC_ALPHA)
  gl.BeginEnd(GL.TRIANGLES,screen)
  gl.Blending(false)
  gl.UseShader(0)
  gl.Texture(1,false)
  gl.Texture(0,false)
end
function contours.release()
  if depth then gl.DeleteTexture(depth) end
  if shader then gl.DeleteShader(shader) end
end
return contours
