local kind = UnitDefs[unitDefID].name
local stationary = kind=="relay" or kind=="citadel"
local body = piece("root")
local muzzle = kind~="relay" and piece("muzzle")
local turret = not stationary and piece("turret")
local pitch = not stationary and piece("pitch")
local legs = {}
local n = ({strider=2,bastion=6,mite=4,kiln=4,titan=2})[kind] or 0
for i=1,n do legs[i]={piece("thigh"..i),piece("shin"..i),piece("foot"..i)} end

local alternate = (n>0 and kind~="mite" or kind=="tempest") and piece("muzzle2")
local firingSide = false
local walking = false
-- Link vectors in the model's YZ plane, positive Z towards the toes.
-- The Titan has a rearward knee. Strider's knee bends the other way.
local function biped()
  local heavy=kind=="titan"
  local down1,z1,down2,z2=10.7,7.1,10.8,-9.18
  if heavy then down1,z1,down2,z2=21,-18,23,21 end
  local upper=math.sqrt(down1^2+z1^2)
  local lower=math.sqrt(down2^2+z2^2)
  local rest1,rest2=math.atan2(z1,down1),math.atan2(z2,down2)
  local sign=heavy and -1 or 1
  local travel=heavy and 68 or 34
  local clearance=heavy and 8.4 or 4.1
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
    local rise=(wave*wave-.68)*weight*(heavy and 2.7 or 1.26)
    Move(body,y_axis,rise,40)
    Turn(turret,z_axis,wave*weight*(heavy and .019 or .036),.84)
    for i,leg in ipairs(legs) do
      local p=(phase+(i-1)*.5)%1
      -- Match the speed of the ground in stance. Smoothly swing the
      -- unloaded leg forward, matching velocity at the two transitions.
      local s=math.max(0,(p-contact)/(1-contact))
      local lift=math.sin(math.pi*s)^2*weight
      local fore=travel*(contact*.5-p+s*s*(3-2*s))
      local stagger=(i==1 and -1 or 1)*(heavy and 7.5 or 2.3)
      local z=z1+z2+fore*weight+stagger*(1-weight)
      local down=down1+down2+rise-clearance*lift
      local d=math.sqrt(z*z+down*down)
      local cosA=(upper^2+d^2-lower^2)/(2*upper*d)
      local a=math.atan2(z,down)+sign*math.acos(math.min(1,math.max(-1,cosA)))
      local b=math.atan2(z-upper*math.sin(a),down-upper*math.cos(a))
      local hip,ankle=rest1-a,rest2-b
      Turn(leg[1],x_axis,hip,12)
      Turn(leg[2],x_axis,ankle-hip,16)
      Turn(leg[3],x_axis,-ankle+.14*lift*(1-2*s),14)
    end
    Sleep(frames*33)
  end
end

-- Plant one tripod while the opposite side is advancing. Drive cadence from
-- actual travel, so even a blocked walker can settle into its idle stance.
local function stride()
  local phase,weight = unitID%6,0
  local scale=kind=="mite" and .4 or 1
  local t=unitID%15
  while true do
    local vx,_,vz=Spring.GetUnitVelocity(unitID)
    local speed=math.sqrt(vx*vx+vz*vz)*30
    weight=math.max(0,math.min(1,weight+((walking and speed>1) and .25 or -.2)))
    local dt=weight>0 and 2/30 or 5/30
    t=t+dt
    phase=phase+dt*math.min(14,speed*.165)
    local bob=math.abs(math.sin(phase))*weight
    Move(body,y_axis,bob*.76*scale,15)
    Move(turret,y_axis,(1-weight)*math.sin(t*1.76)*.38,2)
    Turn(body,z_axis,.033*math.sin(phase)*weight,1.2)
    for i,leg in ipairs(legs) do
      local offset = (i==1 or i==4 or i==5) and 0 or math.pi
      local a=phase+offset
      local reach=math.sin(a)*weight
      local lift=math.max(0,math.cos(a))*weight
      local side=i%2==0 and 1 or -1
      Turn(leg[1],y_axis,side*reach*.53,8)
      Turn(leg[1],z_axis,side*lift*.32,6)
      Turn(leg[2],z_axis,-side*lift*.5,8)
      Turn(leg[3],z_axis,side*lift*.18,5)
    end
    Sleep(weight>0 and 66 or 166)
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

local function roll()
  while true do
    local vx,_,vz=Spring.GetUnitVelocity(unitID)
    local speed=math.sqrt(vx*vx+vz*vz)*30
    for i=1,(kind=="aegis" and 6 or 4) do
      local radius=kind=="aegis" and 9 or i<=2 and 5.6 or 6.4
      Spin(piece("wheel"..i),x_axis,speed/radius,40)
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
  elseif kind=="needle" then StartThread(roll)
  elseif n==2 then StartThread(biped)
  elseif n>2 then StartThread(stride)
  end
end
function script.StartMoving() walking=true end
function script.StopMoving() walking=false end
function script.AimFromWeapon1() return pitch or muzzle end
function script.QueryWeapon1() return firingSide and alternate or muzzle end
function script.AimWeapon1(heading,angle)
  if stationary then return true end
  Signal(1)
  SetSignalMask(1)
  Turn(turret,y_axis,heading,kind=="titan" and 1.9 or kind=="bastion" and 3 or 6)
  Turn(pitch,x_axis,-angle,4)
  WaitForTurn(turret,y_axis)
  WaitForTurn(pitch,x_axis)
  return true
end
local function kick()
  Signal(2)
  SetSignalMask(2)
  local amount=({mite=.7,kiln=1.1,titan=5.4,lance=5,tempest=1.5,arc=.9,strider=1.8})[kind] or 2.4
  Move(pitch,z_axis,-amount,120)
  if amount>3 then
    -- Compress the mount, then let the return travel settle over several frames.
    Turn(turret,x_axis,-.055,1.08)
    Move(turret,z_axis,-1.75,33)
  end
  Sleep(70)
  Move(pitch,z_axis,0,amount>3 and 14 or 19)
  if amount>3 then
    Turn(turret,x_axis,0,.17)
    Move(turret,z_axis,0,6)
  end
end
-- Recoil calls Shot for each round, just before querying the muzzle.
function script.Shot1()
  if alternate then firingSide=not firingSide end
  EmitSfx(script.QueryWeapon1(),1024)
  if kind=="titan" or kind=="lance" or kind=="bastion" then EmitSfx(body,1025) end
  if pitch then StartThread(kick) end
end
function script.Killed()
  if kind=="citadel" then EmitSfx(muzzle,1025) end
  return 0
end
