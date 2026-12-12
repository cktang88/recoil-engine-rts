-- Exercise both modes using the real synced message handler. The standalone
-- engine tests also verify actual deployments and production on both maps.
local w=dofile("tests/world.lua")
local r,units,tick,send=w.rules,w.units,w.tick,w.send
Spring.GetGroundHeight=function() return 40 end
send("start 2 armada frontier")
assert(r.frontier==1 and r.assist==0 and r.count0==22 and r.cash0==1150)
local deposits=r.siteCount
assert(deposits>=30 and deposits%2==0)
for i=1,deposits,2 do
    assert(r["siteX"..i]+r["siteX"..(i+1)]==Game.mapSizeX)
    assert(r["siteZ"..i]==r["siteZ"..(i+1)])
end
send("production 0 auto")
send("place extractor 580 2760")
send("place factory 960 3072") -- Citadel
send("place factory 3000 4400") -- unsupported
send("place generator 0 0")
send("place generator "..r.siteX1.." "..r.siteZ1)
assert(r.cash0==1150 and r.siteCount==deposits)
send("build 1")
assert(r.pad1>0 and r.cash0==1070)
send("build 1")
assert(r.cash0==1070 and r.survey==0)
send("place factory 536 3062")
local factory=deposits+1
assert(r.siteCount==factory and r["siteKind"..factory]=="factory")
assert(r["siteX"..factory]==544 and r["siteZ"..factory]==3056)
assert(r.cash0==860)
send("place factory 545 3056")
assert(r.cash0==860 and r.siteCount==factory)
send("place generator 900 3520")
assert(r.siteCount==factory+1 and r.cash0==750)
send("production "..factory.." train mite")
assert(r.queued0==0)
tick(14)
assert(r.power0==9 and r.demand0==4 and r.income0==36)
send("production "..factory.." plan all")
assert(r.auto==1 and r.plan==2 and r["line"..factory.."_plan"]==2)
send("production 0 auto")
send("production "..factory.." auto")
send("production "..factory.." cancel 1")
send("production "..factory.." train mite")
tick(1)
assert(r.count0==23)
local before=r.siteCount
Spring.DestroyUnit(r["pad"..factory])
send("place generator 537 3062")
assert(r.siteCount==before and r["siteKind"..factory]=="generator","vacated slot was not reused")
send("build "..(deposits-1)) -- distant deposit
assert(r.survey==deposits-1)
send("build "..(deposits-1))
assert(r.survey==0)
local remote=deposits-1
send("build "..remote)
assert(r.survey==remote and r["pad"..remote]<0)
local scout
for _,u in pairs(units) do if u.name=="wisp" and u.team==0 then scout=u end end
scout.x,scout.z=r["siteX"..remote]-210,r["siteZ"..remote]
tick(4)
assert(r.survey==0 and r["pad"..remote]>0,"survey did not become a mine")
send("survey 0 invalid 1 7 7 9 11 9999")
assert(r.survey==7 and r.claim7==1 and r.claim9==2 and r.claim11==3 and r.surveyCount==3)
send("build 9")
assert(r.claim9==0 and r.claim11==2 and r.surveyCount==2)
send("survey clear")
assert(r.survey==0 and r.surveyCount==0 and r.claim7==0)
send("assist")
assert(r.assist==1)
tick(12)
assert(r.score0==0 and r.score1==0 and r.winner==-1)
Spring.DestroyUnit(r.hq1)
tick(.5)
assert(r.winner==0 and r.reason==2)
send("restart")
send("start 1 armada")
assert(r.frontier==0 and r.siteCount==#w.cfg.pads and r.cash0==420)
send("place factory 536 3062")
assert(r.cash0==420 and r.siteCount==#w.cfg.pads)
print("Frontier placement, surveys, grid, factory, site reuse, Citadel victory and reset passed")
