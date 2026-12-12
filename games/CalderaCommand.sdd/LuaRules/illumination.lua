-- Presentation state is local to the viewport. Simulation events carry only
-- positions and times. Losing a light to the budget cannot affect gameplay.
local lights = {}
local S=Spring
local config=VFS.Include("config.lua")
local spill,depth,width,height
local lamps,events,owner,paintAt={},{},{},{}
local phase,started=0,false
local allegiances={
  [0]={.025,.55,1},[1]={1,.154,.042},[-1]={1,.56,.105},
}
-- RGB, influence radius, power and lifetime in simulation frames
local profiles={
  wisp={1,.61,.15,43,.27,5},
  strider={1,.47,.14,67,.37,6},
  bastion={1,.232,.035,123,.76,11},
  lance={1,.52,.08,148,.82,15},
  mite={1,.65,.18,30,.24,5}, kiln={1,.122,.015,74,.39,8},
  needle={.4,.67,1,92,.59,9}, arc={.19,.42,1,118,.58,13},
  tempest={1,.33,.05,89,.53,12}, titan={1,.45,.109,146,.90,13},
  pike={.52,.78,1,71,.38,7}, jackal={1,.18,.03,62,.28,6},
  lynx={1,.69,.3,38,.25,5}, locust={.21,.54,1,91,.46,10},
  anvil={1,.35,.06,139,.79,13}, harrow={1,.44,.13,128,.74,11},
  breaker={1,.52,.13,160,.85,15}, warden={1,.66,.32,72,.41,7},
  skate={1,.41,.075,98,.56,10}, osprey={1,.47,.16,76,.38,6},
  citadel={1,.28,.095,84,.54,7},
}
local collapse={1,.32,.046,188,1.12,33}
local rupture={
  [WeaponDefNames.breakup.id]={1,.36,.06,103,.78,23},
  [WeaponDefNames.catastrophe.id]={1,.37,.08,297,1.46,45},
}
local ignition={1,.89,.64}
local types={}
for key,profile in pairs(profiles) do
  types[UnitDefNames[key].weapons[1].weaponDef]=profile
end
local noted={}
local function flash(_,weapon,x,y,z,frame,launch)
  local p=types[weapon] or rupture[weapon] or collapse
  if launch and not types[weapon] then return end
  if #events>=80 then table.remove(events,1) end
  local duration=launch and 7 or p[6]
  events[#events+1]={x,y+7,z,frame,p,duration,launch,weapon}
  local kind=launch and "launch" or not types[weapon] and "rupture" or "impact"
  if not noted[kind] then
    S.Echo("CALDERA dynamic light",kind)
    noted[kind]=true
  end
end

function lights.start()
  spill=gl.CreateShader({
    vertex=VFS.LoadFile("shaders/spill.vert"),
    fragment=VFS.LoadFile("shaders/spill.frag"),
    uniformInt={terrain=0},
    uniformFloat={clipScale=Platform.glSupportClipSpaceControl and 1 or 2},
  })
  if not spill then S.Echo("Caldera Command: terrain light fallback",gl.GetShaderLog()) end
  gadgetHandler:AddSyncAction("ionlight",flash)
end

local function lamp(x,y,z,color,radius,power,mode,age)
  if #lamps>=96 or not S.IsSphereInView(x,y,z,radius) then return end
  lamps[#lamps+1]={x,y,z,color,radius,power,mode or 0,age or 0}
end

local function relayIndex(x,z)
  for i,p in ipairs(config.nodes) do
    if math.abs(p[1]-x)<30 and math.abs(p[2]-z)<30 then return i end
  end
end

function lights.collect(units,cx,cy,cz)
  local frame=S.GetGameFrame()+S.GetFrameTimeOffset()
  phase=frame/30
  local deployed=S.GetGameRulesParam("started")==1
  if started~=deployed then
    events,owner={},{}
    started=deployed
  end
  lamps,paintAt={},{}
  for i=#events,1,-1 do
    local e=events[i]
    local age=math.max(0,(frame-e[4])/e[6])
    if age>=1 then
      table.remove(events,i)
    else
      local p=e[5]
      local size=e[7] and .78 or 1
      local power=p[5]*size*(1-age)^2
      if types[e[8]] then
        lamp(e[1],e[2],e[3],p,p[4]*size,power,0,age)
      else
        -- Brief reflected flash on the ground and nearby armor, fading
        -- to a smaller amber light as the secondary flames rise.
        local pulse=math.max(0,1-age*e[6]/6)
        local tint=p
        if pulse>0 then
          tint={1,p[2]+(ignition[2]-p[2])*pulse,p[3]+(ignition[3]-p[3])*pulse}
        end
        lamp(e[1],e[2],e[3],tint,p[4]*(1+.32*pulse),power*(1+1.8*pulse+.65*age),1,age)
      end
    end
  end
  -- Brief signal on transfer of ownership.
  for i,p in ipairs(config.nodes) do
    local side=S.GetGameRulesParam("owner"..i) or -1
    if owner[i] and owner[i].side~=side and side>=0 then
      owner[i]={side=side,since=frame}
    elseif not owner[i] or side<0 then
      owner[i]={side=side,since=-1000}
    end
    local age=(frame-owner[i].since)/40
    if age<1 then
      lamp(p[1],S.GetGroundHeight(p[1],p[2])+5,p[2],allegiances[side],218,.38*(1-age),1,age)
    end
  end
  for _,id in ipairs(units) do
    local def=UnitDefs[S.GetUnitDefID(id)]
    local x,y,z=S.GetUnitViewPosition(id)
    if def and x then
      local side=S.GetUnitTeam(id)
      local p=allegiances[side]
      if def.name=="relay" or def.name=="citadel" then
        local hq=def.name=="citadel"
        if not hq then
          local n=relayIndex(x,z)
          p=allegiances[n and owner[n].side or -1]
          paintAt[id]=p
        end
        local radius=hq and 178 or 90
        lamp(x,y+radius*.17,z,p,radius,.087+.013*math.sin(phase*2+x),0)
      elseif (cx-x)^2+(cy-y)^2+(cz-z)^2<1450^2 then
        -- Thruster spill and low slung running lights follow the actual hull.
        local hover=def.name=="wisp" or def.name=="mender"
        lamp(x,y+(hover and 7 or 12),z,p,hover and 42 or 47,hover and .074 or .016)
      end
    end
  end
  if started then
    for _,id in ipairs(S.GetVisibleProjectiles(-1,true,true,false) or {}) do
      local p=types[S.GetProjectileDefID(id)]
      if p then
        local x,y,z=S.GetProjectilePosition(id)
        if x then lamp(x,y,z,p,p[4]*.55,.18) end
      end
    end
  end
end

local slots,weights={},{}
local lp,lc={},{}
for i=1,4 do
  lp[i]="lightPos["..(i-1).."]"
  lc[i]="flux["..(i-1).."]"
end

function lights.bind(id,x,y,z,radius)
  -- Keep up to four contributors with the most energy at this unit. Include
  -- the hull radius so a flash can catch a leg before it reaches the center.
  local count=0
  for _,l in ipairs(lamps) do
    local d2=(x-l[1])^2+(y-l[2])^2+(z-l[3])^2
    if d2<(l[5]+radius)^2 then
      local w=l[6]/(.08+d2/(l[5]^2))
      local slot=math.min(4,count+1)
      if count<4 or w>weights[4] then
        while slot>1 and weights[slot-1]<w do
          slots[slot],weights[slot]=slots[slot-1],weights[slot-1]
          slot=slot-1
        end
        slots[slot],weights[slot]=l,w
        count=math.min(count+1,4)
      end
    end
  end
  gl.UniformInt("lampCount",count)
  for i=1,count do
    local l=slots[i]
    local c,f=l[4],l[6]*1.46
    gl.Uniform(lp[i],l[1],l[2],l[3],1/l[5])
    gl.Uniform(lc[i],c[1]*f,c[2]*f,c[3]*f)
  end
  return paintAt[id]
end

local function bounds()
  for _,l in ipairs(lamps) do
    local c=l[4]
    gl.MultiTexCoord(0,l[1],l[2],l[3],l[5])
    gl.MultiTexCoord(1,c[1],c[2],c[3],l[6])
    gl.MultiTexCoord(2,l[7],l[8])
    gl.Vertex(-1,-1) gl.Vertex(1,-1) gl.Vertex(1,1) gl.Vertex(-1,1)
  end
end
function lights.terrain()
  if not spill or #lamps==0 then return end
  local w,h=gl.GetViewSizes()
  if w<1 or h<1 then return end
  if width~=w or height~=h then
    if depth then gl.DeleteTexture(depth) end
    depth=gl.CreateTexture(w,h,{
      format=GL.DEPTH_COMPONENT24,min_filter=GL.NEAREST,mag_filter=GL.NEAREST,
      wrap_s=GL.CLAMP_TO_EDGE,wrap_t=GL.CLAMP_TO_EDGE,
    })
    width,height=w,h
    if depth then S.Echo("CALDERA terrain lights online",w,h) end
  end
  if not depth then return end
  gl.CopyToTexture(depth,0,0,0,0,w,h)
  gl.DepthTest(false)
  gl.DepthMask(false)
  gl.Culling(false)
  gl.Blending(GL.ONE,GL.ONE)
  gl.UseShader(spill)
  gl.UniformMatrix("invProj","projectioninverse")
  gl.UniformMatrix("invView","viewinverse")
  gl.Uniform("seconds",phase)
  gl.Uniform("pixel",1/w,1/h)
  gl.Texture(0,depth)
  gl.BeginEnd(GL.QUADS,bounds)
  gl.Texture(0,false)
  gl.UseShader(0)
  gl.Blending(GL.SRC_ALPHA,GL.ONE_MINUS_SRC_ALPHA)
  gl.Blending(false)
  return depth
end
function lights.release()
  gadgetHandler:RemoveSyncAction("ionlight")
  if depth then gl.DeleteTexture(depth) end
  if spill then gl.DeleteShader(spill) end
end
return lights
