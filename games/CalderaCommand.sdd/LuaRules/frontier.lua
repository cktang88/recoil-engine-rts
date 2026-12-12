-- The simulation and placement preview use the same terrain and spacing rules.
-- Only the synced gadget may create structures, spend resources or assign crews.
local F={reach=720,limit=192}
local S=Spring
local cfg=VFS.Include("config.lua")
local industry=cfg.industry
local function inside(x,z,margin)
    return x>=margin and z>=margin and x<Game.mapSizeX-margin and z<Game.mapSizeZ-margin
end

function F.snap(kind,x,z)
    local size=industry[kind].size
    local offset=size%2*8
    return math.floor((x-offset+8)/16)*16+offset,math.floor((z-offset+8)/16)*16+offset
end

local function flat(x,z,r)
    if not inside(x,z,r+40) then return false end
    local y=S.GetGroundHeight(x,z)
    if y<1 then return false end
    for a=-1,1 do
        for b=-1,1 do
            local h=S.GetGroundHeight(x+a*r,z+b*r)
            if h<1 or math.abs(h-y)>15 then return false end
        end
    end
    return true
end

-- Allocate ore fields in mirrored pairs. If either flank is steep, move the
-- pair together. The home deposits leave the starting deployment unobstructed.
function F.fields()
    local pads={}
    local base=cfg.bases[0]
    local function add(x,z)
        local mirror=Game.mapSizeX-x
        if x>mirror-120 or not flat(x,z,50) or not flat(mirror,z,50) then return end
        if (x-base[1])^2+(z-base[2])^2<350^2 then return end
        for _,p in ipairs(pads) do
            if (x-p.x)^2+(z-p.z)^2<370^2 then return end
        end
        for _,p in ipairs(cfg.nodes) do
            if (x-p[1])^2+(z-p[2])^2<180^2 then return end
        end
        for _,a in ipairs({x,mirror}) do
            pads[#pads+1]={kind="extractor",x=a,z=z}
        end
        return true
    end
    for _,offset in ipairs({{-400,-340},{-400,340},{150,550},{150,-560}}) do
        add(F.snap("extractor",base[1]+offset[1],base[2]+offset[2]))
    end
    local cols=Game.mapSizeX>8000 and 5 or 3
    local rows=cols*2+1
    for i=1,cols do
        for j=1,rows do
            local x=(i-.5)*Game.mapSizeX/(2*cols)
            local z=(j-.5)*Game.mapSizeZ/rows
            for k=0,16 do
                local radius=k==0 and 0 or k<=8 and 145 or 315
                local a=k*math.pi/4+(i*3+j)*.63
                if add(F.snap("extractor",x+math.cos(a)*radius,z+math.sin(a)*radius)) then break end
            end
        end
    end
    return pads
end

function F.check(team,kind,x,z,pads)
    local spec=industry[kind]
    if not spec or not x or not z or not inside(x,z,1) then return false,"OUTSIDE MAP" end
    x,z=F.snap(kind,x,z)
    if not flat(x,z,spec.radius) then return false,"NEEDS LEVEL GROUND" end
    if kind~="extractor" then
        for _,p in ipairs(pads) do
            if p.kind=="extractor" and (x-p.x)^2+(z-p.z)^2<(spec.radius+68)^2 then
                return false,"KEEP DEPOSIT CLEAR"
            end
        end
    end
    local supplied=false
    for _,id in ipairs(S.GetUnitsInCylinder(x,z,F.reach)) do
        local def=UnitDefs[S.GetUnitDefID(id)]
        if def and not def.canFly and not (cfg.roster[def.name] and cfg.roster[def.name].air) then
            local ally=S.GetUnitTeam(id)==team
            local a,_,b=S.GetUnitPosition(id)
            local d=(x-a)^2+(z-b)^2
            local object=industry[def.name] or cfg.roster[def.name]
            if d<(spec.radius+(object and object.radius or 105)+10)^2 then
                return false,"SITE OCCUPIED"
            end
            if ally and not S.GetUnitIsStunned(id) and
                (not industry[def.name] or S.GetUnitRulesParam(id,"built")==1) then supplied=true end
            if not ally and cfg.roster[def.name] and d<260^2 then return false,"HOSTILES AT SITE" end
        end
    end
    if not supplied then return false,"MOVE GROUND FORCES WITHIN "..F.reach end
    return true
end

-- Reuse a vacated dynamic slot. Permanent ore indices never change, allowing
-- a destroyed mine to be rebuilt by either player.
function F.slot(pads,occupied)
    for i,p in ipairs(pads) do
        if p.kind~="extractor" and not occupied(i) then return i end
    end
    if #pads<F.limit then return #pads+1 end
end

function F.findSite(t,kind,pads,origin)
    local home=cfg.bases[t.team]
    local x,z=origin and origin.x or home[1],origin and origin.z or home[2]
    for i=1,42 do
        local a=(i+t.serial)*2.39996
        local r=170+math.floor((i-1)/7)*90
        local px,pz=F.snap(kind,x+math.cos(a)*r,z+math.sin(a)*r)
        if F.check(t.team,kind,px,pz,pads) then return px,pz end
    end
end

-- Match independent squads to deposits. Keep existing escorts and explicit
-- orders intact. Scoring here runs every few seconds, never per render frame.
function F.priorities(t,pads,enemy)
    local targets={}
    local home=cfg.bases[t.team]
    for i,p in ipairs(pads) do
        if p.kind=="extractor" then
            local d=math.sqrt((home[1]-p.x)^2+(home[2]-p.z)^2)
            local score=d+(t.sites[i] and Game.mapSizeX or 0)-(enemy.sites[i] and 1200 or 0)
            if t.priority>0 then
                local q=cfg.nodes[t.priority]
                score=score*.2+math.sqrt((q[1]-p.x)^2+(q[2]-p.z)^2)
            end
            targets[#targets+1]={index=i,score=score}
        end
    end
    table.sort(targets,function(a,b) return a.score<b.score or (a.score==b.score and a.index<b.index) end)
    t.expansion=targets
end

-- Spawn a spread-out force in waves of increasing distance from home.
-- Both sides get the same roster even when their terrain differs.
local defs={}
function F.def(name)
    if not defs[name] then
        for id,def in pairs(UnitDefs) do defs[def.name]=id end
    end
    return defs[name]
end

function F.deploy(t,count,recruit,pads)
    local roster={"strider","wisp","bastion","mite","needle","strider","kiln","lance",
        "mite","mender","wisp","aegis","tempest","bastion","arc","strider","titan",
        "pike","jackal","lynx","locust","anvil","harrow","breaker","warden","skate","osprey"}
    local hx,hz=unpack(cfg.bases[t.team])
    local facing=1-2*t.team
    local function place(dx,dz)
        local x,z=hx+dx*facing,hz+dz
        if not flat(x,z,38) then return end
        local name=roster[t.serial%#roster+1]
        local r=cfg.roster[name].radius
        if S.TestMoveOrder and not cfg.roster[name].air and
            not S.TestMoveOrder(F.def(name),x,S.GetGroundHeight(x,z),z,0,0,0,true,true,false) then return end
        for _,p in ipairs(pads) do
            if (x-p.x)^2+(z-p.z)^2<(r+95)^2 then return end
        end
        for _,id in ipairs(S.GetUnitsInCylinder(x,z,r+80)) do
            local a,_,b=S.GetUnitPosition(id)
            local other=cfg.roster[UnitDefs[S.GetUnitDefID(id)].name]
            if (x-a)^2+(z-b)^2<(r+(other and other.radius or 105)+7)^2 then return end
        end
        recruit(t,name,x,z)
    end
    for band=4,24 do
        for j=-band,band do
            for _,d in ipairs({{band,j},{j,-band},{j,band},{-band,j}}) do
                if #t.army>=count then return end
                if d[1]*92<=math.abs(Game.mapSizeX/2-hx)-400 then place(d[1]*92,d[2]*92) end
            end
        end
    end
end
-- Claim requests never prepay or displace a player order. Keep one active
-- destination for the survey escort while nearby deposits can build in parallel.
function F.survey(t,i,remove)
    for k,id in ipairs(t.surveys) do
        if id==i then
            if not remove then return false end
            table.remove(t.surveys,k)
            t.project=t.surveys[1]
            return true
        end
    end
    if remove then return false end
    t.surveys[#t.surveys+1]=i
    t.project=t.surveys[1]
    return true
end
return F
