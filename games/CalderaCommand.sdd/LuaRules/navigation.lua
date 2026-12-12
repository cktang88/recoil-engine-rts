-- Recoil steers the hull. Give it room to turn at a sharp local obstruction,
-- and check alternate firing positions against the current deformed terrain.
local S=Spring
local roster=VFS.Include("config.lua").roster
local M={}
local sqrt,cos,sin=math.sqrt,math.cos,math.sin

-- Large orders can send hundreds of hulls at one cliff together. Bound
-- additional terrain probes per simulation frame, independently per army.
-- Recoil still gets every move order and handles ordinary pathfinding.
local budgetFrame,turns,flanks
local function budget(u,turn)
    local f=S.GetGameFrame()
    if f~=budgetFrame then
        budgetFrame=f
        turns={[0]=24,[1]=24}
        flanks={[0]=12,[1]=12}
    end
    local left=turn and turns or flanks
    if left[u.team]<=0 then return false end
    left[u.team]=left[u.team]-1
    return true
end

local function clear(def,x,z,objects)
    return x>=32 and z>=32 and x<Game.mapSizeX-32 and z<Game.mapSizeZ-32
        and S.TestMoveOrder(def,x,S.GetGroundHeight(x,z),z,0,0,0,true,objects,false)
end

local function segment(def,x,z,a,b)
    local n=math.ceil(sqrt((a-x)^2+(b-z)^2)/28)
    for i=1,n do
        if not clear(def,x+(a-x)*i/n,z+(b-z)*i/n,false) then return false end
    end
    return true
end

-- The terrain graph can lag a fresh terrace by several frames. Probe the
-- footprint directly and only add a bypass if all three legs are clear.
local function corner(u,def,x,z,gx,gz)
    local d=sqrt((gx-x)^2+(gz-z)^2)
    if d<145 then return end
    local dx,dz=(gx-x)/d,(gz-z)/d
    local first,last
    for t=28,math.min(d,840),28 do
        if not clear(def,x+t*dx,z+t*dz,false) then
            first,last=first or t,t
        elseif last and t-last>=112 then break end
    end
    if not last or last+42>d then return end
    local pad=36+roster[u.name].radius
    local near,far=math.max(0,first-pad),math.min(d,last+pad)
    local finish=math.min(d,far+360)
    for width=pad,450,48 do
        for side=-1,1,2 do
            local a,b=x+near*dx-width*side*dz,z+near*dz+width*side*dx
            local c,e=x+far*dx-width*side*dz,z+far*dz+width*side*dx
            if clear(def,a,b,true) and clear(def,c,e,true)
              and segment(def,x,z,a,b) and segment(def,a,b,c,e)
              and segment(def,c,e,x+finish*dx,z+finish*dz) then
                return {a,S.GetGroundHeight(a,b),b},{c,S.GetGroundHeight(c,e),e}
            end
        end
    end
end

function M.move(u,cmd,p,retries)
    -- An existing route can wait for the next check. New orders always
    -- reach Recoil immediately, even if no extra probes are available.
    if retries and not budget(u,true) then return end
    u.route=nil
    if not roster[u.name].air and S.TestMoveOrder then
        local x,_,z=S.GetUnitPosition(u.id)
        local def=S.GetUnitDefID(u.id)
        local a,b
        if retries or roster[u.name].radius>=40 and budget(u,true) then
            a,b=corner(u,def,x,z,p[1],p[3])
        end
        u.route={cmd=cmd,p=p,x=x,z=z,since=S.GetGameFrame(),retries=retries or 0}
        if a then
            S.GiveOrderToUnit(u.id,cmd,a,0)
            S.GiveOrderToUnit(u.id,cmd,b,{"shift"})
            S.GiveOrderToUnit(u.id,cmd,p,{"shift"})
            return
        end
    end
    S.GiveOrderToUnit(u.id,cmd,p,0)
end

function M.check(u,x,z,frame,engaged)
    local r=u.route
    if not r then return end
    if (x-r.p[1])^2+(z-r.p[3])^2<65^2 then u.route=nil return end
    if not engaged and r.retries<3 and frame-r.since>=15 and S.GetUnitCommandCount(u.id)==0 then
        M.move(u,r.cmd,r.p,r.retries+1)
    elseif engaged or (x-r.x)^2+(z-r.z)^2>20^2 then
        r.since,r.x,r.z,r.retries=frame,x,z,0
    elseif frame-r.since>=60 and r.retries<3 then
        M.move(u,r.cmd,r.p,r.retries+1)
    end
end

local function reachable(def,x,z,a,b)
    local path=S.RequestPath(UnitDefs[def].moveDef.id,x,S.GetGroundHeight(x,z),z,
                             a,S.GetGroundHeight(a,b),b,24)
    if not path then return false end
    local points=path:GetPathWayPoints()
    local last=points and points[#points]
    return last and (last[1]-a)^2+(last[3]-b)^2<=48^2
end

-- Test the weapon's trajectory from candidate origins, including ballistic
-- arcs. A path ending at the base of an inaccessible cliff is a partial path.
function M.position(u,target,x,z,range,backstep)
    if not backstep and not budget(u,false) then return nil,true end
    local tx,_,tz,_,ty=S.GetUnitPosition(target,true)
    local _,base=S.GetUnitPosition(u.id)
    local _,wy=S.GetUnitWeaponVectors(u.id,1)
    local def=S.GetUnitDefID(u.id)
    local height=wy-base
    local dir=math.atan2(z-tz,x-tx)
    local side=u.slot%2==0 and 1 or -1
    local choices={}
    local function usable(a,b)
        if not clear(def,a,b,true) then return end
        local y=S.GetGroundHeight(a,b)
        if (a-tx)^2+(b-tz)^2+(y+height-ty)^2<=(range*.96)^2
            and S.GetUnitWeaponHaveFreeLineOfFire(u.id,1,a,y+height,b,target) then return y end
    end
    if backstep then
        for _,angle in ipairs({0,35,-35,65,-65}) do
            local h=dir+math.rad(angle*side)
            local a,b=x+cos(h)*backstep,z+sin(h)*backstep
            if backstep>=42 and segment(def,x,z,a,b) then
                local y=usable(a,b)
                if y then return {a,y,b} end
            end
        end
        return
    end
    -- Rank cheap distance estimates first. Stop testing trajectories as
    -- soon as the nearest valid candidate is also reachable.
    for _,angle in ipairs({0,30,-30,60,-60,90,-90,120,-120,150,-150,180}) do
        local h=dir+math.rad(angle*side)
        local dx,dz=cos(h)*range,sin(h)*range
        for _,fraction in ipairs({.81,.56,.34,.92}) do
            local a,b=tx+dx*fraction,tz+dz*fraction
            local travel=(a-x)^2+(b-z)^2
            if travel>=42^2 then
                choices[#choices+1]={a,b,cost=travel,index=#choices+1}
            end
        end
    end
    table.sort(choices,function(a,b)
        return a.cost<b.cost or a.cost==b.cost and a.index<b.index
    end)
    local tried=0
    for _,p in ipairs(choices) do
        local y=usable(p[1],p[2])
        if y then
            if reachable(def,x,z,p[1],p[2]) then return {p[1],y,p[2]} end
            tried=tried+1
            if tried>=5 then break end
        end
    end
end
return M
