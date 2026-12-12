local kind = UnitDefs[unitDefID].name
local stationary = kind=="relay" or kind=="citadel"
local body = piece("root")
local muzzle = kind~="relay" and piece("muzzle")
local turret = kind~="relay" and piece("turret")
local pitch = kind~="relay" and piece("pitch")
-- Deployed rest angles. Lynx carries its arm down alongside the body.
local restPitch=({tempest=-.2,breaker=-.16,lynx=1.18})[kind] or 0
local legs = {}
local n = ({strider=2,bastion=6,mite=4,kiln=4,titan=2,lynx=2,harrow=4,locust=6})[kind] or 0
for i=1,n do legs[i]={piece("thigh"..i),piece("shin"..i),piece("foot"..i)} end

local ports={muzzle}
local slides={}
local port=1
local left,right,span
local walking = false
-- Link vectors in the model's YZ plane, positive Z towards the toes.
-- The Titan has a rearward knee. Strider's knee bends the other way.
local function biped()
  local heavy=kind=="titan"
  -- Lynx has the Strider linkage at 60% scale. Keep all linear
  -- displacements proportional and allow faster angular changes.
  local scale=kind=="lynx" and .6 or 1
  local cadence=kind=="lynx" and 4 or 1
  local down1,z1,down2,z2=10.7,7.1,10.8,-9.18
  if heavy then down1,z1,down2,z2=21,-18,23,21 end
  down1,z1,down2,z2=down1*scale,z1*scale,down2*scale,z2*scale
  local upper=math.sqrt(down1^2+z1^2)
  local lower=math.sqrt(down2^2+z2^2)
  local rest1,rest2=math.atan2(z1,down1),math.atan2(z2,down2)
  local sign=heavy and -1 or 1
  local travel=heavy and 68 or 34*scale
  local clearance=heavy and 8.4 or 4.1*scale
  local phase,weight=unitID%17/17,0
  local contact=.55
  while true do
    local vx,_,vz=Spring.GetUnitVelocity(unitID)
    local speed=math.sqrt(vx*vx+vz*vz)*30
    weight=math.max(0,math.min(1,weight+((walking and speed>1) and .18 or -.14)))
    local frames=weight>0 and 1 or 4
    phase=(phase+speed*frames/(30*travel))%1
    -- The deck settles as a foot lands. The planted sole stays level.
    local wave=math.sin(phase*2*math.pi)
    local rise=(wave*wave-.68)*weight*(heavy and 2.7 or 1.26*scale)
    Move(body,y_axis,rise,40*cadence)
    Turn(turret,z_axis,wave*weight*(heavy and .019 or .036),.84)
    for i,leg in ipairs(legs) do
      local p=(phase+(i-1)*.5)%1
      -- Match the speed of the ground in stance. Smoothly swing the
      -- unloaded leg forward, matching velocity at the two transitions.
      local s=math.max(0,(p-contact)/(1-contact))
      local lift=math.sin(math.pi*s)^2*weight
      local fore=travel*(contact*.5-p+s*s*(3-2*s))
      local stagger=(i==1 and -1 or 1)*(heavy and 7.5 or kind=="lynx" and .43 or 2.3)
      local z=z1+z2+fore*weight+stagger*(1-weight)
      local down=down1+down2+rise-clearance*lift
      local d=math.sqrt(z*z+down*down)
      local cosA=(upper^2+d^2-lower^2)/(2*upper*d)
      local a=math.atan2(z,down)+sign*math.acos(math.min(1,math.max(-1,cosA)))
      local b=math.atan2(z-upper*math.sin(a),down-upper*math.cos(a))
      local hip,ankle=rest1-a,rest2-b
      Turn(leg[1],x_axis,hip,16*cadence)
      Turn(leg[2],x_axis,ankle-hip,16*cadence)
      Turn(leg[3],x_axis,-ankle+.14*lift*(1-2*s),14*cadence)
    end
    Sleep(frames*33)
  end
end

-- Convert a hinge in the radial plane of a splayed leg to Recoil's Y-X-Z
-- rotations. The piece axes are body aligned even on the diagonal legs.
local function hinge(part,heading,bend,from)
  local s,c=math.sin(bend),math.cos(bend)
  local x,z=math.sin(from),math.cos(from)
  Turn(part,y_axis,heading-math.atan2(x,c*z),80)
  Turn(part,x_axis,math.asin(s*z),80)
  Turn(part,z_axis,math.atan2(-s*x,c),80)
end

local function stride()
  local travel=({mite=19,kiln=24,bastion=31,harrow=29,locust=17})[kind]
  local clearance=({mite=1.65,kiln=3.9,bastion=5.3,harrow=4.6,locust=2.4})[kind]
  local phase,weight=unitID%17/17,0
  local contact=.54
  local fold=0
  local portSkirt,starboardSkirt
  if kind=="harrow" then
    portSkirt,starboardSkirt=piece("shield1"),piece("shield2")
  end
  for i,leg in ipairs(legs) do
    local x,y,z=unpack(Spring.GetUnitPieceInfo(unitID,leg[2]).offset)
    local u,v,w=unpack(Spring.GetUnitPieceInfo(unitID,leg[3]).offset)
    leg.x,leg.z,leg.drop=x+u,z+w,-y-v
    leg.yaw=math.atan2(leg.x,leg.z)
    leg.upper=math.sqrt(x*x+y*y+z*z)
    leg.lower=math.sqrt(u*u+v*v+w*w)
    leg.a=math.atan2(-y,math.sqrt(x*x+z*z))
    leg.b=math.atan2(-v,math.sqrt(u*u+w*w))
    -- Diagonal pairs on the quadrupeds, opposing tripods on Bastion and Locust.
    leg.phase=(i==1 or i==4 or i==5) and 0 or .5
    -- Shorten Mite's naturally wide stance to leave room at full extension.
    leg.trim=kind=="mite" and (i<=2 and -.25 or 1.05) or 0
  end
  while true do
    local vx,_,vz=Spring.GetUnitVelocity(unitID)
    local step=math.sqrt(vx*vx+vz*vz)
    local previous=weight
    weight=math.max(0,math.min(1,weight+((walking and step>.03) and .22 or -.2)))
    local before=fold
    if kind=="harrow" then
      local locked=Spring.GetUnitRulesParam(unitID,"braced")==1 and weight==0
      fold=math.max(0,math.min(1,fold+(locked and .08 or -.14)))
      if before~=fold then
        -- Lower the outer plates as the suspension kneels. Open them
        -- faster on departure to clear the first swing of the legs.
        Turn(portSkirt,z_axis,.44*fold,2)
        Turn(starboardSkirt,z_axis,-.44*fold,2)
      end
    end
    if previous>0 or weight>0 or before~=fold then
      phase=(phase+step/travel)%1
      -- Lower the chassis while keeping all four contacts planted.
      local rise=(math.sin(2*math.pi*phase)^2-.5)*weight*clearance*.25-3.6*fold
      Move(body,y_axis,rise,40)
      for _,leg in ipairs(legs) do
        local p=(phase+leg.phase)%1
        local swing=math.max(0,(p-contact)/(1-contact))
        local lift=math.sin(math.pi*swing)^2
        -- Hold the foot still in world space through contact, then carry
        -- it forward with matching ground velocity at both ends of swing.
        local fore=travel*(contact*.5-p+swing*swing*(3-2*swing))
        local z=leg.z+(fore+leg.trim)*weight
        local reach=math.sqrt(leg.x*leg.x+z*z)
        local drop=leg.drop+rise-clearance*lift*weight
        local d=math.sqrt(reach*reach+drop*drop)
        local cosA=(leg.upper^2+d*d-leg.lower^2)/(2*leg.upper*d)
        local a=math.atan2(drop,reach)-math.acos(math.max(-1,math.min(1,cosA)))
        local b=math.atan2(drop-leg.upper*math.sin(a),reach-leg.upper*math.cos(a))
        local yaw=math.atan2(leg.x,z)
        local hip,ankle=a-leg.a,b-leg.b
        hinge(leg[1],yaw,hip,leg.yaw)
        hinge(leg[2],leg.yaw,ankle-hip,leg.yaw)
        hinge(leg[3],leg.yaw,-ankle,yaw)
      end
    end
    Sleep((weight>0 or before~=fold) and 33 or 99)
  end
end

local function hover()
  Spin(piece("fan1"),y_axis,9.2)
  Spin(piece("fan2"),y_axis,-9.2)
  local a,b=piece("pod1","pod2")
  local t=unitID%12
  while true do
    t=t+.28
    Move(body,y_axis,math.sin(t)*1.65,5)
    Turn(body,z_axis,.05*math.sin(t*.5),.13)
    Turn(a,x_axis,walking and .23 or 0,.65)
    Turn(b,x_axis,walking and .23 or 0,.65)
    Sleep(100)
  end
end

local function float()
  local t=unitID%8
  while true do
    t=t+.21
    Move(body,y_axis,math.sin(t)*1.1,3)
    Turn(body,z_axis,.034*math.sin(.71*t),.09)
    Turn(body,x_axis,walking and .073 or 0,.11)
    if kind=="mender" then
      Turn(piece("arm1"),x_axis,.125*math.sin(t),.36)
      Turn(piece("arm2"),x_axis,.125*math.sin(t+.71),.36)
    end
    Sleep(100)
  end
end

-- Radius and wheel count are authored with each chassis.
local wheels={aegis={6,9},tempest={6,9.7},needle={4,5.6,6.4},jackal={4,4.8}}
local function roll()
  local spec=wheels[kind]
  while true do
    local vx,_,vz=Spring.GetUnitVelocity(unitID)
    local speed=math.sqrt(vx*vx+vz*vz)*30
    local dx,_,dz=Spring.GetUnitDirection(unitID)
    for i=1,spec[1] do
      local radius=i>2 and spec[3] or spec[2]
      Spin(piece("wheel"..i),x_axis,(vx*dx+vz*dz<0 and -speed or speed)/radius,40)
    end
    Sleep(walking and 100 or 220)
  end
end

function script.Create()
  -- Keep only the middle mesh for Recoil's shadow pass. The unsynced
  -- renderer chooses the color mesh independently for each camera.
  local parts=Spring.GetUnitPieceMap(unitID)
  for name,index in pairs(parts) do
    if name:sub(1,4)=="far_" or parts["mid_"..name] then Hide(index) end
  end
  while parts["muzzle"..(#ports+1)] do
    ports[#ports+1]=parts["muzzle"..(#ports+1)]
  end
  port=#ports
  -- Refresh local heading every tenth of a second while the chassis turns.
  if parts.muzzle and UnitDefs[unitDefID].canAttack then
    Spring.SetUnitWeaponState(unitID,1,"reaimTime",3)
  end
  left,right=parts.port,parts.starboard
  slides[1],slides[2],slides[3]=parts.slide,parts.slide2,parts.slide3
  if kind=="strider" or kind=="kiln" then slides[1],slides[2]=right,left end
  if left then span=math.abs(Spring.GetUnitPieceInfo(unitID,left).offset[1]) end
  if restPitch~=0 then Turn(pitch,x_axis,restPitch) end
  if stationary then
    Spin(piece("ring"),y_axis,.48)
    Spin(piece("rotor"),y_axis,-1.1)
  elseif kind=="wisp" then StartThread(hover)
  elseif kind=="mender" then
    Spin(piece("gyro"),y_axis,1.45)
    StartThread(float)
  elseif kind=="aegis" then
    Spin(piece("halo"),y_axis,.82)
    StartThread(roll)
  elseif kind=="arc" then Spin(piece("coil"),y_axis,1.8)
  elseif kind=="skate" or kind=="osprey" then
    local rpm=kind=="skate" and 13.2 or 8.6
    Spin(piece("fan1"),y_axis,rpm)
    Spin(piece("fan2"),y_axis,-rpm)
    if kind=="skate" then StartThread(float)
    else
      Spin(piece("fan3"),y_axis,-rpm)
      Spin(piece("fan4"),y_axis,rpm)
    end
  elseif wheels[kind] then StartThread(roll)
  elseif n==2 then StartThread(biped)
  elseif n>2 then StartThread(stride)
  end
end
-- Park the whole cluster in the recessed deck for transit. Cancel any
-- earlier transition before reversing it, including on a short move order.
local ready=true
local function changeStance(moving)
  Signal(16)
  SetSignalMask(16)
  ready=false
  if moving then
    Signal(1)
    Signal(2+4+8)
    Turn(turret,y_axis,0,2.4)
    Turn(pitch,x_axis,0,2)
    WaitForTurn(turret,y_axis)
    WaitForTurn(pitch,x_axis)
    for _,slide in ipairs(slides) do Move(slide,z_axis,-14.5,50) end
    WaitForMove(slides[1],z_axis)
    Move(turret,y_axis,-8,27)
  else
    Move(turret,y_axis,0,27)
    WaitForMove(turret,y_axis)
    for _,slide in ipairs(slides) do Move(slide,z_axis,0,50) end
    Turn(pitch,x_axis,restPitch,2)
    WaitForMove(slides[1],z_axis)
    ready=true
  end
end
function script.StartMoving()
  walking=true
  if kind=="breaker" then StartThread(changeStance,true) end
end
function script.StopMoving()
  walking=false
  if kind=="breaker" then StartThread(changeStance,false) end
end
function script.AimFromWeapon1() return pitch or muzzle end
function script.QueryWeapon1() return ports[port] end
-- A new aim request cancels both the previous slew and its idle return.
local slew=({titan=1.9,bastion=3,breaker=1.8,anvil=2.65,harrow=2.75,warden=8})[kind] or 6
-- Yaw each outboard assembly around its own shoulder. The shared pitch
-- pivot aims between them. Keep the travel inside the mechanical stops.
local function converge(distance,angle)
  if not left then return end
  local toe=distance and math.min(.15*math.cos(angle),math.atan2(span,distance)) or 0
  Turn(left,y_axis,toe,2)
  Turn(right,y_axis,-toe,2)
end
local function targetDistance()
  local mode,_,target=Spring.GetUnitWeaponTarget(unitID,1)
  local x,y,z
  if mode==1 then
    x,y,z=select(7,Spring.GetUnitPosition(target,true,true))
  elseif mode==2 then
    x,y,z=unpack(target)
  end
  if not x then return end
  local a,b,c=Spring.GetUnitPiecePosDir(unitID,pitch)
  return math.sqrt((a-x)^2+(b-y)^2+(c-z)^2)
end
local function centerMount()
  SetSignalMask(1)
  Sleep(1350)
  converge()
  Turn(turret,y_axis,0,slew*.7)
  Turn(pitch,x_axis,restPitch,2)
end
function script.AimWeapon1(heading,angle)
  if not pitch or not ready then return false end
  Signal(1)
  SetSignalMask(1)
  Turn(turret,y_axis,heading,slew)
  Turn(pitch,x_axis,-angle,4)
  if left then converge(targetDistance(),angle) end
  WaitForTurn(turret,y_axis)
  WaitForTurn(pitch,x_axis)
  if left then WaitForTurn(left,y_axis) end
  StartThread(centerMount)
  return true
end
-- Slide the firing tube along its local axis. The marker travels with
-- the lip. Each slide can finish returning while its partner fires.
local stroke=({titan=5.5,lance=5,bastion=3.4,citadel=1.5,
  strider=1.6,kiln=.9,mite=.7,arc=.9,tempest=.45,wisp=.55,needle=.8,
  pike=1,jackal=.7,lynx=.8,locust=.9,anvil=4,harrow=3.5,breaker=6,warden=1.5,skate=.6,osprey=1.4})[kind]
local function kick(index)
  local channel=slides[index] and 2^index or 2
  Signal(channel)
  SetSignalMask(channel)
  local tube=slides[index] or pitch
  local heavy=stroke>3
  Move(tube,z_axis,-stroke,stroke*(heavy and 15 or 30))
  WaitForMove(tube,z_axis)
  -- Rapid initial recovery, then cushion the last part of the stroke.
  Move(tube,z_axis,-stroke*.2,stroke*(heavy and 4 or 12))
  WaitForMove(tube,z_axis)
  Move(tube,z_axis,0,stroke*(heavy and 1.35 or 6))
end
function script.BlockShot1(target)
    return GG and GG.calderaBlockShot and GG.calderaBlockShot(unitID,target) or false
end

-- Recoil calls Shot for each round, just before querying the muzzle.
function script.Shot1()
  port=port%#ports+1
  EmitSfx(script.QueryWeapon1(),1024)
  if kind=="titan" or kind=="lance" or kind=="bastion" or
      kind=="anvil" or kind=="harrow" or kind=="breaker" then EmitSfx(body,1025) end
  if pitch and stroke then StartThread(kick,port) end
end
function script.Killed()
  if kind=="citadel" then EmitSfx(muzzle,1025) end
  return 0
end
