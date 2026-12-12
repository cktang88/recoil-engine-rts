-- Compute destinations once per player order. The caller owns path planning.
-- Never reorder the army itself: selection() may return the live team list.
local M={}
local cfg=VFS.Include("config.lua")
local roster=cfg.roster
local min,max,sqrt,abs=math.min,math.max,math.sqrt,math.abs
local rank={mite=1,wisp=1,titan=1,bastion=1,kiln=1,strider=2,arc=2,
            mender=3,aegis=3,needle=4,lance=4,tempest=4,
            pike=1,jackal=1,lynx=1,locust=2,anvil=1,harrow=2,
            breaker=4,warden=3,skate=4,osprey=2}

local function across(a,b)
    if a.side~=b.side then return a.side<b.side end
    return a.id<b.id
end

local function ahead(a,b)
    if a.rank~=b.rank then return a.rank<b.rank end
    if a.depth~=b.depth then return a.depth>b.depth end
    return across(a,b)
end

-- On a drawn front, preserve the exact endpoints and equal spacing if
-- possible. If a heavy pair needs extra room, take it from smaller gaps.
local function width(row)
    local total,widest=0,0
    for i=2,#row do
        local gap=row[i-1].r+row[i].r
        total,widest=total+gap,max(widest,gap)
    end
    return total,widest
end

-- Units with interchangeable slots can change rows without changing the
-- shape. An inverted pair along the slot axis increases total squared
-- travel. Two bounded passes catch crossings without a per-frame solver.
local function uncross(list,targets)
    for pass=1,2 do
        local changed=false
        for i,a in ipairs(list) do
            -- The rank sort already separates the flanks. Restrict the
            -- polish pass to local neighbours on very long fronts.
            for j=i+1,min(i+48,#list) do
                local b=list[j]
                if a.r==b.r and a.rank==b.rank then
                    local p,q=targets[a.index],targets[b.index]
                    if (a.x-b.x)*(p[1]-q[1])+(a.z-b.z)*(p[2]-q[2]) < -.001 then
                        targets[a.index],targets[b.index]=q,p
                        changed=true
                    end
                end
            end
        end
        if not changed then break end
    end
end

-- Exclude buildings and terrain from group destinations, ignoring mobile
-- occupants who will move out of the way. Keep the same solver in the HUD.
-- A spatial index of reserved destinations. One cell spans the diameter
-- of the largest unit, so a possible overlap is at most one cell away.
local function slotIndex(list,targets,span)
    local buckets={}
    local function key(x,z)
        return math.floor(z/span)*65536+math.floor(x/span)
    end
    local function reserve(u,x,z)
        local k=key(x,z)
        local bucket=buckets[k]
        if not bucket then bucket={} buckets[k]=bucket end
        bucket[#bucket+1]=u
    end
    for _,u in ipairs(list) do
        local p=targets[u.index]
        reserve(u,p[1],p[2])
    end
    local function free(u,x,z)
        local k=key(x,z)
        for row=-1,1 do
            for col=-1,1 do
                local bucket=buckets[k+row*65536+col]
                if bucket then
                    for _,other in ipairs(bucket) do
                        -- A shifted hull may still be in its original bucket.
                        -- Always consult its current position.
                        local p=targets[other.index]
                        if u~=other and (x-p[1])^2+(z-p[2])^2<(u.r+other.r)^2 then
                            return false
                        end
                    end
                end
            end
        end
        return true
    end
    return free,reserve
end

local function clearSlots(list,targets,largest)
    if not Spring.TestMoveOrder then return end
    local free,reserve
    for _,u in ipairs(list) do
        if not roster[u.name].air then
            local def=Spring.GetUnitDefID(u.id)
            local p=targets[u.index]
            local function fits(x,z)
                local margin=max(u.r,32)
                if x<margin or z<margin or x>Game.mapSizeX-margin or z>Game.mapSizeZ-margin
                    or not Spring.TestMoveOrder(def,x,Spring.GetGroundHeight(x,z),z,0,0,0,true,false,false)
                    then return false end
                for _,id in ipairs(Spring.GetUnitsInCylinder(x,z,u.r+115)) do
                    local name=UnitDefs[Spring.GetUnitDefID(id)].name
                    local building=cfg.industry[name]
                    if building or name=="citadel" then
                        local bx,_,bz=Spring.GetUnitPosition(id)
                        local gap=u.r+(building and building.radius or 100)
                        if (x-bx)^2+(z-bz)^2<gap^2 then return false end
                    end
                end
                return true
            end
            if not fits(p[1],p[2]) then
                if not free then free,reserve=slotIndex(list,targets,largest*2) end
                local found=false
                for radius=40,240,40 do
                    for i=0,11 do
                        local angle=i*math.pi/6
                        local x,z=p[1]+math.cos(angle)*radius,p[2]+math.sin(angle)*radius
                        if free(u,x,z) and fits(x,z) then
                            reserve(u,x,z)
                            p[1],p[2],found=x,z,true
                            break
                        end
                    end
                    if found then break end
                end
            end
        end
    end
end

function M.assign(units,ax,az,bx,bz)
    local n=#units
    if n==0 then return {} end
    local cx,cz=ax,az
    if bx then cx,cz=(ax+bx)*.5,(az+bz)*.5 end
    if n==1 then return {{cx,cz}} end

    local list={}
    local sx,sz,largest=0,0,0
    for i,u in ipairs(units) do
        local x,_,z=Spring.GetUnitPosition(u.id)
        -- Include a steering gap on both sides of each hull.
        local r=max(22,roster[u.name].radius+6)
        list[i]={index=i,id=u.id,name=u.name,x=x,z=z,r=r,rank=rank[u.name]}
        largest=max(largest,r)
    end
    -- Stable summation and tie-breaking irrespective of selection order.
    table.sort(list,function(a,b) return a.id<b.id end)
    for _,u in ipairs(list) do sx,sz=sx+u.x,sz+u.z end

    local fx,fz=cx-sx/n,cz-sz/n
    local dx,dz=(bx or ax)-ax,(bz or az)-az
    local length=sqrt(dx*dx+dz*dz)
    local tx,tz
    if length>0 then
        -- Canonicalize drag direction. Reversing the drag gives the same slots.
        if dx<0 or (dx==0 and dz<0) then dx,dz=-dx,-dz end
        tx,tz=dx/length,dz/length
        local sign=(fz*tx-fx*tz)>=0 and 1 or -1
        fx,fz=-tz*sign,tx*sign
    else
        local d=sqrt(fx*fx+fz*fz)
        if d<1 then fx,fz=1,0 else fx,fz=fx/d,fz/d end
        tx,tz=-fz,fx
    end
    for _,u in ipairs(list) do
        u.depth,u.side=u.x*fx+u.z*fz,u.x*tx+u.z*tz
    end

    local margin=max(32,largest)
    local wx,wz=Game.mapSizeX-2*margin,Game.mapSizeZ-2*margin
    local columns=math.ceil(sqrt(n*1.5))
    if length>0 then
        table.sort(list,across)
        length=min(length,wx/max(.001,abs(tx)),wz/max(.001,abs(tz)))
        if width(list)<=length then columns=n
        else
            -- Fold short fronts into balanced ranks, avoiding a single
            -- deep file or a pile of overlapping goals on a short drag.
            local minimum=math.ceil(sqrt(n))
            columns=max(minimum,1+math.floor(length/(2*largest)))
            -- A diagonal drawn to opposite corners can fit one long row,
            -- but stacked rows also need room perpendicular to that line.
            while columns>minimum do
                local span=(columns-1)*2*largest
                local depth=(math.ceil(n/columns)-1)*2*largest
                if span*abs(tx)+depth*abs(fx)<=wx and span*abs(tz)+depth*abs(fz)<=wz then break end
                columns=columns-1
            end
        end
    end
    local rows=math.ceil(n/columns)
    if rows>1 or length==0 then
        table.sort(list,ahead)
        if list[1].rank~=list[n].rank then rows=max(2,rows) end
    end

    local ranks,depth,first={},0,1
    for k=1,rows do
        local last=first-1+math.ceil((n-first+1)/(rows-k+1))
        -- Keep a screen together if one extra hull fits. Splitting a trio
        -- across two rows can send the rear unit across the lead's path.
        if last+1<n and last-first+1<columns and list[last].rank==list[last+1].rank
            and list[last].rank~=list[last+2].rank and n-last-1>=rows-k then
            last=last+1
        end
        local row={radius=0}
        for i=first,last do
            row[#row+1]=list[i]
            row.radius=max(row.radius,list[i].r)
        end
        table.sort(row,across)
        if k>1 then depth=depth+ranks[k-1].radius+row.radius end
        row.depth=depth
        ranks[k]=row
        first=last+1
    end
    -- Reserve room for the depth of oblique ranks at the map perimeter.
    length=min(length,(wx-depth*abs(fx))/max(.001,abs(tx)),
                      (wz-depth*abs(fz))/max(.001,abs(tz)))
    local targets={}
    local x0,x1,z0,z1=math.huge,-math.huge,math.huge,-math.huge
    for _,row in ipairs(ranks) do
        local required,widest=width(row)
        local span=#row==1 and 0 or max(required,length)
        local gaps=max(1,#row-1)
        local side,forward=-span*.5,depth*.5-row.depth
        for i,u in ipairs(row) do
            if i>1 then
                if span/gaps>=widest then side=side+span/gaps
                else side=side+row[i-1].r+u.r+(span-required)/gaps end
            end
            local x,z=cx+tx*side+fx*forward,cz+tz*side+fz*forward
            targets[u.index]={x,z}
            x0,x1,z0,z1=min(x0,x),max(x1,x),min(z0,z),max(z1,z)
        end
    end
    -- Shift the whole layout instead of clamping units onto one edge.
    local ox=max(margin-x0,min(0,Game.mapSizeX-margin-x1))
    local oz=max(margin-z0,min(0,Game.mapSizeZ-margin-z1))
    for _,p in ipairs(targets) do p[1],p[2]=p[1]+ox,p[2]+oz end
    if rows>1 then uncross(list,targets) end
    clearSlots(list,targets,largest)
    return targets
end

-- Recoil reports and accepts maxSpeed in world units per second. Restore
-- the actual pre-order speed, including any modifiers already applied.
function M.release(u)
    if not u.pace then return end
    Spring.MoveCtrl.SetGroundMoveTypeData(u.id,"maxSpeed",u.pace.speed)
    u.pace=nil
end

local function inCombat(u,x,z)
    return #Spring.GetUnitsInCylinder(x,z,500,1-u.team)>0
end

-- Set a common arrival time for nearby ground units. A reinforcement
-- across the map shouldn't hold back the whole force. Only estimate
-- distances when issuing orders; leave pathfinding to the engine.
function M.pace(units,slots)
    for _,u in ipairs(units) do M.release(u) end
    if #units<2 or not Spring.MoveCtrl or not Spring.GetUnitMoveTypeData then return end
    local group={}
    for i,u in ipairs(units) do
        local move=Spring.GetUnitMoveTypeData(u.id)
        if move and move.name=="ground" and move.maxSpeed>0 and not u.repair then
            local x,_,z=Spring.GetUnitPosition(u.id)
            local dx,dz=slots[i][1]-x,slots[i][2]-z
            local d=sqrt(dx*dx+dz*dz)
            if d>70 and not inCombat(u,x,z) then
                group[#group+1]={u=u,x=x,z=z,slot=slots[i],speed=move.maxSpeed,d=d,eta=d/move.maxSpeed}
            end
        end
    end
    -- Check the slowest arrivals first. Even a packed 600-unit formation
    -- usually needs just its first neighbour to determine its speed.
    table.sort(group,function(a,b)
        if a.eta~=b.eta then return a.eta>b.eta end
        return a.u.id<b.u.id
    end)
    local frame=Spring.GetGameFrame()
    for _,a in ipairs(group) do
        local seconds=a.eta
        for _,b in ipairs(group) do
            if b.eta<=seconds then break end
            local dx,dz=a.x-b.x,a.z-b.z
            if dx*dx+dz*dz<=900*900 then seconds=b.eta break end
        end
        local cap=max(30,a.d/seconds)
        if seconds>2 and cap<a.speed*.97 then
            a.u.pace={slot=a.slot,speed=a.speed,cap=cap,deadline=frame+math.ceil(seconds*Game.gameSpeed)}
            Spring.MoveCtrl.SetGroundMoveTypeData(a.u.id,"maxSpeed",cap)
        end
    end
end

-- Detours, acceleration and collisions can put a unit behind schedule.
-- Raise its cap to catch up, never apply an extra brake on the march.
function M.tick(u,x,z,frame)
    local p=u.pace
    if not p then return end
    if u.repair or frame>=p.deadline or Spring.GetUnitCurrentCommand(u.id)~=CMD.MOVE or inCombat(u,x,z) then
        return M.release(u)
    end
    local dx,dz=p.slot[1]-x,p.slot[2]-z
    local d=sqrt(dx*dx+dz*dz)
    local needed=d*Game.gameSpeed/(p.deadline-frame)
    if d<40 or needed>=p.speed*.97 then return M.release(u) end
    if needed>p.cap*1.03 then
        p.cap=needed
        Spring.MoveCtrl.SetGroundMoveTypeData(u.id,"maxSpeed",needed)
    end
end

return M
