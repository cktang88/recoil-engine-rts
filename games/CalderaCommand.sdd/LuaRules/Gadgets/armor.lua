function gadget:GetInfo()
  return {name="Caldera Command materials",layer=-2,enabled=true}
end
if gadgetHandler:IsSyncedCode() or tostring(Spring.GetModOptions().autotest)=="1" then return false end

local lights=VFS.Include("LuaRules/illumination.lua")
local impacts=VFS.Include("LuaRules/impacts.lua")
local contours=VFS.Include("LuaRules/contours.lua")
local shader,invView,livery,finishParams
local paint={[0]={.095,.44,.69},[1]={.86,.238,.087},[2]={.93,.71,.24}}
function gadget:Initialize()
  if not gl.CreateShader or not Spring.SetUnitEngineDrawMask then return end
  shader=gl.CreateShader({
    vertex=VFS.LoadFile("shaders/armor.vert"),
    fragment=VFS.LoadFile("shaders/armor.frag"),
    uniformInt={hull=0,finish=1,field=2,integratedBRDF=3},
  })
  if not shader then Spring.Echo("Caldera Command: native shading fallback",gl.GetShaderLog()) return end
  invView=gl.GetUniformLocation(shader,"invView")
  livery=gl.GetUniformLocation(shader,"livery")
  finishParams=gl.GetUniformLocation(shader,"finishParams")
  lights.start()
  impacts.start(shader)
  contours.start()
  Spring.Echo("CALDERA materials online")
end

-- Pixels of projected hull diameter. Retain the previous tier through a
-- small dead band so legs and camera easing do not cause rapid switching.
local rigs,previous,seen={},{},{}
local roster=VFS.Include("config.lua").roster
local hidden={}
local function tier(id,pixels)
  local last=previous[id]
  if pixels>(last==1 and 127 or 148) then return 1 end
  if pixels>(last==3 and 48 or 40) then return 2 end
  return 3
end

local function rigFor(id,def)
  if rigs[def] then return rigs[def] end
  local parts=Spring.GetUnitPieceMap(id)
  local rig={}
  for name,index in pairs(parts) do
    local mid=parts["mid_"..name]
    if mid then
      rig[#rig+1]={index,mid,parts["far_"..name] or mid}
    end
  end
  rigs[def]=rig
  return rig
end

local function draw(id,level,rig)
  if level==2 or #rig==0 then
    gl.Unit(id,true,-1,true)
    return
  end
  gl.PushMatrix()
  gl.UnitMultMatrix(id)
  for _,part in ipairs(rig) do
    gl.PushMatrix()
    gl.UnitPieceMultMatrix(id,part[1])
    gl.UnitPiece(id,part[level])
    gl.PopMatrix()
  end
  gl.PopMatrix()
end

function gadget:UnitDestroyed(id)
  previous[id],hidden[id]=nil,nil
  impacts.remove(id)
end

-- Override only the opaque pass. Recoil still draws articulated shadow casters.
function gadget:DrawWorldPreUnit()
  if not shader then return end
  local strategic=Script.LuaUI("CalderaStrategicView") and Script.LuaUI.CalderaStrategicView()
  local units=Spring.GetVisibleUnits(-1,120,strategic)
  if not units then return end
  -- The tactical map already represents mobile contacts with class glyphs.
  -- Skip their piece transforms, lighting and shadow passes at this scale.
  -- Structures still use the normal material and terrain lighting.
  if strategic then
    local buildings={}
    for _,id in ipairs(units) do
      if roster[UnitDefs[Spring.GetUnitDefID(id)].name] then
        if not hidden[id] then
          Spring.SetUnitEngineDrawMask(id,0)
          Spring.SetUnitIconDraw(id,false)
          hidden[id]=true
        end
      else
        buildings[#buildings+1]=id
      end
    end
    if not seen.icons then
      seen.icons=true
      Spring.Echo("CALDERA strategic icons",#units-#buildings)
    end
    units=buildings
  elseif next(hidden) then
    for id in pairs(hidden) do
      Spring.SetUnitIconDraw(id,true)
      Spring.SetUnitEngineDrawMask(id,254)
    end
    hidden={}
  end
  impacts.update()
  lights.collect(units,Spring.GetCameraPosition())
  local ground=lights.terrain()
  gl.DepthTest(true)
  gl.DepthMask(true)
  gl.Culling(GL.BACK)
  gl.UseShader(shader)
  gl.UniformMatrix(invView,"viewinverse")
  gl.Texture(0,"unittextures/hull.png")
  gl.Texture(1,"unittextures/finish.png")
  gl.Texture(2,"unittextures/field.png")
  gl.Texture(3,"unittextures/brdf_0.png")
  local cx,cy,cz=Spring.GetCameraPosition()
  gl.Uniform("cameraPos",cx,cy,cz)
  gl.Uniform("seconds",Spring.GetGameFrame()/30)
  local _,height=gl.GetViewSizes()
  local projection=height/math.tan(math.rad(Spring.GetCameraFOV()*.5))
  for _,id in ipairs(units) do
    Spring.SetUnitEngineDrawMask(id,254)
    local x,y,z=Spring.GetUnitViewPosition(id,true)
    local radius=Spring.GetUnitRadius(id)
    impacts.bind(id,x,y,z)
    local tint=lights.bind(id,x,y,z,radius)
    gl.Uniform(livery,unpack(tint or paint[Spring.GetUnitTeam(id)] or paint[2]))
    local dist=math.sqrt((x-cx)^2+(y-cy)^2+(z-cz)^2)
    local pixels=radius*projection/math.max(1,dist)
    -- Normalize to the viewport so team recognition is independent of DPI.
    gl.Uniform(finishParams,Spring.GetGroundHeight(x,z),id*.618%1,id*.379%1,pixels/height)
    local level=tier(id,pixels)
    local rig=rigFor(id,Spring.GetUnitDefID(id))
    if not seen[level] and #rig>0 then
      Spring.Echo("CALDERA mesh tier",level,"articulated pieces",#rig)
      seen[level]=true
    end
    previous[id]=level
    draw(id,level,rig)
  end
  gl.Texture(3,false)
  gl.Texture(2,false)
  gl.Texture(1,false)
  gl.Texture(0,false)
  gl.UseShader(0)
  gl.Culling(false)
  gl.DepthMask(false)
  gl.DepthTest(false)
  contours.draw(ground)
end

function gadget:DrawWorld()
  if shader then impacts.draw() end
end

function gadget:Shutdown()
  if shader then
    for _,id in ipairs(Spring.GetAllUnits()) do
      Spring.SetUnitEngineDrawMask(id,255)
      if hidden[id] then Spring.SetUnitIconDraw(id,true) end
    end
    lights.release()
    impacts.release()
    contours.release()
    gl.DeleteShader(shader)
  end
end
