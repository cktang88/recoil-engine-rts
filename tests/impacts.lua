-- Run both sides of the synced damage event, with a recording GL backend.
local frame,started,callback=30,1,nil
local vertices,lights,contacts,uniforms=0,0,0,{}
local function noop() end
gadget={}
gadgetHandler={IsSyncedCode=function() return true end,
  AddSyncAction=function(_,name,fn) assert(name=="armorhit") callback=fn end,
  RemoveSyncAction=function(_,name) assert(name=="armorhit") callback=nil end}
UnitDefs={{name="strider",health=880,canMove=true},{name="citadel",health=11000},
          {name="relay",health=99999}}
WeaponDefs={{type="LaserCannon"},{type="BeamLaser"}}
Spring={
  GetUnitPosition=function(id)
    if id==9 then return 0,0,-200,0,20,-200 end
    return 0,0,0,0,20,0
  end,
  GetGameFrame=function() return frame end, GetFrameTimeOffset=function() return 0 end,
  GetUnitCollisionVolumeData=function() return 36,45,36 end,
  GetGameRulesParam=function() return started end, Echo=noop,
  IsSphereInView=function() return true end,GetCameraPosition=function() return 10,70,400 end,
  ValidUnitID=function() return true end,GetUnitWeaponVectors=function() return 0,20,-160 end,
}
GL={QUADS=7}
gl=setmetatable({
  GetUniformLocation=function(_,name) return name end,
  Uniform=function(name,...) uniforms[name]={...} end,
  BeginEnd=function(_,fn,...) fn(...) end,
  Vertex=function(x,y,z)
    assert(x*x+y*y+z*z<1e6,"non-finite or misplaced spark")
    vertices=vertices+1
  end,
},{__index=function() return noop end})
function SendToUnsynced(name,...)
  if name=="armorhit" then contacts=contacts+1 callback(name,...)
  elseif name=="ionlight" then lights=lights+1 end
end
local root="games/CalderaCommand.sdd/LuaRules/"
dofile(root.."Gadgets/light_events.lua")
local fx=dofile(root.."impacts.lua")
fx.start(1)
local function read(id)
  fx.update()
  fx.bind(id,2,20,0)
  return uniforms.hitPatch,uniforms.hitMotion
end
gadget:Explosion(1,16,22,0,9,7)
gadget:UnitDamaged(1,1,0,0,false,1,7,9)
gadget:UnitDamaged(2,3,0,100,false,1,7,9)
assert(contacts==0 and lights==1,"miss or rejected damage reacted")
gadget:UnitDamaged(1,1,0,200,false,1,7,9)
frame=frame+1
local patch,kick=read(1)
assert(patch[1]==18 and patch[2]==22 and patch[4]>0 and kick[1]<0 and kick[2]==0)
assert(read(2)[4]==0,"hit leaked to another hull")
fx.draw()
assert(vertices>0 and vertices%4==0)
gadget:UnitDamaged(2,2,0,200,false,1,7,9)
gadget:Explosion(2,10,20,0,9,8)
gadget:UnitDamaged(3,1,0,100,true,2,8,9)
frame=frame+1
patch,kick=read(2)
assert(patch[3]<0 and kick[1]==0 and kick[2]==0,"stale contact or mobile building")
assert(read(3)[4]<0 and lights==3,"EMP or instant launch missing")
fx.remove(3)
assert(read(3)[4]==0)
frame=frame+24
assert(read(1)[4]==0)
vertices=0
fx.draw()
assert(vertices==0)
for id=10,109 do gadget:UnitDamaged(id,1,0,310,false,1,7,9) end
frame=frame+1
fx.update()
fx.draw()
assert(vertices==64*15*4,"particle budget")
started=0
assert(read(109)[4]==0,"restart retained a hit")
fx.release()
assert(not callback)
print("Armor hits, misses, shudder, EMP, spark budget and cleanup passed")
