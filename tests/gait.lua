-- Run the real script's biped thread and reconstruct the soles from joint
-- rotations. Distances are flat-ground targets before engine interpolation.
local function check(kind, speed, down1, z1, down2, z2)
  local motion, pitch, thread = {}, {}, nil
  local velocity = 0
  local game = setmetatable({
    unitID=21, unitDefID=1, UnitDefs={{name=kind}}, script={},
    x_axis=1, y_axis=2, z_axis=3,
    piece=function(name) return name end,
    Spring={
      GetUnitPieceMap=function() return {} end,
      GetUnitVelocity=function() return 0,0,velocity/30 end,
    },
    Move=function(part,axis,v) if axis==2 then motion[part]=v end end,
    Turn=function(part,axis,v,rate)
      if axis==1 and part~="pitch" then
        assert(math.abs(v-(pitch[part] or 0))<=rate/30+1e-5,
               kind.." cannot reach "..part.." angle in one frame")
        pitch[part]=v
      end
    end,
    StartThread=function(f) thread=coroutine.create(f) end,
    Sleep=coroutine.yield,
  }, {__index=_G})
  local chunk=assert(loadfile("games/CalderaCommand.sdd/scripts/machine.lua"))
  setfenv(chunk,game)()
  game.script.Create()
  local stance={0,0}
  local last={}
  -- Shorter strides such as Lynx yield fewer consecutive stance frames.
  for frame=1,318 do
    if frame==4 then velocity=speed game.script.StartMoving() end
    if frame==300 then velocity=0 game.script.StopMoving() end
    local ok,err=coroutine.resume(thread)
    assert(ok,err)
    local support=false
    for i=1,2 do
      local a=pitch["thigh"..i]
      local b=a+pitch["shin"..i]
      local tilt=b+pitch["foot"..i]
      local drop=down1*math.cos(a)+z1*math.sin(a)+down2*math.cos(b)+z2*math.sin(b)
      local reach=z1*math.cos(a)-down1*math.sin(a)+z2*math.cos(b)-down2*math.sin(b)
      local height=down1+down2+motion.root-drop
      assert(height>=-1e-6 and height<9, "foot below floor or lifted too far")
      if height<1e-6 then
        assert(math.abs(tilt)<1e-6,"planted foot tilted")
        support=true
        if frame>15 and frame<300 and last[i] then
          assert(math.abs(reach-last[i]+speed/30)<1e-5,"sliding stance")
          stance[i]=stance[i]+1
        end
        last[i]=reach
      else
        last[i]=nil
      end
    end
    assert(support, "both feet in the air")
  end
  assert(stance[1]>60 and stance[2]>60 and last[1] and last[2])
  print(kind.." planted both feet and returned to rest")
end

check("titan",42,21,-18,23,21)
check("lynx",152,6.42,4.26,6.48,-5.508)
check("strider",90,10.7,7.1,10.8,-9.18)
