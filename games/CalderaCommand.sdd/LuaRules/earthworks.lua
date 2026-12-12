-- Synced terrain jobs. The HUD can include this file to read the same costs
-- and brush dimensions without creating any map changes.
local works={cost=60,radius=128,range=450,seconds=4,height=32,minLength=96,maxLength=512}
local jobs,original={},{}
local spacing=8 -- Recoil heightmap corner grid
local radius=works.radius
local limit=3.75 -- max new rise per axis per square, below KBOT slope limit
local min,max,sqrt=math.min,math.max,math.sqrt
-- Keep roof overhangs and the relay's paved base clear as well as footprints.
local clearance={citadel=112,factory=100,generator=66,extractor=66,relay=40}

function works.jobs() return jobs end

-- Circular brushes are the zero-length case of a ramp footprint.
local function project(job,x,z)
    local dx,dz=job.ex-job.x,job.ez-job.z
    local a,b=x-job.x,z-job.z
    local f=job.length2>0 and max(0,min(1,(a*dx+b*dz)/job.length2)) or 0
    return sqrt((a-f*dx)^2+(b-f*dz)^2),f
end

local function overlaps(a,b)
    -- The minimum separation of disjoint line segments occurs at an endpoint.
    if project(a,b.x,b.z)<2*radius or project(a,b.ex,b.ez)<2*radius or
       project(b,a.x,a.z)<2*radius or project(b,a.ex,a.ez)<2*radius then return true end
    -- Also catch long ramps crossing near the middle of both segments.
    local ax,az=a.ex-a.x,a.ez-a.z
    local bx,bz=b.ex-b.x,b.ez-b.z
    local dx,dz=b.x-a.x,b.z-a.z
    local det=ax*bz-az*bx
    if det==0 then return false end
    local u,v=(dx*bz-dz*bx)/det,(dx*az-dz*ax)/det
    return u>=0 and u<=1 and v>=0 and v<=1
end

local function foundations(job)
    local x,z=job.x,job.z
    local reach=max(works.range,sqrt(job.length2)+radius+128)
    local nearby,allowed={},false
    for _,id in ipairs(Spring.GetUnitsInCylinder(x,z,reach)) do
        local def=UnitDefs[Spring.GetUnitDefID(id)]
        if def and not def.canFly then
            local a,_,b=Spring.GetUnitPosition(id)
            local dist=(x-a)^2+(z-b)^2
            if Spring.GetUnitTeam(id)==job.team and dist<=works.range^2 then allowed=true end
            if def.isImmobile or not def.canMove then
                -- UnitDef.xsize/zsize are counts of eight-unit map squares.
                -- Circumscribe the whole rectangle, including rotated sites.
                local r=4*sqrt((def.xsize or 0)^2+(def.zsize or 0)^2)+spacing
                r=max(r,clearance[def.name] or 24)
                if project(job,a,b)<radius+r then
                    nearby[#nearby+1]={x=a,z=b,r=r}
                end
            end
        end
    end
    return nearby,allowed
end

local function locked(x,z,sites)
    for _,s in ipairs(sites) do
        if (x-s.x)^2+(z-s.z)^2<=s.r^2 then return true end
    end
    return false
end

-- Reduce proposed changes only. Never push a fixed neighbor, and allow
-- pre-existing cliffs to become gentler without making them steeper.
local function constrain(a,b)
    if a.goal<b.goal then a,b=b,a end
    local rise=max(limit,a.h-b.h)
    if a.goal-b.goal<=rise+.00001 then return false end
    if a.goal>a.h then a.goal=max(a.h,b.goal+rise) end
    if a.goal-b.goal>rise then b.goal=a.goal-rise end
    return true
end

local function smooth(job)
    local changed=true
    local width=(math.abs(job.ex-job.x)+2*radius)/spacing+1
    while changed do
        changed=false
        for i,p in ipairs(job.points) do
            if i>width and constrain(p,job.points[i-width]) then changed=true end
            if (i-1)%width~=0 and constrain(p,job.points[i-1]) then changed=true end
        end
    end
end

local function valid(x,z)
    return type(x)=="number" and type(z)=="number" and
        x>=radius and z>=radius and x<=Game.mapSizeX-radius and z<=Game.mapSizeZ-radius
end
local function snap(x) return math.floor(x/spacing+.5)*spacing end

-- Pure planning pass shared between the unsynced brush and the simulation.
-- Only the simulation may accept a plan and charge the player.
local function plan(t,kind,x,z,ex,ez,active)
    if kind~="raise" and kind~="lower" and kind~="level" and kind~="ramp" then
        return nil,"INVALID TOOL"
    end
    if kind~="ramp" then ex,ez=x,z end
    if not valid(x,z) or not valid(ex,ez) then return nil,"OUTSIDE BUILD AREA" end
    if t.cash<works.cost then return nil,"INSUFFICIENT ALLOY" end
    x,z,ex,ez=snap(x),snap(z),snap(ex),snap(ez)
    local length2=(ex-x)^2+(ez-z)^2
    if kind=="ramp" and (length2<works.minLength^2 or length2>works.maxLength^2) then
        return nil,"RAMP LENGTH 96 - 512"
    end
    local job={x=x,z=z,ex=ex,ez=ez,kind=kind,team=t.team,length2=length2,
               points={},remaining=2*works.seconds}
    for _,other in ipairs(active) do
        if overlaps(job,other) then return nil,"SITE BUSY" end
    end
    local sites,allowed=foundations(job)
    if not allowed then return nil,"MOVE A GROUND UNIT CLOSER" end
    for _,site in ipairs(sites) do
        if project(job,site.x,site.z)<=site.r then return nil,"PROTECTED FOUNDATION" end
    end
    local center=Spring.GetGroundHeight(x,z)
    local rise=Spring.GetGroundHeight(ex,ez)-center
    for b=min(z,ez)-radius,max(z,ez)+radius,spacing do
        for a=min(x,ex)-radius,max(x,ex)+radius,spacing do
            local h=Spring.GetGroundHeight(a,b)
            local key=b*(Game.mapSizeX+1)+a
            local base=Spring.GetGroundOrigHeight and Spring.GetGroundOrigHeight(a,b)
                or (original[key] and original[key].h) or h
            local dist,f=project(job,a,b)
            local u=max(0,min(1,(radius-dist)/(radius-32)))
            local delta=center+rise*f-h
            if kind=="raise" then delta=works.height end
            if kind=="lower" then delta=-works.height end
            delta=max(-works.height,min(works.height,delta))
            local goal=h
            if u>0 and h>=2 and not locked(a,b,sites) then
                goal=max(2,base-64,min(base+64,h+delta*u*u*(3-2*u)))
            end
            job.points[#job.points+1]={x=a,z=b,h=h,goal=goal,key=key}
        end
    end
    smooth(job)
    for _,p in ipairs(job.points) do
        if math.abs(p.goal-p.h)>.01 then
            return job
        end
    end
    return nil,"NO TERRAIN CHANGE"
end

-- A separate LuaUI state cannot see the simulation's local job table.
function works.preview(t,kind,x,z,ex,ez)
    local active={}
    local read=Spring.GetGameRulesParam
    for i=1,(read and read("earthCount") or 0) do
        local pre="earth"..i
        local ax,az,bx,bz=read(pre.."x"),read(pre.."z"),read(pre.."ex"),read(pre.."ez")
        if ax and az and bx and bz then
            active[#active+1]={x=ax,z=az,ex=bx,ez=bz,length2=(bx-ax)^2+(bz-az)^2}
        end
    end
    return plan(t,kind,x,z,ex,ez,active)
end

function works.start(t,kind,x,z,ex,ez)
    local job,reason=plan(t,kind,x,z,ex,ez,jobs)
    if not job then return false,reason end
    jobs[#jobs+1]=job
    t.cash=t.cash-works.cost
    return true,"STARTED"
end

local function advance(job)
    for _,p in ipairs(job.points) do
        if p.goal~=p.h then
            if not original[p.key] then original[p.key]={x=p.x,z=p.z,h=p.h} end
            p.h=p.h+(p.goal-p.h)/job.remaining
            Spring.SetHeightMap(p.x,p.z,p.h)
        end
    end
end

function works.tick()
    for i=#jobs,1,-1 do
        local job=jobs[i]
        -- A building may have been placed since the order was accepted.
        local sites=foundations(job)
        local changed=false
        for _,p in ipairs(job.points) do
            if p.goal~=p.h and locked(p.x,p.z,sites) then
                p.goal,changed=p.h,true
            end
        end
        if changed then smooth(job) end
        -- One Recoil update per brush keeps path and normal recalculation local.
        Spring.SetHeightMapFunc(advance,job)
        job.remaining=job.remaining-1
        if job.remaining==0 then table.remove(jobs,i) end
    end
end

function works.reset()
    jobs={}
    if not next(original) then return end
    Spring.SetHeightMapFunc(function()
        for _,p in pairs(original) do Spring.SetHeightMap(p.x,p.z,p.h) end
    end)
    original={}
end
return works
