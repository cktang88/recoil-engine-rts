-- Exercise player messages and the synced strategy gadget. Reposition units
-- explicitly to test tactical decisions without simulating pathfinding.
local world=dofile("tests/world.lua")
local cfg,rules,units=world.cfg,world.rules,world.units
local send,tick=world.send,world.tick
-- The deployment gallery, mirrored armies and baked map starts must agree.
for _,map in ipairs({"Caldera","NeedlePass"}) do
    local info=dofile("maps/"..map..".sdd/mapinfo.lua")
    for side=0,1 do
        local start=info.teams[side].startPos
        assert(start.x==cfg.bases[side][1] and start.z==cfg.bases[side][2],map.." start")
    end
end
assert(cfg.nodes[3][1]==Game.mapSizeX/2 and cfg.nodes[3][2]==Game.mapSizeZ/2)
local function deploy(formation,size)
    if rules.started==1 then send("restart") end
    send("start 2 "..formation)
    send("production 0 auto")
    assert(rules.count0==size and rules.count1==size,formation)
    local occupied={}
    for _,u in pairs(units) do
        if cfg.roster[u.name] then
            local x=u.team==0 and u.x or Game.mapSizeX-u.x
            local key=x..","..u.z
            assert(math.abs(x-cfg.bases[0][1])<=500 and math.abs(u.z-cfg.bases[0][2])<=450,
                   u.name.." outside deployment area")
            occupied[key]=occupied[key] or {}
            assert(not occupied[key][u.team],"duplicate starting pad")
            occupied[key][u.team]=u.name
        end
    end
    for _,pair in pairs(occupied) do assert(pair[0]==pair[1],"asymmetric deployment") end
end
local function unit(name,team)
    for _,u in pairs(units) do
        if u.name==name and u.team==(team or 0) then return u end
    end
    error("missing "..name)
end
local function park(u,point)
    u.x,u.z=point[1],point[2]
end

-- A line preserves lateral ordering even if the player clicked in reverse.
-- Duplicate, foreign and nonmobile IDs must not consume formation slots.
deploy("patrol",10)
deploy("armada",22)
local left,mid,right=unit("bastion"),unit("strider"),unit("mite")
local enemy=unit("mite",1)
assert(left.x<mid.x and mid.x<right.x)
send("line 1200 1400 1800 1400 "..table.concat({
    right.id,left.id,left.id,enemy.id,rules.hq0,mid.id}," "))
for i,u in ipairs({left,mid,right}) do
    assert(u.cmd==CMD.MOVE and u.params[1]==900+i*300 and u.params[3]==1400,u.name)
end
assert(enemy.order==1 and unit("wisp").order==1 and rules.doctrine==-1)
send("move 5500 5200 "..right.id)
assert(right.params[1]==5500 and right.params[3]==5200,"move clipped inside enlarged map")
send("move -5 "..(Game.mapSizeZ+1).." "..right.id)
assert(right.params[1]==32 and right.params[3]==Game.mapSizeZ-32)
send("attack "..left.id.." "..right.id)
assert(right.cmd==CMD.MOVE,"friendly target accepted")
send("attack "..enemy.id.." "..right.id.." "..unit("mender").id)
assert(right.cmd==CMD.ATTACK and right.params[1]==enemy.id)
tick(.5)
assert(unit("mender").cmd==CMD.GUARD,"support unit must escort on attack")
-- A mixed selection should never cause a ground-only unit to chase air.
local gunship=unit("arc",1)
Spring.GetUnitWeaponTestTarget=function(id,weapon,target)
    assert(weapon==1 and target==gunship.id)
    return units[id].name~="mite"
end
send("attack "..gunship.id.." "..mid.id.." "..right.id)
assert(mid.cmd==CMD.ATTACK and mid.params[1]==gunship.id)
assert(right.cmd==CMD.ATTACK and right.params[1]==enemy.id)
Spring.GetUnitWeaponTestTarget=nil
send("defend")
assert(rules.doctrine==2)
send("production 0 train mite")
tick(2)
assert(rules.count0==23 and rules.doctrine==2,"reinforcements must inherit fleet order")
send("priority 3")
assert(rules.priority==3)
send("priority 3")
assert(rules.priority==0)

-- A damaged unit returns to base, then resumes its own waypoint.
park(left,{1700,2000})
send("move 2300 1800 "..left.id)
left.hp=left.max*.27
tick(.5)
assert(left.repairing==1 and left.cmd==CMD.MOVE)
local home=cfg.bases[0]
assert((left.params[1]-home[1])^2+(left.params[3]-home[2])^2<201^2,"retreat outside repair area")
park(left,cfg.bases[0])
tick(8)
assert(left.repairing==0 and left.params[1]==2300 and left.params[3]==1800)

-- Repair one patient at 65 HP/s, only in reach, even on hold. Check
-- non-stacking defense with two carriers, then disable both via EMP.
deploy("armada",22)
send("stop")
local drone,patient,guard=unit("mender"),unit("titan"),unit("aegis")
park(drone,{1700,1700})
park(patient,{1700+cfg.repairRadius+1,1700})
patient.hp=patient.max-100
tick(.5)
assert(patient.hp==patient.max-100)
park(patient,{1700+cfg.repairRadius-1,1700})
tick(1)
assert(drone.patient==patient.id and patient.hp==patient.max-35)
drone.stunned=true
tick(1)
assert(patient.hp==patient.max-35)
drone.stunned=false
tick(1.5)
assert(patient.hp==patient.max and drone.patient==-1)
local function damage(u) return gadget:UnitPreDamaged(u.id,nil,u.team,100) end
park(guard,{patient.x+cfg.shieldRadius+1,patient.z})
assert(damage(patient)==100)
park(guard,{patient.x+cfg.shieldRadius-1,patient.z})
assert(damage(guard)==100 and damage(patient)==65)
send("production 0 train aegis")
tick(cfg.roster.aegis.seconds)
local second
for _,u in pairs(units) do
    if u.name=="aegis" and u.team==0 and u~=guard then second=u end
end
park(assert(second),{patient.x-100,patient.z})
assert(damage(patient)==65)
guard.stunned=true
assert(damage(patient)==65)
second.stunned=true
assert(damage(patient)==100)

-- The defensive stance requires Hold, time and stillness.
local spider=unit("harrow")
park(spider,{3100,1450})
send("move 3600 1200 "..spider.id)
assert(damage(spider)==100)
send("stop "..spider.id)
spider.vx=1
tick(3)
assert(damage(spider)==100)
spider.vx=nil
tick(2)
assert(damage(spider)==100)
tick(.5)
assert(spider.braced==1 and damage(spider)==70)
guard.stunned=false
park(guard,{spider.x+120,spider.z})
assert(damage(spider)==65)
guard.stunned=true
send("capture "..spider.id)
assert(spider.braced==0 and damage(spider)==100)

-- Unstunned ground units capture, capped at three. Contesting freezes
-- charge, then a change of owner must pass through neutral.
deploy("legion",42)
local point=cfg.nodes[3]
local walker=unit("strider")
park(unit("arc"),point)
park(unit("osprey"),point)
park(walker,point)
walker.stunned=true
tick(1)
assert(rules.capture3==0)
walker.stunned=false
local allies={walker,unit("mite"),unit("wisp"),unit("kiln")}
for _,u in ipairs(allies) do park(u,point) end
tick(.5)
assert(rules.capture3==30)
local challenger=unit("mite",1)
park(challenger,point)
tick(1)
assert(rules.contested3==1 and rules.capture3==30)
for _,u in ipairs(allies) do park(u,cfg.bases[0]) end
tick(1.5)
assert(rules.owner3==-1 and rules.capture3==0)
tick(5)
assert(rules.owner3==1 and rules.capture3==-100 and rules.income1>=9)
park(walker,point)
tick(1)
assert(rules.contested3==1 and rules.owner3==1 and rules.capture3==-100)
park(challenger,cfg.bases[1])
tick(5)
assert(rules.owner3==-1 and rules.capture3==0)
tick(5)
assert(rules.owner3==0 and rules.capture3==100)
park(unit("titan"),cfg.nodes[1])
park(unit("bastion"),cfg.nodes[2])
tick(5)
assert(rules.score0==1 and rules.income0==13)
park(unit("lance"),cfg.nodes[4])
park(unit("needle"),cfg.nodes[5])
tick(5)
local score=rules.score0
tick(1)
assert(rules.score0==score+3 and rules.income0==17)
tick(math.ceil((cfg.goal-rules.score0)/3))
assert(rules.winner==0 and rules.reason==1 and rules.score0==cfg.goal)

-- Match outcomes must freeze the simulation and reject further purchases.
deploy("armada",22)
Spring.DestroyUnit(rules.hq1)
tick(.5)
assert(rules.winner==0 and rules.reason==2)
local cash=rules.cash0
send("production 0 train wisp")
tick(2)
assert(rules.cash0==cash and rules.queued0==0)
deploy("armada",22)
send("resign")
assert(rules.winner==1 and rules.reason==3)
print("Deployment, formations, orders, repairs, defense, capture and outcomes passed")
