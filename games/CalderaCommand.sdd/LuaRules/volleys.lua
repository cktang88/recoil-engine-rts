-- Synced, nominal damage expected by each target. An assignment covers
-- unlaunched shots only. Each projectile takes over its own share at launch.
local S=Spring
local M={}
local profiles,primaries={},{}
local pending,airborne,totals={},{},{}
local unitTarget=string.byte("u")

local function weapon(id)
    if not id or id<0 then return end
    if profiles[id] then return profiles[id] end
    local w=WeaponDefs[id]
    if not w then return end
    local shots=w.salvoSize or 1
    local p={damages=w.damages,pellets=w.projectiles or 1,shots=shots,
             gap=math.max(1,math.floor((w.salvoDelay or 0)*30)),
             beam=w.type=="BeamLaser",channel=w.paralyzer and 2 or 1}
    profiles[id]=p
    return p
end

local function primary(id)
    local defID=S.GetUnitDefID(id)
    if primaries[defID] then return primaries[defID] end
    local def=UnitDefs[defID]
    local w=def and def.weapons[1]
    if w then
        primaries[defID]=weapon(w.weaponDef)
        return primaries[defID]
    end
end

-- Classes with a dedicated airframe damage value must claim the same
-- amount that Recoil applies, both while aiming and during flight.
local function damageAgainst(p,def)
    return p.damages[def and def.armorType or 0] or p.damages[0]
end

local function damageAt(p,target)
    return damageAgainst(p,UnitDefs[S.GetUnitDefID(target)])
end

function M.profile(id,targetDef)
    local p=primary(id)
    if not p then return 0,0,false end
    local damage=damageAgainst(p,targetDef)
    return damage,damage*p.pellets*p.shots,p.channel==2
end

function M.reset()
    pending,airborne,totals={},{},{}
end

local function release(records,key)
    local r=records[key]
    if not r then return end
    records[key]=nil
    local sum=r.sum
    if sum~=totals[r.target] then return end
    sum[r.channel]=sum[r.channel]-r.damage
    if sum[1]==0 and sum[2]==0 then totals[r.target]=nil end
end

local function add(records,key,target,p,damage,expires)
    local sum=totals[target] or {0,0}
    sum[p.channel]=sum[p.channel]+damage
    totals[target]=sum
    records[key]={target=target,sum=sum,damage=damage,channel=p.channel,expires=expires}
end

-- Exclude our own provisional order when reconsidering it. Our shots
-- already in flight still count, even if we switched targets or died.
function M.incoming(target,shooter)
    local sum=totals[target]
    if not sum then return 0,0 end
    local hp,emp=sum[1],sum[2]
    local own=pending[shooter]
    if own and own.sum==sum then
        if own.channel==1 then hp=hp-own.damage else emp=emp-own.damage end
    end
    return hp,emp
end

function M.cancel(owner)
    release(pending,owner)
end

function M.reserve(owner,target)
    M.cancel(owner)
    if not target then return end
    local p=primary(owner)
    if not p then return end
    local frame=S.GetGameFrame()
    local _,_,reload,left=S.GetUnitWeaponState(owner,1)
    if not reload then return end
    -- Do not promise a whole new burst while reloading or halfway
    -- through the old one. A delayed aim must not claim a kill forever.
    if left==0 and reload>frame+8 then return end
    local shots=left>0 and left or p.shots
    local expires=left>0 and frame+p.gap+2 or frame+18
    add(pending,owner,target,p,damageAt(p,target)*p.pellets*shots,expires)
end

function M.destroyed(pid)
    release(airborne,pid)
end

function M.created(pid,owner,weaponID)
    M.destroyed(pid) -- Recoil recycles projectile IDs.
    local p=weapon(weaponID)
    if not p then return end
    M.cancel(owner)
    -- Beam HP changes immediately. Its visual projectile outlives the hit.
    if p.beam then return end
    local kind,target=S.GetProjectileTarget(pid)
    if kind~=unitTarget then return end
    local frame=S.GetGameFrame()
    local ttl=S.GetProjectileTimeToLive(pid) or 150
    local damage=damageAt(p,target)
    add(airborne,pid,target,p,damage,frame+math.min(150,math.max(1,ttl)))
    -- Recoil has decremented salvoLeft before creating every projectile
    -- in this shot. Replace the remainder, never multiply it per pellet.
    if owner and owner>=0 and p.shots>1 then
        local left=S.GetUnitWeaponState(owner,1,"salvoLeft")
        if left and left>0 then
            add(pending,owner,target,p,damage*p.pellets*left,frame+p.gap+2)
        end
    end
end

function M.dead(id)
    M.cancel(id)
    -- Invalidate all reservations in constant time. Old records keep the
    -- original aggregate until impact or expiry. Reused target IDs get a
    -- fresh aggregate, so no stale shot can subtract from a new unit.
    totals[id]=nil
end

function M.tick(frame)
    for owner,r in pairs(pending) do
        if frame>=r.expires then M.cancel(owner) end
    end
    for pid,r in pairs(airborne) do
        if frame>=r.expires then M.destroyed(pid) end
    end
end
return M
