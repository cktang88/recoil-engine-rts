-- Shared by both teams. Explicit orders own movement. Only autonomous
-- combatants may break formation to skirmish or look for a firing lane.
local S=Spring
local cfg=VFS.Include("config.lua")
local nav=VFS.Include("LuaRules/navigation.lua")
local volleys=VFS.Include("LuaRules/volleys.lua")
local M={nav=nav,volleys=volleys}
local skirmish={needle=true,lance=true,tempest=true,wisp=true}
local function definition(id) return UnitDefs[S.GetUnitDefID(id)] end

function M.clear(u)
    u.route,u.action,u.aim,u.probe,u.kite,u.approach=nil,nil,nil,nil,nil,nil
    volleys.cancel(u.id)
end

-- Projected damage is nominal. Apply the same non-stacking escort bonus
-- that UnitPreDamaged will use if the escort stays in range.
local function remaining(id,target,emp)
    local hp,max,stun=S.GetUnitHealth(target)
    if not hp or hp<=0 then return 0 end
    local damage,disable=volleys.incoming(target,id)
    if (damage>0 or disable>0) and cfg.roster[definition(target).name] then
        local x,_,z=S.GetUnitPosition(target)
        for _,ally in ipairs(S.GetUnitsInCylinder(x,z,cfg.shieldRadius,S.GetUnitTeam(target))) do
            if ally~=target and definition(ally).name=="aegis" and not S.GetUnitIsStunned(ally) then
                damage,disable=damage*.65,disable*.65
                break
            end
        end
    end
    if damage>=hp then return 0 end
    if emp then return max-(stun or 0)-disable,max end
    return hp-damage,max
end

function M.block(u,target)
    if not u or not target or target<0 or S.GetUnitIsDead(target)~=false then return false end
    if u.manual and u.manual.cmd==CMD.ATTACK and target==u.manual.params[1] then return false end
    if u.mode==3 and definition(target).name=="citadel" then return false end
    local _,_,emp=volleys.profile(u.id)
    return remaining(u.id,target,emp)<=0
end

local function open(id,target)
    if not S.GetUnitWeaponTestRange(id,1,target)
       or not S.GetUnitWeaponHaveFreeLineOfFire(id,1,target) then return false end
    -- Recoil rechecks at the muzzle immediately before firing. Only use
    -- that origin once the mount has actually turned toward this unit.
    local kind,_,current=S.GetUnitWeaponTarget(id,1)
    if kind==1 and current==target and S.GetUnitWeaponState(id,1) then
        local x,y,z=S.GetUnitWeaponVectors(id,1)
        return S.GetUnitWeaponHaveFreeLineOfFire(id,1,x,y,z,target)
    end
    return true
end

local function choose(u,x,z,range)
    local id=u.id
    local _,burst,emp=volleys.profile(id)
    local best,score,blocked,nearest
    for _,target in ipairs(S.GetUnitsInCylinder(x,z,range+36,1-u.team)) do
        if S.GetUnitWeaponTestTarget(id,1,target) then
            local tx,_,tz=S.GetUnitPosition(target)
            local d=math.sqrt((tx-x)^2+(tz-z)^2)
            local hp,max=remaining(id,target,emp)
            if hp>0 and open(id,target) then
                local def=definition(target)
                -- Finish damaged units, prefer threats to harmless structures,
                -- and avoid switching away for marginal improvements.
                local value=1-hp/max-d/range*.55
                if def.maxWeaponRange>0 then value=value+.7 end
                if hp<=burst then value=value+.65 end
                if target==u.aim then value=value+.35 end
                if S.GetUnitIsStunned(target) then value=value-.65 end
                if not score or value>score or value==score and target<best then
                    best,score=target,value
                end
            elseif hp>0 and d<range*.98 and (not nearest or d<nearest) then
                blocked,nearest=target,d
            end
        end
    end
    return best,blocked
end

local function maneuver(u,target,x,z,range,frame,step)
    local p=nav.position(u,target,x,z,range,step)
    if not p then return false end
    local tx,_,tz=S.GetUnitPosition(target)
    u.action={target=target,tx=tx,tz=tz,p=p,step=step,
              untilFrame=frame+(step and 90 or 450)}
    u.destination=nil
    nav.move(u,CMD.MOVE,p)
    return true
end

local function continueMove(u,x,z,frame,target)
    local a=u.action
    if not a then return false end
    if a.target==target and frame<a.untilFrame and S.GetUnitCommandCount(u.id)>0
       and (x-a.p[1])^2+(z-a.p[3])^2>32^2 then
        local tx,_,tz=S.GetUnitPosition(target)
        if (tx-a.tx)^2+(tz-a.tz)^2<140^2 then return true end
    end
    u.action,u.route=nil,nil
    S.GiveOrderToUnit(u.id,CMD.STOP,{},0)
    return false
end

-- A side move is sticky while rounding a corner. Once the actual mount can
-- see the requested target again, restore the original attack immediately.
local function flank(u,target,x,z,range,frame)
    if continueMove(u,x,z,frame,target) then return true end
    if not target or u.name=="arc" or frame<(u.probe or 0) then return false end
    local tx,_,tz=S.GetUnitPosition(target)
    if (tx-x)^2+(tz-z)^2>(range+50)^2 then
        local a=u.approach
        if not a or a.target~=target or (x-a.x)^2+(z-a.z)^2>24^2 then
            u.approach={target=target,x=x,z=z,frame=frame}
            return false
        end
        if frame-a.frame<75 then return false end
    end
    u.probe=frame+75
    return maneuver(u,target,x,z,range,frame)
end

local function kite(u,target,x,z,range,frame,reload)
    if not skirmish[u.name] or frame<(u.kite or 0) then return false end
    local enemy=definition(target)
    if enemy.speed<=0 or enemy.maxWeaponRange<=0 or enemy.maxWeaponRange+50>=range
       or S.GetUnitIsStunned(target) then return false end
    local tx,_,tz=S.GetUnitPosition(target)
    local d=math.max(1,math.sqrt((x-tx)^2+(z-tz)^2))
    local vx,_,vz=S.GetUnitVelocity(target)
    local closing=math.max(0,((x-tx)*vx+(z-tz)*vz)/d)
    local danger=math.min(range*.74,enemy.maxWeaponRange+80+closing*24)
    if d>danger or (reload<=frame+10 and closing<.3) then return false end
    u.kite=frame+105
    return maneuver(u,target,x,z,range,frame,math.min(148,range*.84-d))
end

-- Return true only when we own the movement order this tick.
function M.update(u,x,z,frame,focus)
    if not S.GetUnitWeaponTestTarget then return false end
    local id=u.id
    local range=definition(id).maxWeaponRange
    if range<=0 then return false end
    nav.check(u,x,z,frame,u.aim and u.route and u.route.cmd==CMD.FIGHT)
    if S.GetUnitIsStunned(id) then volleys.cancel(id) return true end
    local _,_,reload,left=S.GetUnitWeaponState(id,1)
    if left and left>0 then return true end
    if focus then
        if S.GetUnitIsDead(focus)~=false then
            continueMove(u,x,z,frame,nil)
            u.manual=nil
            M.clear(u)
            return false
        end
        local valid=S.GetUnitWeaponTestTarget(id,1,focus)
        if valid and open(id,focus) then
            u.approach=nil
            continueMove(u,x,z,frame,nil)
            volleys.reserve(id,focus)
        else
            volleys.cancel(id)
            if valid and flank(u,focus,x,z,range,frame) then return true end
        end
        if u.destination~=-2 or S.GetUnitCommandCount(id)==0 then
            S.GiveOrderToUnit(id,CMD.ATTACK,{focus},0)
            u.destination=-2
        end
        return true
    end

    local target,blocked=choose(u,x,z,range)
    local moving=false
    if u.mode==1 or u.mode==2 then
        if target then
            moving=continueMove(u,x,z,frame,u.action and u.action.step and target or nil)
                or kite(u,target,x,z,range,frame,reload)
        else
            moving=flank(u,blocked,x,z,range,frame)
        end
    end
    u.aim=nil
    volleys.cancel(id)
    if target and S.SetUnitTarget(id,target,false,true,1) then
        u.aim=target
        volleys.reserve(id,target)
    end
    return moving
end
return M
