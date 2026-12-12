-- Thin additive sprites in world space. The terrain and other hulls occlude
-- every sample, so rear arcs and motes disappear naturally as the view turns.
local S=Spring
local cfg=VFS.Include("config.lua")
local time,eye,right,up
local colors={[-1]={1,.59,.11},[0]={.05,.67,1},[1]={1,.125,.04}}
local vertex,uv=gl.Vertex,gl.TexCoord
local sin,cos=math.sin,math.cos

-- The last tile is a radial falloff. A narrow billboard along the world Y
-- axis yields a light column, while camera-facing quads form soft pinpricks.
local function glow(x,y,z,w,h,vertical)
  local ax,ay,az=w*right[1],w*right[2],w*right[3]
  local bx,by,bz=h*up[1],h*up[2],h*up[3]
  if vertical then bx,by,bz=0,h,0 end
  uv(.751,.004) vertex(x-ax-bx,y-ay-by,z-az-bz)
  uv(.999,.004) vertex(x+ax-bx,y+ay-by,z+az-bz)
  uv(.999,.996) vertex(x+ax+bx,y+ay+by,z+az+bz)
  uv(.751,.996) vertex(x-ax+bx,y-ay+by,z-az+bz)
end

local function range(x,y,z)
  return math.sqrt((eye[1]-x)^2+(eye[2]-y)^2+(eye[3]-z)^2)
end

-- Small obstruction lamps on the radio masts. Ownership is also visible
-- from the paint and HUD, so these need no environmental halos.
local function pylons()
  for i,p in ipairs(cfg.nodes) do
    local x,z=p[1],p[2]
    local y=S.GetGroundHeight(x,z)+69
    local side=S.GetGameRulesParam("owner"..i) or -1
    local c=colors[side]
    if (time*.83+i*.39)%1<.15 then
      gl.Color(c[1],c[2],c[3],.86)
      glow(x,y,z,6,5)
    end
  end
end

local function hangar(x,z)
  local y=S.GetGroundHeight(x,z)
  for i=1,72 do
    -- Fixed orbital paths keep dust anchored when the showcase camera turns.
    local a=i*12.923+time*.042
    local t=(i*.61803+time*(.06+.01*(i%5)))%1
    local r=29+52*(.5+.5*cos(i*117))
    local px=x+cos(a)*r+t*9
    local py=y+t*95-6
    local pz=z+sin(a)*r
    local d=range(px,py,pz)
    if d>24 and d<204 then
      local w=.13+.27*(.5+.5*sin(i*4.3))
      local alpha=(.25+.19*sin(time*3+i))*sin(t*math.pi)
      gl.Color(.91,.77,.54,alpha)
      glow(px,py,pz,w,w*1.25)
    end
  end
end

-- A thin diagnostic link points at the repair site. Short-lived
-- welding sparks follow the moving hull under simulated gravity.
local function repair(id,target)
  if not S.ValidUnitID(target) then return end
  local tx,ty,tz=S.GetUnitViewPosition(target,true)
  local x,y,z=S.GetUnitPiecePosDir(id,S.GetUnitPieceMap(id).muzzle)
  if not (x and tx) then return end
  local count=range(x,y,z)<1000 and 27 or 15
  for i=1,count do
    local t=(i/count+time*1.36)%1
    gl.Color(.39,.82,.71,.65)
    glow(x+(tx-x)*t,y+(ty-y)*t,z+(tz-z)*t,1.5,1.5)
  end
  local r=cfg.roster[UnitDefs[S.GetUnitDefID(target)].name]
  if not r then return end
  ty=ty+r.height*.36
  gl.Color(.88,.95,1,.6+.3*sin(73*time))
  glow(tx,ty,tz,9,7)
  for i=1,14 do
    local t=(time*1.84+i*.618)%1
    local a=i*4.17
    gl.Color(1,.61,.21,1-t)
    glow(tx+sin(a)*t*21,ty+(7+i%5)*t-32*t*t,tz+cos(a)*t*21,1.04,2.32,true)
  end
end

local function fields()
  for side=0,1 do
    for _,id in ipairs(S.GetTeamUnitsByDefs(side,UnitDefNames.mender.id)) do
      local target=S.GetUnitRulesParam(id,"patient")
      if target and target>=0 then repair(id,target) end
    end
  end
end

local function draw(playing,x,z)
  if playing then pylons() fields() else hangar(x,z) end
end

local function render(playing,preview)
  local camera=S.GetCameraVectors()
  right,up=camera.right,camera.up
  eye={S.GetCameraPosition()}
  if eye[2]>2900 then return end
  time=(S.GetGameFrame()+S.GetFrameTimeOffset())/30
  gl.DepthTest(true)
  gl.DepthMask(false)
  gl.Blending("alpha_add")
  gl.Texture("ui/drive/particles.png")
  gl.BeginEnd(GL.QUADS,draw,playing,preview[1],preview[2])
  gl.Texture(false)
  gl.Blending("alpha")
  gl.Color(1,1,1,1)
  gl.DepthTest(false)
end

return render
