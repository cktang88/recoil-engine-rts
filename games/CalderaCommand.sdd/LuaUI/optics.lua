-- Composite before the HUD so fonts, health bars and orders stay sharp.
local optics = {}
local shader, prefilter, scene, depth, radiance
local width, height
local inactive = not (gl.CreateShader and gl.CopyToTexture and gl.GenerateMipmap)

local function release()
  if scene then gl.DeleteTexture(scene) end
  if depth then gl.DeleteTexture(depth) end
  if radiance then gl.DeleteTexture(radiance) end
  scene,depth,radiance=nil,nil,nil
end

local function resize(w,h)
  release()
  width,height=w,h
  scene=gl.CreateTexture(w,h,{
    format=GL.RGBA8,min_filter=GL.LINEAR_MIPMAP_LINEAR,mag_filter=GL.LINEAR,
    wrap_s=GL.CLAMP_TO_EDGE,wrap_t=GL.CLAMP_TO_EDGE,
  })
  depth=gl.CreateTexture(w,h,{
    format=GL.DEPTH_COMPONENT24,min_filter=GL.NEAREST,mag_filter=GL.NEAREST,
    wrap_s=GL.CLAMP_TO_EDGE,wrap_t=GL.CLAMP_TO_EDGE,
  })
  if prefilter then
    radiance=gl.CreateTexture(math.max(1,math.floor(w/2)),math.max(1,math.floor(h/2)),{
      format=GL.RGBA8,fbo=true,min_filter=GL.LINEAR_MIPMAP_LINEAR,mag_filter=GL.LINEAR,
      wrap_s=GL.CLAMP_TO_EDGE,wrap_t=GL.CLAMP_TO_EDGE,
    })
    if radiance then Spring.Echo("CALDERA bloom online") end
  end
  if not (scene and depth) then
    Spring.Echo("Caldera Command: screen effects unavailable at this resolution")
    inactive=true
    release()
  end
end

local function extract()
  gl.UseShader(prefilter)
  gl.Texture(0,scene)
  gl.Uniform("pixel",1/width,1/height)
  gl.TexRect(-1,-1,1,1,0,0,1,1)
  gl.UseShader(0)
end

local shocks={}
local cfg=VFS.Include("config.lua")
function optics.shock(id,def)
  if not def or not UnitDefs[def] then return end
  local name=UnitDefs[def].name
  local unit=cfg.roster[name] or cfg.industry[name]
  if not unit and name~="citadel" then return end
  local x,y,z=Spring.GetUnitViewPosition(id,true)
  if not x then return end
  local span=unit and unit.radius or 105
  if #shocks>=6 then table.remove(shocks,1) end
  shocks[#shocks+1]={x,y,z,Spring.GetGameFrame(),span}
end

local function pressureWaves(h,menu)
  if menu then shocks={} end
  local frame=Spring.GetGameFrame()+Spring.GetFrameTimeOffset()
  local focal=.5*h/math.tan(math.rad(.5*Spring.GetCameraFOV()))
  local cx,cy,cz=Spring.GetCameraPosition()
  local count=0
  for i=#shocks,1,-1 do
    local e=shocks[i]
    local age=(frame-e[4])/(12+e[5]*.18)
    if age>=1 then
      table.remove(shocks,i)
    else
      local x,y,depth=Spring.WorldToScreenCoords(e[1],e[2],e[3])
      local distance=math.sqrt((cx-e[1])^2+(cy-e[2])^2+(cz-e[3])^2)
      local span=focal*e[5]/math.max(20,distance)
      if depth>0 and depth<1 and span>4 then
        gl.Uniform("wave["..count.."]",x,y,span,math.max(0,age))
        count=count+1
      end
    end
  end
  gl.UniformInt("waveCount",count)
end

function optics.draw(w,h,menu,focus)
  if inactive or w<1 or h<1 then return end
  if not shader then
    local vertex=VFS.LoadFile("shaders/optics.vert")
    shader=gl.CreateShader({
      vertex=vertex,fragment=VFS.LoadFile("shaders/optics.frag"),
      uniformInt={scene=0,depth=1,radiance=2},
      uniformFloat={clipScale=Platform.glSupportClipSpaceControl and 1 or 2},
    })
    if not shader then
      Spring.Echo("Caldera Command: screen effects disabled",gl.GetShaderLog())
      inactive=true
      return
    end
    if gl.RenderToTexture then
      prefilter=gl.CreateShader({
        vertex=vertex,fragment=VFS.LoadFile("shaders/radiance.frag"),
        uniformInt={scene=0},
      })
      if not prefilter then Spring.Echo("Caldera Command: bloom disabled",gl.GetShaderLog()) end
    end
    Spring.Echo("CALDERA optics online")
  end
  if w~=width or h~=height then resize(w,h) end
  if inactive then return end

  gl.CopyToTexture(depth,0,0,0,0,w,h)
  gl.CopyToTexture(scene,0,0,0,0,w,h)
  gl.GenerateMipmap(scene)
  gl.Blending(false)
  if radiance then
    gl.RenderToTexture(radiance,extract)
    gl.GenerateMipmap(radiance)
  end
  gl.Texture(0,scene)
  gl.Texture(1,depth)
  gl.Texture(2,radiance or scene)
  gl.UseShader(shader)
  gl.UniformMatrix("invProj","projectioninverse")
  gl.UniformMatrix("invView","viewinverse")
  gl.Uniform("cameraPos",Spring.GetCameraPosition())
  gl.Uniform("mapSize",Game.mapSizeX,Game.mapSizeZ)
  gl.Uniform("pixel",1/w,1/h)
  gl.Uniform("bloom",radiance and 1 or 0)
  gl.Uniform("showcase",menu and 1 or 0)
  gl.Uniform("focus",focus)
  pressureWaves(h,menu)
  gl.Uniform("seconds",Spring.GetGameFrame()/30)
  gl.TexRect(0,0,w,h,0,0,1,1)
  gl.UseShader(0)
  gl.Texture(2,false)
  gl.Texture(1,false)
  gl.Texture(0,false)
  gl.Blending(GL.SRC_ALPHA,GL.ONE_MINUS_SRC_ALPHA)
end

function optics.shutdown()
  release()
  if shader then gl.DeleteShader(shader) end
  if prefilter then gl.DeleteShader(prefilter) end
  shader,prefilter,width,height=nil,nil,nil,nil
end
return optics
