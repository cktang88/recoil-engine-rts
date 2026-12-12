-- Use the game's actual burst sizes, damage and EMP definitions.
local root="games/CalderaCommand.sdd/"
VFS={Include=function(path) return dofile(root..path) end}
function lowerkeys(t) return t end
local defs=VFS.Include("units/fleet.lua")
local frame,projectiles,state=0,{},{}
UnitDefs,WeaponDefs={},{}
for i,name in ipairs({"titan","strider","arc","needle","tempest","mite","mender"}) do
    local unit=defs[name]
    local w=unit.weaponDefs and unit.weaponDefs.emitter
    UnitDefs[i]={weapons=w and {{weaponDef=i}} or {}}
    if w then
        WeaponDefs[i]={damages={[0]=w.damage.default},salvoSize=w.burst or 1,
            salvoDelay=w.burstRate,projectiles=1,paralyzer=w.paralyzer,type=w.weaponType}
    end
end
-- A synthetic two-pellet burst exercises the engine's per-shot API.
UnitDefs[8]={weapons={{weaponDef=8}}}
WeaponDefs[8]={damages={[0]=12},projectiles=2,salvoSize=2,salvoDelay=.1}
Spring={
    GetGameFrame=function() return frame end,
    GetUnitDefID=function(id) return id end,
    GetUnitWeaponState=function(id,index,key)
        assert(index==1)
        local s=state[id] or {}
        if key=="salvoLeft" then return s.left or 0 end
        return true,true,s.reload or 0,s.left or 0
    end,
    GetProjectileTarget=function(pid)
        local t=projectiles[pid]
        if t then return string.byte("u"),t end
        return string.byte("g"),{1,2,3}
    end,
    GetProjectileTimeToLive=function(pid) return pid==17 and 4 or 120 end,
}
local v=VFS.Include("LuaRules/volleys.lua")
local function check(id,hp,emp,shooter)
    local a,b=v.incoming(id,shooter)
    assert(a==hp and b==emp,string.format("target %d expected %d/%d, got %d/%d",id,hp,emp,a,b))
end
local function fire(pid,owner,target,left)
    state[owner]={reload=frame+60,left=left}
    projectiles[pid]=target
    v.created(pid,owner,owner)
end
local per,burst,emp=v.profile(1)
assert(per==390 and burst==780 and not emp)
assert(select(2,v.profile(5))==822 and select(3,v.profile(3)))
assert(v.profile(7)==0)

-- Same-pass commitments must be visible to allies, never twice to self.
v.reserve(1,20)
v.reserve(1,20)
v.reserve(2,20)
v.reserve(3,20)
check(20,906,1390)
check(20,126,1390,1)
check(20,906,0,3)
v.reserve(2,21)
check(20,780,1390)
check(21,126,0)
fire(10,1,20,1)
check(20,780,1390)
check(20,390,1390,1)
v.reserve(1,20)
check(20,780,1390)
fire(11,1,20,0)
fire(12,3,20,0)
v.reserve(1,20) -- reloading
check(20,780,1390,1)
v.destroyed(10) -- impact
v.destroyed(10) -- subsequent projectile destruction
check(20,390,1390)
v.dead(1) -- second shot keeps flying
check(20,390,1390)
v.dead(20)
check(20,0,0)
fire(11,2,21,2) -- recycled ID
v.destroyed(12)
check(21,126,0)
v.cancel(2)
check(21,42,0)
v.destroyed(11)
check(21,0,0)

-- The engine reports identical salvoLeft for both pellets in one shot.
v.reserve(8,25)
check(25,48,0)
fire(13,8,25,1)
fire(14,8,25,1)
check(25,48,0)
fire(15,8,25,0)
fire(16,8,25,0)
check(25,48,0)
v.reset()
check(25,0,0)

-- Visual beams and missed ground shots never tie up another attacker.
v.reserve(4,20)
check(20,484,0)
fire(16,4,20,0)
check(20,0,0)
v.reserve(5,20)
fire(16,5,nil,5)
check(20,0,0)
fire(17,6,20,0)
check(20,13,0)
frame=4
v.tick(frame)
check(20,0,0)
state[6]={reload=9}
v.reserve(6,30)
check(30,13,0)
frame=22
v.tick(frame)
check(30,0,0)
-- A burst interrupted mid-turn can lose its next shot without creating
-- another projectile. Release its unlaunched remainder after one shot gap.
fire(18,1,26,1)
v.reserve(1,26)
check(26,780,0)
frame=frame+12
v.tick(frame)
check(26,390,0)
v.dead(26)
check(26,0,0)
-- Pending and launched reservations for the same target are removed
-- regardless of shooter count or the order of destruction callbacks.
state[1],state[2],state[3]={},{},{}
v.reserve(1,27)
v.reserve(2,27)
fire(20,3,27,0)
check(27,906,1390)
v.dead(27)
check(27,0,0)
v.reserve(2,27) -- the engine has reused both the unit ID and a shooter
check(27,126,0,1)
v.destroyed(20) -- old target projectile expires after a new reservation
v.cancel(1)
check(27,126,0)
-- Check the same anti-air bonus across the unlaunched, partially fired
-- and airborne phases of the Warden salvo.
local armor=VFS.Include("gamedata/armordefs.lua").airframe
local airset={}
for _,name in ipairs(armor) do airset[name]=true end
for name,def in pairs(defs) do assert((airset[name]==true)==def.canFly,name) end
local w=defs.warden.weaponDefs.emitter
UnitDefs[9]={weapons={{weaponDef=9}}}
UnitDefs[3].armorType=1
WeaponDefs[9]={damages={[0]=w.damage.default,[1]=w.damage.airframe},
    salvoSize=w.burst,salvoDelay=w.burstRate,type=w.weaponType}
v.reset()
v.reserve(9,3)
check(3,324,0)
fire(30,9,3,2)
check(3,324,0)
check(3,108,0,9)
fire(31,9,3,1)
fire(32,9,3,0)
check(3,324,0,9)
v.destroyed(30)
check(3,216,0)
fire(33,9,6,0)
check(6,27,0)
print("Volley commitments, in-flight damage, bursts, EMP, expiry and ID reuse passed")
