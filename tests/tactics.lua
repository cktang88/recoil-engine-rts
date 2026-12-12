-- Deterministic decisions around real burst damage, shielding, status and
-- player overrides. navigation.sh covers movement and trajectories in Recoil.
local root="games/CalderaCommand.sdd/"
VFS={Include=function(path) return dofile(root..path) end}
function lowerkeys(t) return t end
local fleet=VFS.Include("units/fleet.lua")
local units={"bastion","bastion","arc","arc","mite","mite","aegis","titan","needle",
             "warden","osprey","locust"}
UnitDefs,WeaponDefs={},{}
for i,name in ipairs(units) do
    local def=fleet[name]
    local w=def.weaponDefs and def.weaponDefs.emitter
    UnitDefs[i]={name=name,maxWeaponRange=w and w.range or 0,speed=def.speed,
                 canFly=def.canFly,armorType=def.canFly and 1 or 0,
                 weapons=w and {{weaponDef=i}} or {}}
    if w then
        WeaponDefs[i]={damages={[0]=w.damage.default,[1]=w.damage.airframe},salvoSize=w.burst or 1,
            salvoDelay=w.burstRate,paralyzer=w.paralyzer,type=w.weaponType}
    end
end
local frame,enemies,shield=30,{5,6},false
local hp,stun,blocked,target,orders={}, {}, {}, {}, {}
Game={mapSizeX=6144,mapSizeZ=6144}
CMD={ATTACK=20,MOVE=10,FIGHT=16,STOP=0}
Spring={
    GetGameFrame=function() return frame end,
    GetUnitDefID=function(id) return id end,
    GetUnitTeam=function() return 1 end,
    GetUnitHealth=function(id)
        local max=fleet[units[id]].health
        return hp[id] or max,max,stun[id] or 0
    end,
    GetUnitIsStunned=function(id) return (stun[id] or 0)>0 end,
    GetUnitIsDead=function(id) return hp[id]==0 end,
    GetUnitPosition=function(id)
        local x=(id==9 or id<5) and 1000 or 1160+id*10
        return x,40,1000,x,65,1000
    end,
    GetUnitWeaponVectors=function() return 1000,65,1000 end,
    GetUnitVelocity=function() return 0,0,0 end,
    GetUnitWeaponState=function(id) return true,true,id==9 and 120 or 0,0 end,
    GetUnitWeaponTarget=function(id) return 1,true,target[id] end,
    GetUnitWeaponTestRange=function() return true end,
    GetUnitWeaponTestTarget=function() return true end,
    GetUnitWeaponHaveFreeLineOfFire=function(id,w,t) return not blocked[t] end,
    GetUnitsInCylinder=function(x,z,r)
        if r==215 then return shield and {7} or {} end
        return enemies
    end,
    GetGroundHeight=function() return 40 end,
    TestMoveOrder=function() return false end,
    SetUnitTarget=function(id,t,manual,user,index)
        assert(not manual and user and index==1)
        target[id]=t
        return true
    end,
    GiveOrderToUnit=function(id,cmd,p) orders[id]={cmd,p[1]} end,
    GetUnitCommandCount=function() return 0 end,
}
local t=VFS.Include("LuaRules/tactics.lua")
local function unit(id,mode)
    return {id=id,name=units[id],team=0,slot=id,mode=mode or 5}
end
local function update(u,focus)
    return t.update(u,1000,1000,frame,focus)
end
local a,b=unit(1),unit(2)
update(a)
assert(a.aim==5 and t.block(b,5) and not t.block(a,5))
update(b)
assert(b.aim==6 and not orders[2],"Hold must share fire without moving")
t.clear(a)
assert(not t.block(b,5),"canceled provisional shot")
blocked[5]=true
update(b)
assert(b.aim==6,"blocked target displaced a clean shot")
blocked[5]=nil
t.volleys.reset()
hp[8]=220
t.volleys.reserve(1,8)
assert(t.block(b,8),"nominally lethal attack")
shield=true
assert(not t.block(b,8),"shielded unit still needs another hit")
stun[7]=3000
assert(t.block(b,8),"disabled shield still counted")
b.mode,b.manual=0,{cmd=CMD.ATTACK,params={8}}
assert(not t.block(b,8) and update(b,8))
assert(orders[2][1]==CMD.ATTACK and orders[2][2]==8,"manual focus lost")
hp[8]=0
assert(not update(b,8) and not b.manual,"stale focus")
t.volleys.reset()
local c,d=unit(3),unit(4)
update(c)
assert(c.aim==5 and t.block(d,5) and not t.block(a,5),"EMP reduced HP budget")
update(d)
assert(d.aim==6,"duplicate EMP")
t.clear(c)
stun[5]=200
assert(t.block(d,5),"already disabled")
stun[5]=nil
t.volleys.reset()
local needle=unit(9,1)
assert(not update(needle) and not orders[9],"backed into impassable ground")
Spring.TestMoveOrder=function() return true end
frame=150
Spring.GetUnitWeaponState=function() return true,false,230,0 end
needle.mode=0
needle.manual={cmd=CMD.MOVE,params={1500,40,1000}}
assert(not update(needle) and not orders[9],"kite interrupted direct move")
needle.mode,needle.manual=2,nil
assert(update(needle) and orders[9][1]==CMD.MOVE and orders[9][2]<1000,"no reload step")
print("Target priority, shielding, EMP, manual focus and skirmish limits passed")

-- Aircraft priority wins even against a damaged, nearby ground target.
-- Covered or obstructed aircraft release flak to other targets.
t.volleys.reset()
local warden=unit(10)
enemies={5,11}
hp[5]=15
Spring.GetUnitWeaponState=function() return true,true,0,0 end
update(warden)
assert(warden.aim==11 and t.volleys.incoming(11)==324,"missed Osprey priority")
blocked[11]=true
update(warden)
assert(warden.aim==5 and t.volleys.incoming(5)==81,"no flak fallback")
blocked[11]=nil
hp[11]=100
t.volleys.reserve(1,11)
update(warden)
assert(warden.aim==5,"already covered aircraft attracted another salvo")
t.volleys.reset()
hp[5],hp[11]=nil,nil
enemies={5}
local locust=unit(12)
update(locust)
assert(locust.aim==5 and t.block(c,5) and not t.block(a,5),"Locust conflicts with Arc stun")
local osprey=unit(11,1)
blocked[5]=true
local route=t.nav.position
t.nav.position=function() error("aircraft attempted ground flank") end
update(osprey)
t.nav.position=route
blocked[5]=nil
t.volleys.reset()
print("Warden aircraft priority, EMP overlap and gunship movement passed")

-- Bound dense target scoring while rotating the sampled candidates.
-- The nearest threat and previous aim have guaranteed slots in the scan.
local checks,seen=0,{}
enemies={}
for i=1,300 do
    local id=i+100
    enemies[i]=id
    units[id]="mite"
    UnitDefs[id]=UnitDefs[5]
end
Spring.GetUnitNearestEnemy=function() return 400 end
Spring.GetUnitWeaponTestTarget=function(id,w,enemy)
    checks=checks+1
    seen[enemy]=true
    return enemy==400
end
t.clear(a)
for i=1,15 do
    frame=frame+15
    checks=0
    update(a)
    assert(a.aim==400,"nearest skipped in dense group")
    assert(checks<=26,"unbounded target scans")
end
for _,id in ipairs(enemies) do assert(seen[id],"stale target sample") end

-- Distinct per-army quotas prevent one large wave monopolizing the search.
-- Test a deliberately unreachable point so all five path probes are used.
local requests=0
UnitDefs[1].moveDef={id=1}
UnitDefs[2].moveDef={id=1}
Spring.RequestPath=function() requests=requests+1 end
Spring.GetUnitWeaponHaveFreeLineOfFire=function() return true end
local nav=t.nav
frame=frame+15
for i=1,50 do
    local p,deferred=nav.position(a,5,1000,1000,365)
    assert(not p and (not not deferred)==(i>12))
end
assert(requests==60,"unbounded path queries")
b.team=1
nav.position(b,5,1000,1000,365)
assert(requests==65,"shared flank quota")
frame=frame+15
nav.position(a,5,1000,1000,365)
assert(requests==70,"flank quota did not reset")
print("Dense target rotation and per-army path budgets passed")
