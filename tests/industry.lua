-- Drive the actual synced gadget through its player protocol, with a minimal
-- stationary world. Full physics and autonomous play are covered by skirmish.sh.
local root="games/CalderaCommand.sdd/"
local rules,units,last,frame={},{},0,0
local function noop() end
gadget={}
gadgetHandler={IsSyncedCode=function() return true end}
VFS={Include=function(path) return dofile(root..path) end}
Game={mapSizeX=4096,mapSizeZ=4096}
CMD={MOVE=1,FIGHT=2,STOP=3,ATTACK=4}
local cfg=VFS.Include("config.lua")
Spring={
    GetModOptions=function() return {} end,
    GetPlayerInfo=function(p) return "tester",true,false,p end,
    GetGaiaTeamID=function() return 2 end,
    GetGameFrame=function() return frame end,
    GetGroundHeight=function() return 0 end,
    SetGameRulesParam=function(k,v) rules[k]=v end,
    GetGameRulesParam=function(k) return rules[k] end,
    SetUnitRulesParam=function(id,k,v) units[id][k]=v end,
    GetUnitPosition=function(id) local u=units[id] return u.x,0,u.z end,
    GetUnitTeam=function(id) return units[id].team end,
    GetUnitHealth=function(id) local u=units[id] return u.hp,u.max end,
    SetUnitHealth=function(id,hp) units[id].hp=hp end,
    GetUnitCommandCount=function() return 1 end,
    GetUnitIsStunned=function(id) return units[id].stunned end,
    GiveOrderToUnit=function(id,cmd,params) units[id].cmd,units[id].params=cmd,params end,
    CreateUnit=function(name,x,y,z,dir,team)
        last=last+1
        local max=cfg.industry[name] and cfg.industry[name].hp or 100
        units[last]={team=team,name=name,x=x,z=z,hp=max,max=max}
        return last
    end,
    DestroyUnit=function(id)
        gadget:UnitDestroyed(id,nil,units[id].team)
        units[id]=nil
    end,
    GetUnitsInCylinder=function(x,z,r,team)
        local ids={}
        for id,u in pairs(units) do
            if (team==nil or u.team==team) and (x-u.x)^2+(z-u.z)^2<=r*r then ids[#ids+1]=id end
        end
        return ids
    end,
    GetTeamUnits=function(team) return Spring.GetUnitsInCylinder(0,0,8000,team) end,
    SetUnitBlocking=noop, SetUnitNeutral=noop, SetGlobalLos=noop, SetUnitAlwaysVisible=noop,
}
local function send(msg) gadget:RecvLuaMsg(msg,0) end
local function tick(seconds)
    for _=1,seconds*2 do frame=frame+15 gadget:GameFrame(frame) end
end
dofile(root.."LuaRules/Gadgets/strategy.lua")
gadget:GameStart()
send("start 2 armada")
send("production 0 auto")
gadget:RecvLuaMsg("build 1",1)
send("build 7") -- opponent base
send("build 14") -- neutral relay
send("build -1")
send("build invalid")
assert(rules.cash0==420 and rules.pad1==-1 and rules.pad7==-1 and rules.pad14==-1)
send("build 1")
send("build 3")
send("build 1")
send("build 6") -- insufficient funds
send("production 3 train mite") -- still constructing
assert(rules.cash0==130 and rules.queued0==0 and rules.pad6==-1)
local mine=units[rules.pad1]
mine.hp=mine.hp-50
tick(6.5)
assert(rules.income0==7 and mine.built<1)
tick(.5)
assert(rules.income0==13 and mine.built==1 and math.abs(mine.hp-mine.max+50)<.01)
tick(7)
assert(rules.rate0==75 and rules.demand0==4 and rules.income0==11)
send("production 3 auto")
send("production 3 cancel 1")
send("production 0 train mite")
send("production 3 train mite")
send("production 3 rally 2020 2030")
tick(1)
assert(rules.progress==.5 and rules.line3_progress==.375 and rules.queued0==2)
tick(2)
assert(rules.count0==14 and rules.queued0==0)
local rallied=false
for _,u in pairs(units) do
    if u.team==0 and u.name=="mite" and u.cmd==CMD.MOVE and u.params[1]==2020 then rallied=true end
end
assert(rallied and rules.rx==0 and rules.line3_rz==2030)
send("build 2")
tick(9)
assert(rules.power0==9 and rules.rate0==100 and rules.income0==13)
local before=rules.cash0
for _=1,9 do send("production 3 train mite") end
assert(rules.line3_queue==8 and rules.cash0==before-8*24)
send("production 3 cancel 1")
assert(rules.line3_queue==7 and rules.cash0==before-7*24)
Spring.DestroyUnit(rules.pad3)
tick(1)
assert(rules.pad3==-1 and rules.queued0==0 and rules.cash0==before+13)
send("build 3")
assert(rules.pad3>0 and rules.line3_queue==0 and rules.line3_rx==0)
tick(16)
send("production 3 auto")
send("production 3 cancel 1")
-- Capture A, then deploy an independent forward factory.
for _,u in pairs(units) do
    if u.name=="strider" and u.team==0 then u.x,u.z=unpack(cfg.nodes[1]) break end
end
tick(5)
assert(rules.owner1==0)
send("build 14")
assert(rules.pad14>0)
tick(15)
assert(units[rules.pad14].built==1 and rules.demand0==7)
Spring.DestroyUnit(rules.pad2)
tick(1)
assert(rules.power0==3 and rules.rate0==43)
send("production 14 auto")
send("production 14 cancel 1")
-- Keep buying until deployed units and all simultaneous queues hit the shared cap.
for _=1,150 do
    for _,i in ipairs({0,3,14}) do send("production "..i.." train mite") end
    tick(1)
    assert(rules.count0+rules.queued0<=cfg.limit)
end
assert(rules.count0+rules.queued0==cfg.limit and rules.progress==1)
-- Empty the obstructed Citadel exits so the paid backlog can leave.
for _,u in pairs(units) do
    if u.name=="mite" and u.team==0 then u.x,u.z=1500,2200 end
end
tick(20)
assert(rules.count0==cfg.limit and rules.queued0==0)
send("restart")
assert(rules.started==0 and rules.power0==3 and rules.pad1==-1 and rules.pad14==-1 and rules.cash0==420)
print("Industry, orders, grid, refunds, expansion, capacity and restart passed")
