-- Exercise the actual leg controller with the bind poses from the generators.
-- Forward kinematics are independent of the inverse solver in machine.lua.
local function rotate(r,x,y,z)
  local c,s=math.cos(r[3]),math.sin(r[3])
  x,y=x*c-y*s,x*s+y*c
  c,s=math.cos(r[1]),math.sin(r[1])
  y,z=y*c-z*s,y*s+z*c
  c,s=math.cos(r[2]),math.sin(r[2])
  return x*c+z*s,y,z*c-x*s
end

local function check(kind,speed,n,height,y1,r1,y2,r2,front,rear)
  local points,angles={},{}
  for i=1,n do
    local row=1-math.floor((i-1)/2)
    if n==4 and row==0 then row=-1 end
    local yaw=(i%2==0 and 1 or -1)*(math.pi/2-row*(row>0 and front or rear))
    local function point(y,r) return {offset={r*math.sin(yaw),y,r*math.cos(yaw)}} end
    if kind=="locust" and row<0 then y1,r1,y2,r2=4.53,7.41,-10.42,6.71 end
    points['shin'..i]=point(y1,row==0 and 15 or r1)
    points['foot'..i]=point(y2,r2)
  end
  local thread,bob,step=nil,0,0
  local braced=0
  local env=setmetatable({
    unitID=18, unitDefID=1, UnitDefs={{name=kind}}, script={},
    x_axis=1, y_axis=2, z_axis=3, piece=function(name) return name end,
    Spring={
      GetUnitRulesParam=function() return braced end,
      GetUnitPieceMap=function() return {} end,
      GetUnitVelocity=function() return 0,0,step end,
      GetUnitPieceInfo=function(_,p) return assert(points[p]) end,
    },
    Move=function(part,axis,v) if part=="root" and axis==2 then bob=v end end,
    Turn=function(part,axis,v,rate)
      local r=angles[part] or {0,0,0}
      assert(math.abs((r[axis]-v+math.pi)%(2*math.pi)-math.pi)<=rate/30+1e-5,
             "joint cannot reach next target in a frame")
      r[axis],angles[part]=v,r
    end,
    StartThread=function(f) thread=coroutine.create(f) end,
    Sleep=coroutine.yield,
  },{__index=_G})
  setfenv(assert(loadfile("games/CalderaCommand.sdd/scripts/machine.lua")),env)()
  env.script.Create()
  local prev,plants,lifts={},{},{}
  env.script.StartMoving()
  for frame=1,kind=="harrow" and 340 or 310 do
    braced=(frame>=311 and frame<=328) and 1 or 0
    if frame==301 then env.script.StopMoving() end
    step=frame>300 and 0 or frame>150 and speed/30 or speed/90
    local ok,err=coroutine.resume(thread)
    assert(ok,err)
    if kind=="harrow" and frame>=311 then
      local port,starboard=angles.shield1[3],angles.shield2[3]
      assert(math.abs(port+starboard)<1e-6,"unbalanced brace")
      assert(math.abs(port+.44*bob/3.6)<1e-6,"skirt and suspension out of sync")
    end
    local planted={}
    for i=1,n do
      local t,k,f=angles["thigh"..i],angles["shin"..i],angles["foot"..i]
      local a,b=points["shin"..i].offset,points["foot"..i].offset
      local x,y,z=rotate(k,unpack(b))
      x,y,z=rotate(t,x+a[1],y+a[2],z+a[3])
      local h=height+bob+y
      assert(h>=-1e-5 and h<=5.30001,"ankle out of bounds")
      assert(math.abs(x-a[1]-b[1])<1e-5,"sideways skating")
      local _,up=rotate(t,rotate(k,rotate(f,0,1,0)))
      assert(math.abs(up-1)<1e-5,"pad tilt")
      planted[i]=h<1e-7
      if frame>=10 and frame<=300 then
        if planted[i] and prev[i] then
          assert(math.abs(z-prev[i]+step)<1e-5,"sliding stance")
          plants[i]=(plants[i] or 0)+1
        end
        if h>.5 then lifts[i]=(lifts[i] or 0)+1 end
      end
      prev[i]=planted[i] and z or nil
      if frame==326 then assert(math.abs(bob+3.6)<.001,"brace not lowered") end
      if frame==340 then assert(math.abs(bob)<.001,"failed to rise") end
      if frame>=310 then
        assert(planted[i] and math.abs(z-a[3]-b[3])<1e-5,"failed to settle")
        assert(plants[i]>20 and lifts[i]>30,"insufficient stance or swing")
      end
    end
    assert(planted[1] or planted[2],"unsupported frame")
    assert(planted[1]==planted[4] and planted[2]==planted[3],"diagonal timing")
    if n==6 then assert(planted[1]==planted[5] and planted[2]==planted[6],"tripod timing") end
  end
  print(kind.." passed plant, swing, support and rest at cruise and full speed")
end

check("mite",176,4,3.24,2.88,4.37,-6.12,3.13,.68,.82)
check("kiln",78,4,6.79,3.66,11.84,-10.45,5.17,.67,.76)
check("bastion",54,6,15.6,3,14,-18.6,4.1,.79,.79)
check("harrow",45,4,9.3,5.27,14.15,-14.57,6.79,.89,.69)
check("locust",111,4,5.89,6.19,6.32,-12.08,5.23,.62,.98)
