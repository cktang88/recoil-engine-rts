-- All decisions affecting the battle run on the simulation clock. The HUD is
-- only a client of this gadget, including when an army is on autopilot.
function gadget:GetInfo()
    return {name="Caldera command", desc="Skirmish simulation", layer=10, enabled=true}
end
if not gadgetHandler:IsSyncedCode() then return false end

local cfg = VFS.Include("config.lua")
local F=VFS.Include("LuaRules/frontier.lua")
local relayPads,relayLimit=cfg.pads,cfg.limit
local frontier,revision=false,0
local works = VFS.Include("LuaRules/earthworks.lua")
local formations=VFS.Include("LuaRules/formation.lua")
local tactics=VFS.Include("LuaRules/tactics.lua")
local nav,volleys=tactics.nav,tactics.volleys
local earthSerial=0
local testOption = Spring.GetModOptions().autotest
local test = testOption == true or tostring(testOption) == "1"
local publish = Spring.SetGameRulesParam
local order = Spring.GiveOrderToUnit
local plans = cfg.plans
local support = {mender=true,aegis=true}
local patrol = {wisp=true,strider=true,bastion=true,lance=true,mite=true,kiln=true,needle=true,mender=true}
local doctrine = {capture=1, defend=2, assault=3, retreat=4, stop=5}
local number = {}
for i,name in ipairs(cfg.units) do number[name] = i end
local teams, nodes, soldiers, startFrame, seconds, winner, difficulty
local training
local function log(...)
    if test then Spring.Echo("[Caldera Command]", ...) end
end

local function distance(x,z,p)
    return math.sqrt((x-p[1])^2 + (z-p[2])^2)
end

local function create(name,x,z,team)
    local id = Spring.CreateUnit(name,x,Spring.GetGroundHeight(x,z),z,
                                 team == 0 and "east" or "west",team)
    assert(id, "Unable to deploy " .. name)
    return id
end

-- A held Harrow folds onto its lower frame once its feet have settled.
local function brace(u,active)
    if u.braced==active then return end
    u.braced=active
    Spring.SetUnitRulesParam(u.id,"braced",active and 1 or 0,{public=true})
end

local function setOrder(u,mode,manual)
    if u.name=="harrow" and mode~=doctrine.stop then
        u.stationary=nil
        brace(u,false)
    end
    tactics.clear(u)
    formations.release(u)
    u.rally,u.advance=nil,nil
    u.mode, u.manual, u.destination, u.repair = mode, manual, nil, false
    Spring.SetUnitRulesParam(u.id,"order",mode)
    Spring.SetUnitRulesParam(u.id,"repairing",0)
end

local function recruit(t,name,x,z)
    local id = create(name,x,z,t.team)
    local u = {id=id, team=t.team, name=name, slot=t.serial}
    t.serial = t.serial + 1
    t.army[#t.army+1], soldiers[id] = u, u
    setOrder(u,t.mode)
    -- Fire at will while travelling, without abandoning formation to chase.
    order(id,CMD.MOVE_STATE,{0},0)
    order(id,CMD.FIRE_STATE,{2},0)
    return u
end

local function queued(t)
    local total=#t.queue
    for _,site in pairs(t.sites) do total=total+#site.queue end
    return total
end

local function reportLine(line,prefix)
    publish(prefix.."plan",line.plan)
    publish(prefix.."auto",line.auto and 1 or 0)
    publish(prefix.."queue",#line.queue)
    for i=1,8 do publish(prefix.."q"..i,number[line.queue[i]] or 0) end
    local first=line.queue[1]
    publish(prefix.."progress",first and line.work/cfg.roster[first].seconds or 0)
    publish(prefix.."rx",line.rally and line.rally[1] or 0)
    publish(prefix.."rz",line.rally and line.rally[2] or 0)
end

local function publishSites()
    revision=revision+1
    publish("layoutVersion",revision)
    publish("siteCount",#cfg.pads)
    for i,p in ipairs(cfg.pads) do
        publish("siteX"..i,p.x)
        publish("siteZ"..i,p.z)
        publish("siteKind"..i,p.kind)
    end
end

local function report()
    publish("seconds",seconds)
    local jobs=works.jobs()
    publish("earthCount",#jobs)
    for i,job in ipairs(jobs) do
        for _,key in ipairs({"x","z","ex","ez","kind","remaining"}) do
            publish("earth"..i..key,job[key])
        end
    end
    for side=0,1 do
        local t = teams[side]
        publish("score"..side,t.score)
        publish("cash"..side,t.cash)
        publish("income"..side,t.income)
        publish("count"..side,#t.army)
        publish("queued"..side,queued(t))
        publish("power"..side,t.power)
        publish("demand"..side,t.demand)
        publish("rate"..side,math.floor(100*t.rate+.5))
        publish("kills"..side,t.kills)
        publish("hq"..side,t.hq or -1)
    end
    local t = teams[0]
    local mode = t.army[1] and t.army[1].mode or t.mode
    for _,u in ipairs(t.army) do
        if mode~=u.mode then mode=-1 break end
    end
    publish("doctrine",mode)
    publish("assist",t.assist and 1 or 0)
    publish("survey",t.project or 0)
    publish("priority",t.priority)
    local requests={}
    for k,id in ipairs(t.surveys) do requests[id]=k end
    publish("surveyCount",#t.surveys)
    reportLine(t,"")
    for i,pad in ipairs(cfg.pads) do
        local site=t.sites[i] or teams[1].sites[i]
        publish("pad"..i,site and site.id or -1)
        if frontier and pad.kind=="extractor" then publish("claim"..i,requests[i] or 0) end
        if t.sites[i] and pad.kind=="factory" then reportLine(site,"line"..i.."_") end
    end
end

local function reset()
    volleys.reset()
    training,frontier=false,false
    cfg.limit,cfg.pads=relayLimit,relayPads
    publish("frontier",0)
    publishSites()
    publish("training",0)
    publish("trainingMoved",0)
    publish("trainingQueued",0)
    startFrame, winner, seconds, difficulty = nil, -1, 0, 2
    teams, nodes, soldiers = {}, {}, {}
    for side=0,1 do
        local base = cfg.bases[side]
        local t = {team=side, mode=1, auto=true, serial=0, cash=420, income=7,
                   sites={},surveys={},power=cfg.basePower,demand=0,rate=1,nextBuild=2,
                   score=0, kills=0, army={}, queue={}, work=0, cycle=2, priority=0, plan=1}
        teams[side] = t
        Spring.SetGlobalLos(side,true)
        t.hq = create("citadel",base[1],base[2],side)
        -- Both deployment choices use the same physical inspection pads.
        for _,name in ipairs(cfg.units) do
            local v=cfg.roster[name].view
            recruit(t,name,side==0 and v[1] or Game.mapSizeX-v[1],v[2])
        end
    end
    for i,p in ipairs(cfg.nodes) do
        nodes[i] = {owner=-1, charge=0, pressure={[0]=0,[1]=0}}
        publish("owner"..i,-1)
        publish("capture"..i,0)
        publish("contested"..i,0)
    end
    publish("started",0)
    publish("difficulty",difficulty)
    publish("winner",winner)
    publish("reason",0)
    report()
end

local function deploy(level,formation,mode)
    frontier=mode=="frontier" or formation=="army" or formation=="corps"
    if frontier then
        cfg.limit,cfg.pads=cfg.frontierLimit,F.fields()
        publish("frontier",1)
        publishSites()
        for side=0,1 do
            local t=teams[side]
            t.cash,t.income,t.assist=1150,24,side==1 or test
            t.nextBuild=1
            local size=formation=="army" and 500 or formation=="corps" and 120 or #cfg.units
            F.deploy(t,size,recruit,cfg.pads)
            F.priorities(t,cfg.pads,teams[1-side])
        end
    elseif formation=="legion" then
        -- Add two screen lines plus rear echelons on both sides.
        for side=0,1 do
            local t=teams[side]
            local home,sign=cfg.bases[side],1-2*side
            local function row(name,dx,dz,n,gap)
                for i=0,n-1 do
                    recruit(t,name,home[1]+sign*dx,home[2]+dz+i*(gap or 0))
                end
            end
            row("mite",500,-198,8,44)
            row("wisp",420,-188,4,96)
            row("strider",170,-148,2,270)
            row("kiln",245,-328,1)
            row("needle",185,312,1)
            row("mender",130,-428,1)
            row("bastion",265,272,1)
            row("arc",300,-208,1)
            row("tempest",50,-198,1)
        end
    elseif formation=="patrol" then
        for side=0,1 do
            local t=teams[side]
            for i=#t.army,1,-1 do
                local u=t.army[i]
                if not patrol[u.name] then
                    soldiers[u.id]=nil
                    table.remove(t.army,i)
                    Spring.DestroyUnit(u.id,false,true)
                end
            end
            local home,sign=cfg.bases[side],1-2*side
            recruit(t,"strider",home[1]+sign*250,home[2]+60)
            recruit(t,"wisp",home[1]+sign*350,home[2]+212)
        end
    end
    difficulty = level
    teams[1].plan=({2,1,3})[level]
    startFrame = Spring.GetGameFrame()
    publish("difficulty",difficulty)
    publish("started",1)
    report()
    log("Deployed armies",#teams[0].army,#teams[1].army,"difficulty",level)
end

-- Practice uses the real map, order handling, construction and capture rules.
-- Hold both armies at deployment until the player issues orders. Keep the
-- rival passive even if a trainee explores all the way to the far Citadel.
local function tutorial()
    training=true
    publish("training",1)
    teams[0].cash=1200
    teams[1].income=0
    for side=0,1 do
        local t=teams[side]
        t.mode,t.auto=doctrine.stop,false
        for _,u in ipairs(t.army) do
            setOrder(u,doctrine.stop)
            order(u.id,CMD.STOP,{},0)
            if side==1 then order(u.id,CMD.FIRE_STATE,{0},0) end
        end
    end
    order(teams[1].hq,CMD.FIRE_STATE,{0},0)
    deploy(1,"armada")
end

function gadget:GameStart()
    for _,p in ipairs(cfg.nodes) do
        local id = create("relay",p[1],p[2],Spring.GetGaiaTeamID())
        Spring.SetUnitNeutral(id,true)
        Spring.SetUnitAlwaysVisible(id,true)
        Spring.SetUnitBlocking(id,false,false,false)
    end
    reset()
    if test then deploy(2,Spring.GetModOptions().formation,Spring.GetModOptions().battle) end
end

local function finish(side,reason)
    winner = side
    publish("winner",side)
    publish("reason",reason)
    report()
    log("Winner",side,"reason",reason,"time",seconds,"score",teams[0].score,teams[1].score,
        "kills",teams[0].kills,teams[1].kills)
    if test then Spring.GameOver({side}) return end
    for s=0,1 do
        for _,id in ipairs(Spring.GetTeamUnits(s)) do
            order(id,CMD.STOP,{},0)
            order(id,CMD.FIRE_STATE,{0},0)
        end
    end
end

local seen={}
local function effect(kind)
    if test and not seen[kind] then
        seen[kind]=true
        log("Active",kind)
    end
end

function gadget:UnitPreDamaged(id,def,team,damage,paralyzer,weapon,projectile,attacker,attackerDef)
    if training or not startFrame or winner ~= -1 or team == Spring.GetGaiaTeamID() then return 0,0 end
    if damage<=0 then return damage,1 end
    if test and attackerDef then effect(UnitDefs[attackerDef].name) end
    if soldiers[id] then
        local x,_,z=Spring.GetUnitPosition(id)
        for _,guard in ipairs(Spring.GetUnitsInCylinder(x,z,cfg.shieldRadius,team)) do
            local u=soldiers[guard]
            if guard~=id and u and u.name=="aegis" and not Spring.GetUnitIsStunned(guard) then
                Spring.SetUnitRulesParam(guard,"shieldFlash",Spring.GetGameFrame(),{public=true})
                effect("aegis")
                return damage*.65,1
            end
        end
        -- The Aegis field is stronger and takes precedence. No stacking.
        if soldiers[id].braced then return damage*cfg.braceFactor,1 end
    end
    return damage,1
end

-- light_events watches every projectile and explosion for both gadgets.
function gadget:ProjectileCreated(pid,owner,weapon)
    volleys.created(pid,owner,weapon)
end

function gadget:ProjectileDestroyed(pid)
    volleys.destroyed(pid)
end

function gadget:Explosion(weapon,x,y,z,owner,pid)
    if pid then volleys.destroyed(pid) end
    return false
end

if GG then
    GG.calderaBlockShot=function(id,target)
        return tactics.block(soldiers and soldiers[id],target)
    end
end

function gadget:UnitDestroyed(id,def,team)
    volleys.dead(id)
    if not startFrame or winner ~= -1 or not teams[team] then return end
    local t = teams[team]
    if id == t.hq then t.hq = nil end
    if not soldiers[id] then
        for i,site in pairs(t.sites) do
            if site.id==id then
                for _,name in ipairs(site.queue) do t.cash=t.cash+cfg.cost[name] end
                t.sites[i]=nil
                break
            end
        end
        return
    end
    for i,u in ipairs(t.army) do
        if u.id == id then table.remove(t.army,i) break end
    end
    teams[1-team].kills = teams[1-team].kills+1
    soldiers[id] = nil
end

-- Capture is reversible. Breaking the opponent's link first neutralizes it.
-- Reinforcing helps up to three units, but a contested relay is locked.
local function relays()
    local held = {[0]=0,[1]=0}
    for i,p in ipairs(cfg.nodes) do
        local n = nodes[i]
        local counts = {[0]=0,[1]=0}
        n.pressure = {[0]=0,[1]=0}
        for _,id in ipairs(Spring.GetUnitsInCylinder(p[1],p[2],cfg.radius+240)) do
            local u = soldiers[id]
            if u then
                n.pressure[u.team] = n.pressure[u.team]+1
                local x,_,z = Spring.GetUnitPosition(id)
                if not cfg.roster[u.name].air and not Spring.GetUnitIsStunned(id) and distance(x,z,p)<=cfg.radius then
                    counts[u.team]=counts[u.team]+1
                end
            end
        end
        local contested = counts[0]>0 and counts[1]>0
        local old = n.owner
        if frontier then
            -- Lettered fronts indicate the current balance of nearby forces.
            -- They do not pay income, unlock buildings or award victory.
            n.owner=counts[0]>counts[1] and 0 or counts[1]>counts[0] and 1 or -1
        elseif not contested then
            local delta = math.max(-3,math.min(3,counts[0]-counts[1]))
            n.charge = math.min(100,math.max(-100,n.charge + 10*delta))
            if n.charge == 100 then n.owner = 0
            elseif n.charge == -100 then n.owner = 1
            elseif (old==0 and n.charge<=0) or (old==1 and n.charge>=0) then n.owner = -1 end
        end
        if n.owner ~= old then log("Relay",i,"owner",n.owner,"time",seconds) end
        if n.owner >= 0 then held[n.owner] = held[n.owner]+1 end
        publish("owner"..i,n.owner)
        publish("capture"..i,n.charge)
        publish("contested"..i,contested and 1 or 0)
    end
    return held
end

local function build(t,i)
    local pad=cfg.pads[i]
    if not pad or teams[0].sites[i] or teams[1].sites[i] then return false end
    if frontier then
        local ok,reason=F.check(t.team,pad.kind,pad.x,pad.z,cfg.pads)
        if not ok then return false,reason end
    elseif pad.team~=t.team and not (pad.node and nodes[pad.node].owner==t.team) then
        return false
    end
    local spec=cfg.industry[pad.kind]
    if t.cash<spec.cost then return false,"INSUFFICIENT ALLOY" end
    for _,id in ipairs(Spring.GetUnitsInCylinder(pad.x,pad.z,spec.radius+60)) do
        local u=soldiers[id]
        if u and not cfg.roster[u.name].air then
            local x,_,z=Spring.GetUnitPosition(id)
            local r=spec.radius+cfg.roster[u.name].radius
            if (x-pad.x)^2+(z-pad.z)^2<r*r then return false end
        end
    end
    local id=create(pad.kind,pad.x,pad.z,t.team)
    t.cash=t.cash-spec.cost
    t.sites[i]={id=id,index=i,kind=pad.kind,build=0,work=0,queue={},plan=t.plan,auto=not training,cycle=2}
    Spring.SetUnitHealth(id,spec.hp*.2)
    Spring.SetUnitRulesParam(id,"built",0,{public=true})
    if frontier then F.survey(t,i,true) end
    log("Started",pad.kind,"team",t.team,"site",i)
    return true
end

local function place(t,kind,x,z)
    if not frontier or (kind~="factory" and kind~="generator") or not x or not z then return false end
    local i=F.slot(cfg.pads,function(index) return teams[0].sites[index] or teams[1].sites[index] end)
    if not i then return false,"STRUCTURE LIMIT" end
    x,z=F.snap(kind,x,z)
    local previous=cfg.pads[i]
    cfg.pads[i]={kind=kind,x=x,z=z,team=t.team}
    local ok,reason=build(t,i)
    if not ok then cfg.pads[i]=previous return false,reason end
    publishSites()
    return i
end

-- Both generation and consumption start when construction finishes. A shortfall
-- divides available energy proportionally. The Citadel always has local power.
local function grid(t)
    local power,demand,yield=cfg.basePower,0,0
    for i,pad in ipairs(cfg.pads) do
        local site=t.sites[i]
        if site then
            local spec=cfg.industry[site.kind]
            if site.build<spec.seconds then
                site.build=site.build+.5
                local hp=Spring.GetUnitHealth(site.id)
                Spring.SetUnitHealth(site.id,math.min(spec.hp,hp+spec.hp*.4/spec.seconds))
                Spring.SetUnitRulesParam(site.id,"built",site.build/spec.seconds,{public=true})
                if site.build==spec.seconds then log("Built",pad.kind,"team",t.team,"site",i) end
            end
            if site.build==spec.seconds and not Spring.GetUnitIsStunned(site.id) then
                if spec.power<0 then power=power-spec.power else demand=demand+spec.power end
                yield=yield+(spec.yield or 0)*(frontier and 2 or 1)
            end
        end
    end
    t.power,t.demand,t.rate=power,demand,math.min(1,power/math.max(1,demand))
    return math.floor(yield*t.rate)
end

-- Count committed capacity as well as completed structures to avoid overbuilding.
local function manage(t)
    if seconds<t.nextBuild then return end
    t.nextBuild=seconds+3
    if t.project then
        for k=#t.surveys,1,-1 do
            local i=t.surveys[k]
            if teams[1-t.team].sites[i] then F.survey(t,i,true) end
        end
        for _,i in ipairs(t.surveys) do
            if build(t,i) then return end
        end
        if t.lastProject~=t.project then t.lastProject,t.since=t.project,seconds end
        if #t.surveys>1 and seconds-t.since>=75 then
            t.surveys[#t.surveys+1]=t.project
            table.remove(t.surveys,1)
            t.project=t.surveys[1]
        end
    end
    if not t.assist then return end
    local mines,plants,spare=0,0,cfg.basePower
    local outpost,depth=nil,-1
    for i,p in ipairs(cfg.pads) do
        local site=t.sites[i]
        if site then
            spare=spare-cfg.industry[site.kind].power
            if site.kind=="factory" then plants=plants+1 end
            if site.kind=="extractor" then
                mines=mines+1
                local d=math.abs(p.x-cfg.bases[t.team][1])
                if d>depth and site.build>=cfg.industry.extractor.seconds then outpost,depth=p,d end
            end
        end
    end
    local want=plants<math.min(12,math.ceil(mines/2)) and "factory" or "extractor"
    if spare<cfg.industry[want].power then want="generator" end
    if t.cash<cfg.industry[want].cost then return end
    if want=="extractor" then
        for _,candidate in ipairs(t.expansion) do
            if build(t,candidate.index) then return end
        end
        if spare<3 or plants>=12 or t.cash<430 then return end
        want="factory"
    end
    local x,z=F.findSite(t,want,cfg.pads,want=="factory" and plants>0 and outpost)
    if x then place(t,want,x,z) end
end

local function expand(t)
    if seconds<t.nextBuild then return end
    local mines,factories,spare=0,0,cfg.basePower
    for _,site in pairs(t.sites) do
        if site.kind=="factory" then factories=factories+1 end
        if site.kind=="extractor" then mines=mines+1 end
        spare=spare-cfg.industry[site.kind].power
    end
    local want=mines<2 and "extractor" or factories<1 and "factory" or
        mines<4 and "extractor" or factories<2 and "factory" or "extractor"
    if spare<cfg.industry[want].power then want="generator" end
    if t.cash<cfg.industry[want].cost then return end
    for i,pad in ipairs(cfg.pads) do
        if pad.kind==want and build(t,i) then
            t.nextBuild=seconds+(t.team==1 and 14-3*difficulty or 8)
            return
        end
    end
end

local function enqueue(t,line,name,reserve)
    local cost=cfg.cost[name]
    if not cost or t.cash<cost+reserve or #line.queue>=8 or #t.army+queued(t)>=cfg.limit then return false end
    t.cash=t.cash-cost
    line.queue[#line.queue+1]=name
    return true
end

local function ground(x,z)
    x = math.max(32,math.min(Game.mapSizeX-32,x))
    z = math.max(32,math.min(Game.mapSizeZ-32,z))
    return {x,Spring.GetGroundHeight(x,z),z}
end

local function produce(t,line,rate)
    local cycle=plans[line.plan]
    local reserve=(t.team==1 or test) and 210 or 90
    if line.auto and not line.queue[1] and enqueue(t,line,cycle[line.cycle],reserve) then
        line.cycle=line.cycle==#cycle and 2 or line.cycle+1
    end
    local name=line.queue[1]
    if not name then return end
    local duration=cfg.roster[name].seconds
    line.work=math.min(duration,line.work+.5*rate*(frontier and 2 or 1))
    if line.work<duration then return end
    -- An obstructed exit holds the paid unit at 100% until space is available.
    local pad=cfg.pads[line.index]
    local hx,hz=cfg.bases[t.team][1],cfg.bases[t.team][2]
    if pad then hx,hz=pad.x,pad.z end
    local span=pad and 158 or 215
    for i=0,15 do
        local a=pad and i*math.pi/8 or ((t.serial*5+i)%16-7.5)*.25
        local x,z=hx+(1-2*t.team)*span*math.cos(a),hz+span*math.sin(a)
        local clear=true
        for _,id in ipairs(Spring.GetUnitsInCylinder(x,z,170)) do
            local other=soldiers[id]
            local ox,_,oz=Spring.GetUnitPosition(id)
            local r=cfg.roster[name].radius+(other and cfg.roster[other.name].radius or 95)
            if (ox-x)^2+(oz-z)^2<(r+4)^2 then clear=false break end
        end
        if clear and frontier and not cfg.roster[name].air and Spring.TestMoveOrder then
            clear=Spring.TestMoveOrder(F.def(name),x,Spring.GetGroundHeight(x,z),z,0,0,0,true,true,false)
        end
        if clear and x>48 and x<Game.mapSizeX-48 and z>48 and z<Game.mapSizeZ-48 then
            local u=recruit(t,name,x,z)
            if line.rally then
                u.rally=line.rally
                nav.move(u,CMD.MOVE,ground(unpack(u.rally)))
            end
            table.remove(line.queue,1)
            line.work=0
            log("Produced",name,"team",t.team,"time",seconds,"line",line.index or 0)
            return
        end
    end
end

local function industry(t)
    produce(t,t,1)
    for i in ipairs(cfg.pads) do
        local site=t.sites[i]
        if site and site.build==cfg.industry[site.kind].seconds then
            local active=not Spring.GetUnitIsStunned(site.id)
            if active and site.kind=="factory" then
                produce(t,site,t.rate)
                active=site.queue[1]~=nil
            end
            Spring.SetUnitRulesParam(site.id,"working",active and 1 or 0)
        end
    end
end

-- Allocate nearest viable sectors with a penalty for saturating one front.
-- Keep units already fighting on their assigned flank until it changes hands.
-- Measure strategic distances in 8x8-map equivalents. This keeps the
-- priority and saturation bonuses proportional to travel between relays.
local strategicScale=4096/Game.mapSizeX
local function sector(t,u,x,z,load)
    local best, index = math.huge, 0
    for i,n in ipairs(nodes) do
        local owned = n.owner==t.team
        if owned or u.mode==doctrine.capture then
            local threat = n.pressure[1-t.team]
            local garrison = u.mode==doctrine.defend and 3 or 1
            local excess = math.max(0,load[i]+1-threat-garrison)
            local weight = distance(x,z,cfg.nodes[i])*strategicScale + load[i]*125
            if owned then
                weight = weight + excess*1750 - math.min(threat,3)*240
            else
                weight = weight + load[i]*215 - 420
            end
            -- Concentrate reinforcements on a pinned sector until we hold
            -- enough nearby strength, then release excess to the other fronts.
            if t.priority==i and load[i]<math.min(8,threat+3) then
                weight = weight-2400-excess*1350
            end
            if u.destination==i then weight = weight - 300 end
            if weight<best then best,index = weight,i end
        end
    end
    load[index] = load[index]+1
    return index
end

local function move(u,destination,p,x,z,retreat)
    if u.destination==destination and
            (distance(x,z,p)<165 or Spring.GetUnitCommandCount(u.id)>0) then return end
    local a = u.slot*2.4
    local radius = (retreat or destination==0) and 200 or 56+(u.slot%3)*25
    if frontier and destination>5 then radius=145+(u.slot%6)*37 end
    local target = ground(p[1]+math.cos(a)*radius,p[2]+math.sin(a)*radius)
    nav.move(u,retreat and CMD.MOVE or CMD.FIGHT,target)
    u.destination = destination
end

local function manualOrder(u)
    local m = u.manual
    if m and m.cmd==CMD.ATTACK and Spring.GetUnitIsDead(m.params[1])~=false then
        u.manual = nil
        return
    end
    if m and m.cmd==CMD.MOVE then
        nav.move(u,m.cmd,m.params)
    elseif m then
        order(u.id,m.cmd,m.params,0)
        u.destination=-2
    end
end

-- A repair pulse costs no commands. Even a manually parked drone works,
-- and a second drone considers the HP restored by the first one.
local function repair(u,x,z)
    local target,score
    if not Spring.GetUnitIsStunned(u.id) then
        for _,id in ipairs(Spring.GetUnitsInCylinder(x,z,cfg.repairRadius,u.team)) do
            if id~=u.id and soldiers[id] then
                local hp,max=Spring.GetUnitHealth(id)
                if hp and hp>0 and hp<max and (not score or hp/max<score) then
                    target,score=id,hp/max
                end
            end
        end
    end
    if target then
        local hp,max=Spring.GetUnitHealth(target)
        Spring.SetUnitHealth(target,math.min(max,hp+32.5))
        effect("mender")
    end
    if u.patient~=target then
        u.patient=target
        Spring.SetUnitRulesParam(u.id,"patient",target or -1,{public=true})
    end
end

-- Escort a valuable nearby ground unit. A preference for the current lead
-- avoids a formation oscillating when two squads pass one another.
local function escort(t,u,x,z)
    local target,best
    local nearby=t.army
    if #t.army>64 then
        nearby={}
        for _,id in ipairs(Spring.GetUnitsInCylinder(x,z,670,t.team)) do
            if soldiers[id] then nearby[#nearby+1]=soldiers[id] end
        end
        if #nearby<2 then nearby=t.army end
    end
    for _,v in ipairs(nearby) do
        if not support[v.name] and not cfg.roster[v.name].air and not v.repair and v.mode~=doctrine.retreat then
            local a,_,b=Spring.GetUnitPosition(v.id)
            local score=math.sqrt((x-a)^2+(z-b)^2)-math.min(390,cfg.cost[v.name]*1.35)
            if v.id==u.destination then score=score-145 end
            if u.name=="mender" then
                local hp,max=Spring.GetUnitHealth(v.id)
                score=score-(1-hp/max)*390
            end
            if not best or score<best then best,target=score,v.id end
        end
    end
    if not target then return false end
    if u.destination~=target or Spring.GetUnitCommandCount(u.id)==0 then
        order(u.id,CMD.GUARD,{target},0)
        u.destination=target
    end
    return true
end

-- A nearby platoon starts a Strike together. The march ends on contact,
-- leaving individual attack ranges and any last corner to the firing planner.
local function strike(units,base)
    local group,sx,sz={},0,0
    for _,u in ipairs(units) do
        if not u.repair and not u.rally and not support[u.name] and not cfg.roster[u.name].air then
            local x,_,z=Spring.GetUnitPosition(u.id)
            if distance(x,z,base)>1150 and #Spring.GetUnitsInCylinder(x,z,550,1-u.team)==0 then
                group[#group+1]=u
                sx,sz=sx+x,sz+z
            end
        end
    end
    if #group<2 then return end
    local dx,dz=sx/#group-base[1],sz/#group-base[2]
    local length=math.sqrt(dx*dx+dz*dz)
    if length<900 then return end
    local slots=formations.assign(group,base[1]+dx*800/length,base[2]+dz*800/length)
    for i,u in ipairs(group) do
        u.advance=ground(slots[i][1],slots[i][2])
        nav.move(u,CMD.MOVE,u.advance)
    end
    formations.pace(group,slots)
end

-- Secure assigns detachments to a small set of mines. A player survey
-- overrides their choice until a construction crew reaches the deposit.
local function frontierOrder(t,u,x,z)
    local i
    if u.mode==doctrine.defend then
        if u.slot%4~=0 and #t.outposts>0 then
            i=t.outposts[1+u.slot%#t.outposts]
        end
        if not i then return false end
    elseif t.project and t.crew[u.id] then
        i=t.project
    elseif t.priority>0 and u.slot%3==0 then
        return false
    else
        local count=math.min(#t.expansion,math.max(3,math.min(16,math.floor(#t.army/8))))
        if count==0 then return false end
        i=t.expansion[1+u.slot%count].index
    end
    local p=cfg.pads[i]
    move(u,5+i,{p.x,p.z},x,z,false)
    return true
end

local function guide(t)
    local frame=Spring.GetGameFrame()
    local load = {[0]=0}
    for i in ipairs(nodes) do load[i]=0 end
    local home,enemy = cfg.bases[t.team],teams[1-t.team]
    local threatened = #Spring.GetUnitsInCylinder(home[1],home[2],580,enemy.team)
    if frontier then
        t.outposts={}
        for i,p in ipairs(cfg.pads) do
            if t.sites[i] and p.kind~="generator" then t.outposts[#t.outposts+1]=i end
        end
        if t.project then
            t.crew={}
            local orderByDistance={}
            local p=cfg.pads[t.project]
            for _,v in ipairs(t.army) do
                if v.mode==doctrine.capture and not v.repair and not cfg.roster[v.name].air and not support[v.name] then
                    local a,_,b=Spring.GetUnitPosition(v.id)
                    orderByDistance[#orderByDistance+1]={id=v.id,d=(p.x-a)^2+(p.z-b)^2}
                end
            end
            table.sort(orderByDistance,function(a,b) return a.d<b.d or a.d==b.d and a.id<b.id end)
            for j=1,math.min(5,#orderByDistance) do t.crew[orderByDistance[j].id]=true end
        end
    end
    for _,u in ipairs(t.army) do
        local id = u.id
        local x,_,z = Spring.GetUnitPosition(id)
        local hp,max = Spring.GetUnitHealth(id)
        if u.name=="mender" then repair(u,x,z) end
        local near = distance(x,z,home)<360
        if near and hp<max then
            hp = math.min(max,hp+max*0.045)
            Spring.SetUnitHealth(id,hp)
        end
        if not u.repair and hp<max*0.28 and u.mode~=doctrine.retreat then
            formations.release(u)
            tactics.clear(u)
            u.advance=nil
            u.repair = true
            Spring.SetUnitRulesParam(id,"repairing",1)
        elseif u.repair and hp>=max*0.95 then
            tactics.clear(u)
            u.repair, u.destination = false,nil
            Spring.SetUnitRulesParam(id,"repairing",0)
            manualOrder(u)
        end

        if u.name=="harrow" then
            local idle=u.mode==doctrine.stop and not u.repair and not u.rally and not Spring.GetUnitIsStunned(id)
            if idle then
                local vx,_,vz=Spring.GetUnitVelocity(id)
                idle=vx*vx+vz*vz<.001
            end
            u.stationary=idle and (u.stationary or frame) or nil
            brace(u,idle and frame-u.stationary>=60)
        end
        formations.tick(u,x,z,frame)
        if u.rally and (u.repair or distance(x,z,u.rally)<68 or Spring.GetUnitCommandCount(id)==0) then
            u.rally=nil
        end
        if u.advance and ((x-u.advance[1])^2+(z-u.advance[3])^2<105^2
            or Spring.GetUnitCommandCount(id)==0 or #Spring.GetUnitsInCylinder(x,z,550,enemy.team)>0) then
            formations.release(u)
            u.advance,u.route=nil,nil
        end
        local focus=u.manual and u.manual.cmd==CMD.ATTACK and u.manual.params[1]
            or u.mode==doctrine.assault and enemy.hq
        if u.rally or u.advance then
            nav.check(u,x,z,frame)
        elseif u.repair or u.mode==doctrine.retreat then
            nav.check(u,x,z,frame)
            move(u,-1,home,x,z,true)
        elseif support[u.name] and u.mode>=doctrine.capture and u.mode<=doctrine.assault then
            if not escort(t,u,x,z) then move(u,-1,home,x,z,true) end
        elseif support[u.name] then
            nav.check(u,x,z,frame)
        elseif tactics.update(u,x,z,frame,focus) then
            -- Keep an active firing approach or evasive move intact.
        elseif u.mode==doctrine.assault then
            if u.destination~=-2 or Spring.GetUnitCommandCount(id)==0 then
                order(id,CMD.ATTACK,{enemy.hq},0)
                u.destination = -2
            end
        elseif u.mode==doctrine.capture or u.mode==doctrine.defend then
            local i = 0
            if frontier and threatened==0 and frontierOrder(t,u,x,z) then
                i=nil
            elseif load[0]<threatened*2 or (u.mode==doctrine.defend and u.slot%4==0) then
                load[0] = load[0]+1
            else
                i = sector(t,u,x,z,load)
            end
            if i then move(u,i,cfg.nodes[i] or home,x,z,false) end
        end
    end
end

-- The rival has the same production and capture rules. On higher levels
-- it mobilizes sooner and will exploit a lead with a citadel strike.
local function opponent()
    local t = teams[1]
    local delay = ({30,10,0})[difficulty]
    if seconds<delay then return false end
    -- Keep a push committed through small losses instead of switching modes
    -- every time the two production lines complete a unit.
    local requiredLead = t.mode==doctrine.assault and 1 or 5
    local canPush = seconds>=({360,200,105})[difficulty] and #t.army>=#teams[0].army+requiredLead
    if frontier and seconds>=({370,230,140})[difficulty] then canPush=true end
    local mode = canPush and doctrine.assault or doctrine.capture
    if mode~=t.mode then
        t.mode = mode
        for _,u in ipairs(t.army) do
            if not u.repair then
                setOrder(u,mode)
            else
                u.mode = mode
                Spring.SetUnitRulesParam(u.id,"order",mode)
            end
        end
        if mode==doctrine.assault then strike(t.army,cfg.bases[0]) end
    end
    return true
end

function gadget:GameFrame(frame)
    if frame%15==0 then volleys.tick(frame) end
    if not startFrame or winner~=-1 then return end
    for s=0,1 do if not teams[s].hq then finish(1-s,2) return end end
    local elapsed = frame-startFrame
    if elapsed<=0 or elapsed%15~=0 then return end
    works.tick()
    -- Construction, income and capture keep running on the simulation clock.
    -- The match clock, score and opposing economy stay frozen during practice.
    if not training then seconds = math.floor(elapsed/30) end
    local held = relays()
    for s=0,training and 0 or 1 do
        local t = teams[s]
        t.income = (frontier and 24 or 7+2*held[s])+grid(t)+(s==1 and 2*(difficulty-2) or 0)
        if elapsed%30==0 then
            t.cash = t.cash+t.income
            if not training and not frontier then
                t.score = math.min(cfg.goal,t.score+math.max(0,held[s]-2))
                if t.score>=cfg.goal then finish(s,1) return end
            end
        end
        if frontier then
            if elapsed%150==15 then F.priorities(t,cfg.pads,teams[1-s]) end
            manage(t)
        elseif s==1 or test then expand(t) end
        industry(t)
    end
    guide(teams[0])
    if not training and opponent() then guide(teams[1]) end
    report()
end

local function selection(args,first)
    local selected,seen = {},{}
    if not args[first] then return teams[0].army,true end
    for i=first,#args do
        local u = soldiers[tonumber(args[i])]
        if u and u.team==0 and not seen[u] then
            selected[#selected+1] = u
            seen[u] = true
        end
    end
    return selected,false
end

local function direct(u,cmd,params)
    setOrder(u,0,{cmd=cmd,params=params})
    manualOrder(u)
end

local function formation(args,line)
    local ax,az = tonumber(args[2]),tonumber(args[3])
    if not ax or not az then return end
    local units = selection(args,line and 6 or 4)
    local bx,bz
    if line then
        bx,bz = tonumber(args[4]),tonumber(args[5])
        if not bx or not bz then return end
    end
    local slots=formations.assign(units,ax,az,bx,bz)
    local relayMove = training and not line and distance(ax,az,cfg.nodes[1])<=160
    for i,u in ipairs(units) do
        direct(u,CMD.MOVE,ground(slots[i][1],slots[i][2]))
        if relayMove and not cfg.roster[u.name].air then
            publish("trainingMoved",1)
            relayMove=false
        end
    end
    formations.pace(units,slots)
end

function gadget:RecvLuaMsg(msg,player)
    local _,active,spectator,team = Spring.GetPlayerInfo(player)
    if not active or spectator or team~=0 or not teams or #msg>8192 then return end
    local args = {}
    for word in msg:gmatch("%S+") do args[#args+1] = word end
    local cmd, arg = args[1], args[2]
    if cmd=="tutorial" and not startFrame then
        tutorial()
    elseif cmd=="start" and not startFrame then
        deploy(arg=="1" and 1 or arg=="3" and 3 or 2,args[3],args[4])
    elseif cmd=="restart" then
        startFrame = nil
        for s=0,1 do
            for _,id in ipairs(Spring.GetTeamUnits(s)) do Spring.DestroyUnit(id,false,true) end
        end
        works.reset()
        -- Clear both manual earthworks and impact craters between skirmishes.
        Spring.RevertHeightMap(0,0,Game.mapSizeX,Game.mapSizeZ,1)
        reset()
    elseif cmd=="exit" and winner~=-1 then
        Spring.GameOver({winner})
    elseif not startFrame or winner~=-1 then
        return
    elseif cmd=="resign" then
        finish(1,3)
    elseif cmd=="priority" then
        local t,i=teams[0],tonumber(arg)
        if nodes[i] then t.priority=t.priority==i and 0 or i end
    elseif cmd=="terrain" then
        local ok,msg=works.start(teams[0],arg,tonumber(args[3]),tonumber(args[4]),tonumber(args[5]),tonumber(args[6]))
        earthSerial=earthSerial+1
        publish("earthResult",ok and arg:upper().."    /    WORK STARTED" or msg)
        publish("earthSerial",earthSerial)
    elseif cmd=="survey" and frontier then
        local t=teams[0]
        if arg=="clear" then
            t.surveys,t.project={},nil
        else
            for j=2,#args do
                local i=tonumber(args[j])
                local pad=cfg.pads[i]
                if pad and pad.kind=="extractor" and not t.sites[i] and not teams[1].sites[i] then
                    F.survey(t,i)
                end
            end
            t.nextBuild=seconds
        end
    elseif cmd=="assist" and frontier then
        teams[0].assist=not teams[0].assist
    elseif cmd=="build" or cmd=="place" then
        local t,i=teams[0],tonumber(arg)
        local reason
        if cmd=="place" then
            i,reason=place(t,arg,tonumber(args[3]),tonumber(args[4]))
        elseif not frontier or (cfg.pads[i] and cfg.pads[i].kind=="extractor") then
            if frontier and F.survey(t,i,true) then
                i,reason=nil,"SURVEY CANCELLED"
            else
                local success,msg=build(t,i)
                if not success then
                    if frontier and not t.sites[i] and not teams[1].sites[i] then
                        F.survey(t,i)
                        t.nextBuild=seconds
                        msg="SURVEY ORDERED    /    SECURE UNITS WILL BUILD"
                    end
                    i,reason=nil,msg
                end
            end
        else i=nil end
        publish("buildFeedback",reason or "")
        publish("buildSite",i or 0)
        publish("buildResult",(Spring.GetGameRulesParam("buildResult") or 0)+1)
    elseif cmd=="production" then
        local t,index=teams[0],tonumber(arg)
        local line=index==0 and t or t.sites[index]
        if not line or (line~=t and (line.kind~="factory" or line.build<cfg.industry.factory.seconds)) then return end
        local action,value=args[3],args[4]
        if action=="plan" then
            line.plan,line.cycle,line.auto=line.plan%#plans+1,2,true
            if value=="all" then
                t.plan,t.cycle,t.auto=line.plan,2,true
                for _,factory in pairs(t.sites) do
                    if factory.kind=="factory" then
                        factory.plan,factory.cycle,factory.auto=line.plan,2,true
                    end
                end
            end
        elseif action=="auto" then
            line.auto=not line.auto
        elseif action=="train" then
            if enqueue(t,line,value,0) and training and line~=t then
                publish("trainingQueued",1)
            end
        elseif action=="cancel" then
            local i=tonumber(value)
            if i and line.queue[i] then
                if i==1 then line.work=0 end
                t.cash=t.cash+cfg.cost[table.remove(line.queue,i)]
            end
        elseif action=="rally" then
            local x,z=tonumber(value),tonumber(args[5])
            if x and z and x>=0 and x<=Game.mapSizeX and z>=0 and z<=Game.mapSizeZ then line.rally={x,z} end
        elseif action=="clear" then
            line.rally=nil
        end
    elseif doctrine[cmd] then
        local units,all = selection(args,2)
        if all then teams[0].mode = doctrine[cmd] end
        for _,u in ipairs(units) do
            setOrder(u,doctrine[cmd])
            order(u.id,CMD.STOP,{},0)
        end
        if cmd=="assault" then strike(units,cfg.bases[1]) end
    elseif cmd=="move" or cmd=="line" then
        formation(args,cmd=="line")
    elseif cmd=="attack" then
        local target = tonumber(arg)
        if target and Spring.GetUnitTeam(target)==1 then
            for _,u in ipairs(selection(args,3)) do
                if support[u.name] then
                    setOrder(u,doctrine.assault)
                elseif not Spring.GetUnitWeaponTestTarget or Spring.GetUnitWeaponTestTarget(u.id,1,target) then
                    -- Ground-only members of a mixed squad keep their orders
                    -- when the player focuses an aircraft.
                    direct(u,CMD.ATTACK,{target})
                end
            end
        end
    else
        return
    end
    report()
    return true
end
