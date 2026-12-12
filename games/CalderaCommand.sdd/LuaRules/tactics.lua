-- Shared by both teams. Explicit orders own movement. Only autonomous
-- combatants may break formation to skirmish or look for a firing lane.
local S=Spring
local cfg=VFS.Include("config.lua")
local nav=VFS.Include("LuaRules/navigation.lua")
local volleys=VFS.Include("LuaRules/volleys.lua")
local M={nav=nav,volleys=volleys}
local skirmish={needle=true,lance=true,tempest=true,wisp=true,skate=true,pike=true,breaker=true}
local function definition(id) return UnitDefs[S.GetUnitDefID(id)] end

function M.clear(u)
    u.route,u.action,u.aim,u.probe,u.kite,u.approach=nil,nil,nil,nil,nil,nil
    volleys.cancel(u.id)
end

-- Projected damage is nominal. Apply the same non-stacking escort bonus
-- that UnitPreDamaged will use if the escort stays in range.
local function remaining(id,target,emp,shields)
    local hp,max,stun=S.GetUnitHealth(target)
    if not hp or hp<=0 then return 0 end
    local damage,disable=volleys.incoming(target,id)
    if (damage>0 or emp and disable>0) and cfg.roster[definition(target).name] then
        local factor=shields and shields[target]
        if not factor then
            local x,_,z=S.GetUnitPosition(target)
            factor=definition(target).name=="harrow" and S.GetUnitRulesParam(target,"braced")==1
                and cfg.braceFactor or 1
            for _,ally in ipairs(S.GetUnitsInCylinder(x,z,cfg.shieldRadius,S.GetUnitTeam(target))) do
                if ally~=target and definition(ally).name=="aegis" and not S.GetUnitIsStunned(ally) then
                    factor=.65
                    break
                end
            end
            if shields then shields[target]=factor end
        end
        damage,disable=damage*factor,disable*factor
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

-- Shield coverage is common to all attackers choosing in one frame. Damage
-- reservations change after each decision and must always be read live.
local shieldFrame,shields
local scanLimit=24
local function choose(u,x,z,range,frame)
    local enemies=S.GetUnitsInCylinder(x,z,range+36,1-u.team)
    local n=#enemies
    if n==0 then return end
    if shieldFrame~=frame then shieldFrame,shields=frame,{} end
    local id=u.id
    local _,burst,emp=volleys.profile(id)
    local best,score,blocked,nearest
    local function consider(target)
        if not S.GetUnitWeaponTestTarget(id,1,target) then return end
        local tx,_,tz=S.GetUnitPosition(target)
        local d=math.sqrt((tx-x)^2+(tz-z)^2)
        local hp,max=remaining(id,target,emp,shields)
        if hp<=0 then return end
        -- Finish damaged units, prefer threats to harmless structures,
        -- and avoid switching away for marginal improvements.
        local value=1-hp/max-d/range*.55
        local def=definition(target)
        if def.maxWeaponRange>0 then value=value+.7 end
        local attack=burst
        if u.name=="warden" and def.canFly then
            -- Flak is effective against either aircraft. Keep a ground
            -- fallback if the air contact is blocked or already covered.
            value=value+3
            attack=select(2,volleys.profile(id,def))
        end
        if hp<=attack then value=value+.65 end
        if target==u.aim then value=value+.35 end
        if S.GetUnitIsStunned(target) then value=value-.65 end
        -- An inferior alternative cannot displace an open shot. Skip the
        -- more expensive ballistic ray and muzzle checks for that candidate.
        if score and (value<score or value==score and target>=best) then return end
        if open(id,target) then
            best,score=target,value
        elseif d<range*.98 and (not nearest or d<nearest) then
            blocked,nearest=target,d
        end
    end
    if n<=scanLimit then
        for i=1,n do consider(enemies[i]) end
    else
        -- Keep the current focus and the closest immediate threat, then
        -- spread searches across a dense group. Rotate the sample each pass
        -- and offset it per unit so the whole line doesn't pick one subset.
        local prior=u.aim
        if prior and S.GetUnitTeam(prior)==1-u.team then consider(prior) end
        local closest=S.GetUnitNearestEnemy(id,range)
        if closest and closest~=prior and S.GetUnitTeam(closest)==1-u.team then consider(closest) end
        local offset=u.slot+math.floor(frame/15)
        for i=0,scanLimit-1 do
            local target=enemies[1+(offset+math.floor(n*i/scanLimit))%n]
            if target~=prior and target~=closest then consider(target) end
        end
    end
    return best,blocked
end

local function maneuver(u,target,x,z,range,frame,step)
    local p,deferred=nav.position(u,target,x,z,range,step)
    if deferred then
        -- Earlier callers are now cooling down. Let the next group take
        -- its turn at the following strategy update.
        u.probe=frame+15
    end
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
    if not target or cfg.roster[u.name].air or frame<(u.probe or 0) then return false end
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

    local target,blocked=choose(u,x,z,range,frame)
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
