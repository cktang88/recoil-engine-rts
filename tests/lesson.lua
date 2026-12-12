-- Drive the practice session through the same messages as the live HUD.
local world=dofile("tests/world.lua")
local cfg,units,rules=world.cfg,world.units,world.rules
local send,tick=world.send,world.tick
local function unit(name,team)
    for _,u in pairs(units) do
        if u.name==name and u.team==(team or 0) then return u end
    end
    error("missing "..name)
end

gadget:RecvLuaMsg("tutorial",1)
assert(rules.training==0 and rules.started==0,"foreign player opened the lesson")
send("tutorial")
assert(rules.training==1 and rules.started==1 and rules.difficulty==1)
assert(rules.trainingMoved==0 and rules.trainingQueued==0)
assert(rules.count0==22 and rules.count1==22 and rules.doctrine==5 and rules.auto==0)
local initial,rival=rules.cash0,rules.cash1
assert(initial>=cfg.industry.extractor.cost+cfg.industry.generator.cost+
               cfg.industry.factory.cost+cfg.cost.titan)
tick(60)
assert(rules.seconds==0 and rules.cash0==initial+60*7 and rules.income1==0)
assert(rules.queued0==0 and rules.count0==22)
for _,u in pairs(units) do
    if cfg.roster[u.name] then assert(u.order==5,"unit left Hold") end
    if u.team==1 then assert(u.cmd==CMD.FIRE_STATE and u.params[1]==0) end
end
assert(gadget:UnitPreDamaged(rules.hq0,nil,0,100)==0)
assert(gadget:UnitPreDamaged(rules.hq1,nil,1,100)==0)

local runner=unit("mite")
local x,z=unpack(cfg.nodes[1])
local move="move "..x.." "..z.." "
send(move..unit("strider",1).id)
send(move..rules.hq0)
send(move..unit("arc").id)
send(move..unit("osprey").id)
send("move "..(x+161).." "..z.." "..runner.id)
send("line "..x.." "..z.." "..x.." "..(z+10).." "..runner.id)
assert(rules.trainingMoved==0,"invalid or unrelated lesson move")
send(move..runner.id)
assert(rules.trainingMoved==1 and runner.cmd==CMD.MOVE and runner.order==0)
assert(runner.params[1]==x and runner.params[3]==z and rules.owner1==-1)
runner.x,runner.z=x,z
tick(5)
assert(rules.owner1==0 and rules.income0==9,"practice capture failed")

send("build 1")
send("build 2")
send("build 3")
send("production 3 train mite")
send("production 0 train mite")
assert(rules.trainingQueued==0 and rules.queue==1)
tick(14)
assert(rules.line3_auto==0 and rules.line3_queue==0)
assert(rules.power0==9 and rules.demand0==4 and rules.income0==15)
send("production 3 train invalid")
assert(rules.trainingQueued==0)
send("production 3 train strider")
assert(rules.trainingQueued==1 and rules.line3_queue==1)
tick(cfg.roster.strider.seconds)
assert(rules.count0==24 and rules.line3_queue==0 and rules.trainingQueued==1)
send("capture")
tick(.5)
assert(rules.doctrine==1 and runner.cmd==CMD.FIGHT)
unit("strider").x,unit("strider").z=unpack(cfg.nodes[2])
unit("wisp").x,unit("wisp").z=unpack(cfg.nodes[3])
tick(20)
assert(rules.owner2==0 and rules.owner3==0 and rules.score0==0)
assert(rules.seconds==0 and rules.winner==-1)
assert(rules.count1==22 and rules.cash1==rival and rules.queued1==0 and rules.pad7==-1)

-- Leaving via restart must restore the deployment gallery and normal matches.
send("restart")
assert(rules.started==0 and rules.training==0)
assert(rules.trainingMoved==0 and rules.trainingQueued==0)
assert(rules.cash0==420 and rules.auto==1 and rules.doctrine==1 and rules.pad3==-1)
send("start 3 patrol")
send("tutorial")
assert(rules.training==0 and rules.count0==10 and rules.difficulty==3)
tick(3)
assert(rules.seconds==3 and rules.pad7>0 and rules.income1==9)
assert(gadget:UnitPreDamaged(rules.hq1,nil,1,100)>0)
print("Practice orders, economy, passive rival, score freeze and reset passed")
