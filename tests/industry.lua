local world=dofile("tests/world.lua")
local rules,units,cfg=world.rules,world.units,world.cfg
local send,tick=world.send,world.tick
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
-- Orders in the extended southeast region remain valid.
send("production 3 rally 5120 4980")
send("production 3 rally 7000 7000")
assert(rules.line3_rx==5120 and rules.line3_rz==4980)
tick(1)
assert(rules.progress==.5 and rules.line3_progress==.375 and rules.queued0==2)
tick(2)
assert(rules.count0==14 and rules.queued0==0)
local rallied=false
for _,u in pairs(units) do
    if u.team==0 and u.name=="mite" and u.cmd==CMD.MOVE and u.params[1]==5120 and u.params[3]==4980 then rallied=true end
end
assert(rallied and rules.rx==0 and rules.line3_rz==4980)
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
